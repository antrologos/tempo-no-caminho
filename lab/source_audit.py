"""Local da grade, horário e frequência da chuva no modo aberto. Sem novas consultas."""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from datetime import timedelta
from pathlib import Path

from . import extremes, operational as op, sources as s
from .collect import HOUR, atomic, encode
from .route_eval import measured, probability
from .science.archive import CORE, ENSEMBLES, batches, hour_matches, numeric, read_batch, utc
from .science.metrics import Scores, ratio

RAIN = .2
ALERT = extremes.ALERT
FAMILIES = ("detailed", "ensemble")
SHIFTS = {-1: "previous", 0: "exact", 1: "next"}


def grid_index(batch, sites, counts):
    """Posição devolvida por consulta agrupada, sem inferir a malha nativa dos modelos."""
    result = defaultdict(dict)
    for row in read_batch(batch, Counter()):
        model = row["model"]
        if model not in CORE and model not in ENSEMBLES:
            continue
        point, end = row["point_id"], utc(row["valid_at"])
        family = "detailed" if model in CORE else "ensemble"
        if not hour_matches(row, end, required=True) or end <= batch[0]:
            counts["invalid_source_interval"] += 1
            continue
        site = sites[point]
        if any(row.get(k) != site[k] for k in ("latitude", "longitude")):
            raise ValueError("coordenadas da estação divergentes")
        coordinates = numeric(row.get("grid_lat")), numeric(row.get("grid_lon"))
        lat, lon = coordinates
        if lat is None or lon is None or abs(lat) > 90 or abs(lon) > 180:
            counts["missing_or_invalid_grid"] += 1
            coordinates = None
        elif s.distance(site, lat, lon) > 60:
            raise ValueError("grade fora da tolerância do coletor")
        pair = result[point, end]
        if family in pair and pair[family] != coordinates:
            counts["inconsistent_grid"] += 1
            coordinates = None
        pair[family] = coordinates
    return result


def predictions(files, panels, archive, sites, since, cutoff, counts):
    """Selecionar antes de ler medições. Uma linha por estação e hora alvo."""
    index = {batch[2]["sha256"]: batch for batch in files["forecasts"]}
    result, previous = {}, None
    for meta, row, end, _ in extremes.selected(files, panels, archive, sites, since, cutoff, counts):
        if meta["input"] != previous:
            previous = meta["input"]
            grids = grid_index(index[previous], sites, counts)
        point = row["point"]
        generated = utc(meta["generated_at"])
        key = point, end
        if key in result or not utc(meta["decision_at"]) <= generated < end-HOUR:
            raise ValueError("duplicação de hora ou cálculo tardio")
        coordinates = grids.get(key, {})
        km = {family: s.distance(sites[point], *coords) if coords else None
              for family, coords in coordinates.items()}
        result[key] = probability(row["app"].get("pop")), generated, km
    return result


def distance_band(km):
    if km is None:
        return "unknown"
    return "0-5" if km < 5 else "5-10" if km < 10 else "10-15" if km < 15 else "15+"


class Panel:
    """Separar probabilidade média, frequência de chuva e decisão binária experimental."""

    def __init__(self):
        self.score = Scores(ALERT)
        self.sum_p = 0.
        self.hours, self.points = set(), set()
        self.false_hours, self.false_points = set(), set()
        self.last_false = {}
        self.false_runs = 0

    def add(self, point, end, p, mm):
        y = None if mm is None else int(mm >= RAIN)
        self.score.add(p, y)
        if p is None or y is None:
            return
        self.sum_p += p
        self.hours.add(end)
        self.points.add(point)
        if p >= ALERT and not y:
            self.false_hours.add(end)
            self.false_points.add(point)
            # A iteração é cronológica. Uma hora sem medição também encerra a sequência.
            self.false_runs += self.last_false.get(point) != end-HOUR
            self.last_false[point] = end

    def result(self):
        v = self.score.summary()
        events = v["hits"] + v["misses"]
        return dict({k: v[k] for k in ("opportunities", "forecasts", "observations", "n", "coverage",
                    "hits", "false_alarms", "correct_negatives", "misses", "far", "pod", "brier",
                    "mean_probability_bias")},
                    events=events, flagged=v["hits"] + v["false_alarms"],
                    mean_probability=ratio(self.sum_p, v["n"]), frequency=ratio(events, v["n"]),
                    expected_events=self.sum_p if v["n"] else None,
                    expected_over_observed=ratio(self.sum_p, events), hours=len(self.hours),
                    sites=len(self.points), false_hours=len(self.false_hours),
                    false_sites=len(self.false_points), false_runs=self.false_runs)


class Timing:
    """A mesma previsão confrontada com três horas observadas, sempre na mesma estação."""

    def __init__(self):
        self.scores = {label: Scores(ALERT) for label in SHIFTS.values()}
        self.exclusions, self.false_context = Counter(), Counter()

    def add(self, p, generated, end, mm):
        if p is None or mm[0] is None:
            self.exclusions["no_pair"] += 1
            return
        # Não usar as leituras da hora anterior se a rodada saiu quando ela já tinha começado.
        if generated >= end-2*HOUR:
            self.exclusions["not_early_enough"] += 1
            return
        if mm[-1] is None or mm[1] is None:
            self.exclusions["neighbor_gap_or_boundary"] += 1
            return
        wet = {shift: int(mm[shift] >= RAIN) for shift in SHIFTS}
        for shift, label in SHIFTS.items():
            self.scores[label].add(p, wet[shift])
        if p >= ALERT and not wet[0]:
            key = ("both" if wet[-1] and wet[1] else "previous_only" if wet[-1]
                   else "next_only" if wet[1] else "neither")
            self.false_context[key] += 1

    def result(self):
        return dict(n=self.scores["exact"].n, excluded=self.exclusions,
                    brier={key:score.summary()["brier"] for key,score in self.scores.items()},
                    events={key:score.tp + score.fn for key,score in self.scores.items()},
                    false_context={key:self.false_context[key]
                                   for key in ("previous_only", "next_only", "both", "neither")})


def evaluate(data, archive, clock=s.now, days=30):
    cutoff = clock()
    since = min(cutoff, max(extremes.LAUNCH, cutoff-timedelta(days=days)))
    first = since.replace(minute=0, second=0, microsecond=0)
    if first < since:
        first += HOUR
    count = max(0, (cutoff - timedelta(microseconds=1) - first)//HOUR)
    counts, channels = Counter(), Counter()
    files, panels = batches(data, since-72*HOUR, cutoff, counts)
    sites = {p["point_id"]: dict(p, network=op.NETWORK[panel.name])
             for panel in (s.STATIONS, s.CEMADEN) for p in s.read_panel(panel)}
    forecasts = predictions(files, panels, archive, sites, since, cutoff, counts)
    obs = op.observations(files, panels, sites, since, cutoff, counts)
    total, timing = Panel(), Timing()
    groups, network_timing = defaultdict(Panel), defaultdict(Timing)
    distances = defaultdict(lambda: defaultdict(set))
    for point, site in sorted(sites.items()):
        network = site["network"]
        ends = [first + i*HOUR for i in range(1, count+1)]
        actual = {end: measured(obs, point, network, end, site) for end in ends}
        for end, (mm, channel) in actual.items():
            p, generated, km = forecasts.get((point, end), (None, None, {}))
            if channel:
                channels[channel] += 1
                if obs[point, channel, end].distance != 0:
                    # A posição observada difere do cadastro. Não atribuir a distância nominal.
                    counts["station_offset"] += 1
                    km = {}
            total.add(point, end, p, mm)
            for dimension, key in (("network", network), ("region", site["region"]),
                                   ("station", point), ("hour_utc", s.iso(end-HOUR))):
                groups[dimension,key].add(point, end, p, mm)
            if p is not None:
                band = "0" if p == 0 else "0-10" if p < .1 else "10-30" if p < .3 else "30-60" if p < .6 else "60-100"
                groups["probability", band].add(point, end, p, mm)
            for family in FAMILIES:
                distance = km.get(family)
                groups[family, distance_band(distance)].add(point, end, p, mm)
                if distance is not None:
                    distances[point][family].add(distance)
            neighboring = {shift:actual.get(end+shift*HOUR, (None, None))[0] for shift in SHIFTS}
            timing.add(p, generated, end, neighboring)
            network_timing[network].add(p, generated, end, neighboring)
    breakdown = defaultdict(list)
    for (dim, key), group in sorted(groups.items()):
        item = dict(key=key, **group.result())
        if dim == "station":
            item.update(name=sites[key]["name"], network=sites[key]["network"],
                        grid_km={k:sorted(v) for k,v in distances[key].items()})
        if dim == "network":
            item["timing"] = network_timing[key].result()
        breakdown[dim].append(item)
    for dim in FAMILIES:
        breakdown[dim].sort(key=lambda row: ("0-5", "5-10", "10-15", "15+", "unknown").index(row["key"]))
    return dict(schema=1, status="descriptive_only", publish_allowed=False, as_of=s.iso(cutoff),
                since=s.iso(since), hours=count, stations=len(sites), event_mm=RAIN, alert=ALERT,
                counts=counts, channels=channels, total=total.result(), timing=timing.result(),
                breakdown=breakdown)


def markdown(report):
    def fmt(value, places=1):
        return "—" if value is None else f"{value:.{places}f}".replace(".", ",")

    def pct(value):
        return "—" if value is None else fmt(100*value, 2)+"%"

    def row(label, d):
        return (f'| {label} | {d["n"]} | {d["events"]} | {pct(d["mean_probability"])} | '
                f'{pct(d["frequency"])} | {d["false_alarms"]} | {d["misses"]} | {fmt(d["brier"], 4)} |')

    headers = ["| Grupo | Pares | Com chuva | Chance média | Choveu de fato | Falsos | Perdas | Brier |",
               "|---|---:|---:|---:|---:|---:|---:|---:|"]
    t, b = report["total"], report["breakdown"]
    timing = report["timing"]
    context = timing["false_context"]
    lines = ["# Quando a chance de chuva difere do que foi medido", "",
             f'De {report["since"]} até {report["as_of"]} em UTC. '
             f'{report["stations"]} instrumentos e {report["hours"]} horas inteiras no calendário.', "",
             "Cada par é uma previsão do modo aberto e uma medição na mesma estação e hora. "
             "O teste marca chance de pelo menos 30% e confere se caiu pelo menos 0,2 mm. "
             "O aplicativo usa regras adicionais para avisar quem está na estrada.", "",
             f'Em {t["opportunities"]} combinações possíveis, havia {t["forecasts"]} previsões, '
             f'{t["observations"]} medições e {t["n"]} pares válidos. '
             f'A diferença entre chance média e frequência observada foi de '
             f'{fmt(t["mean_probability_bias"]*100 if t["n"] else None, 2)} pontos percentuais.', "",
             *headers, row("Todas", t)]
    lines += [row(d["key"], d) for d in b.get("network", [])]
    lines += ["", f'Das {t["flagged"]} previsões que atingiram o corte, {t["hits"]} tiveram chuva e '
              f'{t["false_alarms"]} ficaram abaixo de 0,2 mm. Estes falsos se distribuíram por '
              f'{t["false_sites"]} estações e {t["false_hours"]} horas distintas. Agrupá-los em '
              f'horas consecutivas na mesma estação dá {t["false_runs"]} sequências. '
              "Não há registro de notificações reais neste teste.", "",
              "## Frequência por faixa de chance", "",
              "Os percentuais da primeira coluna vêm da previsão. A coluna de frequência usa "
              "apenas as medições disponíveis. As faixas podem reunir poucas horas independentes.", "",
              *headers]
    labels = {"0":"Zero", "0-10":"Acima de 0 e abaixo de 10%", "10-30":"10% a menos de 30%",
              "30-60":"30% a menos de 60%", "60-100":"60% a 100%"}
    lines += [row(labels[d["key"]], d) for d in b.get("probability", [])]
    lines += ["", "## Poderia haver diferença de uma hora?", "",
              f'Usamos {timing["n"]} previsões disponíveis antes do início da hora anterior, '
              "com as três medições válidas. O erro médio quadrático das chances (Brier) é menor "
              "quando a previsão fica mais perto da ocorrência. As frequências de chuva também mudam. "
              "Nenhum horário foi corrigido e uma chuva próxima não vira acerto.", "",
              "| Hora observada | Ocorrências | Brier |", "|---|---:|---:|"]
    for label, key in (("Uma hora antes", "previous"), ("Hora prevista", "exact"), ("Uma hora depois", "next")):
        lines.append(f'| {label} | {timing["events"][key]} | {fmt(timing["brier"][key], 4)} |')
    lines += ["", f'Entre os {sum(context.values())} falsos nessa amostra, em {context["neither"]} '
              "também não houve chuva de pelo menos 0,2 mm nas duas horas vizinhas. "
              f'Choveu só na anterior em {context["previous_only"]}, só na seguinte em '
              f'{context["next_only"]} e em ambas em {context["both"]}.', "",
              "## Distância entre o local da consulta e o pluviômetro", "",
              "A API devolve uma posição para cada consulta agrupada. A distância até essa posição "
              "não informa a resolução de cada modelo. As duas tabelas usam a mesma chance do aplicativo "
              "e agrupam os resultados por duas referências geográficas. As faixas podem ter climas "
              "e cobertura de medições diferentes. A distância sozinha não explica os erros."]
    names = {"0-5":"Menos de 5 km", "5-10":"5 a <10 km", "10-15":"10 a <15 km",
             "15+":"15 km ou mais", "unknown":"Sem distância verificável"}
    for family, label in (("detailed", "Modelos detalhados"), ("ensemble", "Conjuntos de cenários")):
        lines += ["", "### " + label, "", *headers]
        lines += [row(names[d["key"]], d) for d in b[family]]
    lines += ["", "Os resultados são descritivos. Uma estação pode passar várias horas sob o "
              "mesmo episódio de chuva. Leituras do Cemaden são provisórias. A auditoria não altera "
              "horários, alertas ou pesos.", "",
              "[Detalhes por estação, hora e região](sources.json) · "
              "[Método e limitações](https://github.com/antrologos/tempo-no-caminho/blob/main/lab/FONTES.md)", ""]
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=Path("lab/data"))
    parser.add_argument("--output", type=Path, default=Path("lab/reports"))
    parser.add_argument("--as-of", type=utc, help="Corte exclusivo ISO 8601 com fuso")
    args = parser.parse_args()
    report = evaluate(args.data, args.data.parent/"benchmarks", clock=lambda:args.as_of or s.now())
    atomic(args.output/"sources.json", encode(report))
    atomic(args.output/"sources.md", markdown(report).encode("utf8"))
    print(report["total"])


if __name__ == "__main__":
    main()
