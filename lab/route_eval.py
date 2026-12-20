"""Passagens simuladas em instrumentos públicos. Nenhuma consulta ou mudança no aplicativo."""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from datetime import datetime, timedelta
import json
from pathlib import Path

from . import operational as op, sources as s
from .collect import HOUR, atomic, encode, read
from .science.archive import batches, numeric, utc
from .science.metrics import Scores, ratio

# Dois trajetos por região. Cada ponto participa de uma única sequência.
# A hora identifica o início do intervalo de 60 minutos do pluviômetro.
ROUTES = (
    ("Boa Vista → Pacaraima", (("CM9741", 0), ("CM18271", 3))),
    ("Belém → Tomé-Açu", (("IN81680", 0), ("IN81711", 4))),
    ("Campina Grande → Cabaceiras → Arcoverde", (("CM6816", 0), ("IN81915", 1), ("IN81953", 4))),
    ("Salvador → Lauro de Freitas → Itabaianinha", (("IN86678", 0), ("CM3249", 1), ("IN86638", 4))),
    ("Brasília → Alexânia → Morrinhos", (("IN86715", 0), ("CM6761", 1), ("IN86755", 5))),
    ("Águas Emendadas → Cidade Estrutural → Luziânia", (("IN86716", 0), ("CM7876", 1), ("IN86736", 2))),
    ("Petrópolis → Nova Friburgo", (("CM3321", 0), ("IN86889", 2))),
    ("Vitória → Linhares", (("CM6208", 0), ("IN86805", 2))),
    ("Curitiba → Paranaguá", (("IN86933", 0), ("CM6358", 2))),
    ("Porto Alegre → Canela", (("IN86988", 0), ("IN86980", 2))),
)
FIRST = datetime(2026, 12, 19, 6, tzinfo=s.UTC)  # primeira janela do arquivo operacional
STEP = 6 * HOUR
ALERT = .30
EVENTS = {"rain": ("pop", .2), "heavy": ("p6", 6)}


def forecasts(files, panels, archive, sites, counts, cutoff):
    """Lê apenas resultados congelados, sem recriar previsões nem escolher pelo desfecho."""
    selected = {}
    for decision, raw, info in files["forecasts"]:
        departure = FIRST + ((decision - FIRST) // STEP + 1) * STEP
        if departure >= cutoff:
            continue
        panel = panels[info["panel_sha256"]]
        if panel not in op.NETWORK:
            continue
        source = op.NETWORK[panel]
        digest = s.digest(raw.read_bytes())
        if digest != info["sha256"]:
            raise ValueError("arquivo de previsões alterado")
        path = archive / decision.strftime("%Y/%m/%d") / (digest + ".json")
        if not path.is_file():
            counts["missing_snapshot"] += 1
            continue
        meta = json.loads(path.read_bytes())
        payload = path.with_suffix(".jsonl.gz")
        generated = utc(meta["generated_at"])
        if (meta["schema"] != 1 or meta["input"] != digest or meta["panel"] != panel
                or utc(meta["decision_at"]) != decision or generated < decision
                or meta["sha256"] != s.digest(payload.read_bytes())):
            raise ValueError("fotografia operacional inconsistente")
        if generated >= departure or generated - decision > HOUR/2:
            counts["late_or_replayed"] += 1
            continue
        # Uma só rodada por rede na saída. Não preencher lacunas com previsões antigas.
        key = departure, source
        if key in selected:
            counts["superseded"] += 1
        selected[key] = (meta, payload)
    needed = {point for _, stops in ROUTES for point, _ in stops}
    values = {}
    for (departure, source), (meta, path) in selected.items():
        seen = set()
        for row in read(path):
            point, end = row["point"], utc(row["end"])
            if (point not in sites or sites[point]["region"] != row["region"]
                    or sites[point]["network"] != source or (point, end) in seen
                    or end.minute or end.second or end.microsecond
                    or end-HOUR < utc(meta["decision_at"])):
                raise ValueError("ponto ou hora incompatível no arquivo operacional")
            seen.add((point, end))
            if point not in needed or not departure < end <= departure + STEP:
                continue
            values[point, end] = row["app"]
        if len(seen) != meta["records"]:
            raise ValueError("contagem de previsões divergente")
    counts["snapshots"] = len(selected)
    return values, {key: (meta["release"], meta["engine"]) for key, (meta, _) in selected.items()}


def measured(obs, point, source, end):
    channels = (source, "NOAA-GHCNh") if source == "INMET" else (source,)
    for channel in channels:
        row = obs.get((point, channel, end))
        if row:
            mm = numeric(row.values.get("precipitation_mm"), 0)
            if mm is not None and mm <= 500:
                return mm, channel
    return None, None


class Score:
    """Avalia pares individuais e saídas completas com denominadores distintos."""

    def __init__(self):
        self.points = Scores(ALERT)
        self.trips = Counter()
        self.errors = []

    def add(self, stops, probabilities, observed, threshold):
        warned, wet = [], []
        missing_forecast = missing_observation = False
        self.trips["scheduled"] += 1
        for (_, offset), p, mm in zip(stops, probabilities, observed, strict=True):
            p = numeric(p, 0)
            if p is not None and p > 1:
                p = None
            mm = numeric(mm, 0)
            y = int(mm >= threshold) if mm is not None and mm <= 500 else None
            self.points.add(p, y)
            missing_forecast |= p is None
            missing_observation |= y is None
            if p is not None and p >= ALERT:
                warned.append(offset)
            if y:
                wet.append(offset)
            if p is None:
                self.trips["unforecast_wet_points"] += int(y == 1)
        self.trips["missing_forecast"] += missing_forecast
        self.trips["missing_observation"] += missing_observation
        if missing_observation or missing_forecast:
            return
        self.trips["complete"] += 1
        if wet and warned:
            self.trips["hits"] += 1
            self.trips["hits_without_shared_stop"] += not bool(set(wet) & set(warned))
            self.errors.append(warned[0] - wet[0])
        elif wet:
            self.trips["misses"] += 1
        elif warned:
            self.trips["false_alarms"] += 1
        else:
            self.trips["correct_negatives"] += 1

    def summary(self):
        t, p, errors = self.trips, self.points.summary(), self.errors
        return {
            **{k: t[k] for k in ("scheduled", "complete", "missing_forecast", "missing_observation",
                "hits", "misses", "false_alarms", "correct_negatives", "hits_without_shared_stop",
                "unforecast_wet_points")},
            "coverage": ratio(t["complete"], t["scheduled"]),
            "false_alarm_ratio": ratio(t["false_alarms"], t["hits"] + t["false_alarms"]),
            "miss_rate": ratio(t["misses"], t["hits"] + t["misses"]),
            "first_encounter": {"n": len(errors), "bias_h": ratio(sum(errors), len(errors)),
                                "mae_h": ratio(sum(map(abs, errors)), len(errors))},
            "checkpoints": {k: p[k] for k in ("opportunities", "forecasts", "observations", "n",
                "coverage", "hits", "false_alarms", "misses", "correct_negatives", "brier")},
        }


def evaluate(data, archive, clock=s.now, days=30):
    cutoff = clock()
    since = max(FIRST, cutoff - timedelta(days=days))
    counts = Counter()
    files, panels = batches(data, since-STEP, cutoff, counts)
    sites = {p["point_id"]: dict(p, network=op.NETWORK[panel.name])
             for panel in (s.STATIONS, s.CEMADEN) for p in s.read_panel(panel)}
    values, versions = forecasts(files, panels, archive, sites, counts, cutoff)
    obs = op.observations(files, panels, sites, since, cutoff, counts)
    totals = {event: Score() for event in EVENTS}
    by_engine = defaultdict(Score)
    routes = []
    start = FIRST + ((since-FIRST) // STEP) * STEP
    if start < since:
        start += STEP
    for name, stops in ROUTES:
        region, = {sites[p]["region"] for p, _ in stops}
        scores = {event: Score() for event in EVENTS}
        departure = start
        while departure < cutoff:
            if departure + (stops[-1][1] + 1)*HOUR >= cutoff:
                counts["pending_trips"] += 1
                break
            observations, inputs, engines = [], [], set()
            for point, offset in stops:
                end = departure + (offset + 1)*HOUR
                source = sites[point]["network"]
                mm, channel = measured(obs, point, source, end)
                if channel:
                    counts[channel] += 1
                observations.append(mm)
                inputs.append(values.get((point, end), {}))
                engines.add(versions.get((departure, source)))
            if len(engines - {None}) > 1:
                counts["mixed_engine_trips"] += 1
                inputs = [{} for _ in stops]
            for event, (field, threshold) in EVENTS.items():
                probabilities = [app.get(field) for app in inputs]
                for score in (totals[event], scores[event]):
                    score.add(stops, probabilities, observations, threshold)
                if len(engines) == 1 and None not in engines:
                    release, engine = next(iter(engines))
                    by_engine[release, engine, event].add(stops, probabilities, observations, threshold)
            departure += STEP
        routes.append(dict(name=name, region=region, stops=stops,
                           **{k: score.summary() for k, score in scores.items()}))
    return dict(schema=1, since=s.iso(since), as_of=s.iso(cutoff), status="descriptive_only",
                publish_allowed=False, counts=counts, alert=ALERT,
                thresholds_mm={k:v for k, (_, v) in EVENTS.items()}, routes=routes,
                totals={k:score.summary() for k, score in totals.items()},
                by_engine=[dict(release=release, engine=engine, event=event, **score.summary())
                           for (release, engine, event), score in sorted(by_engine.items())])


def markdown(report):
    def fmt(value):
        return "—" if value is None else f"{value:.2f}".replace(".", ",")

    def events(t, key):
        return str(t[key]) if t["complete"] else "—"

    lines = ["# Chuva em passagens simuladas", "",
             f'Janela de {report["since"]} até {report["as_of"]}. Horas UTC. '
             'Dez sequências de estações públicas, sem GPS dos usuários.', "",
             "Só entram no placar saídas com previsão e medição em todos os pontos. "
             "A cobertura inclui saídas sem dados no denominador. Um aviso exige ao menos 30% "
             "em algum ponto. O evento exige chuva medida em algum dos horários de passagem.", "",
             "| Chuva na hora | Completas / previstas no calendário | Com aviso e chuva | Falsos | Perdas | Sem aviso e sem chuva |",
             "|---|---:|---:|---:|---:|---:|"]
    for event, label in (("rain", "≥ 0,2 mm"), ("heavy", "≥ 6 mm")):
        t = report["totals"][event]
        lines.append(f'| {label} | {t["complete"]}/{t["scheduled"]} | {events(t,"hits")} | '
                     f'{events(t,"false_alarms")} | {events(t,"misses")} | {events(t,"correct_negatives")} |')
    rain = report["totals"]["rain"]
    p, first = rain["checkpoints"], rain["first_encounter"]
    lines += ["", f'Para chuva de 0,2 mm ou mais, houve {p["n"]}/{p["opportunities"]} pares de ponto e hora. '
              f'Faltou previsão em {rain["missing_forecast"]} saídas e medição em {rain["missing_observation"]}. '
              'As lacunas podem coincidir.', "",
              (f'Entre os pares válidos houve {p["false_alarms"]} avisos falsos e {p["misses"]} perdas. '
               if p["n"] else "Ainda não há pares válidos. ") +
              f'Em {rain["unforecast_wet_points"]} passagens com chuva medida faltou previsão.', "",
              (f'Em {first["n"]} saídas houve aviso e chuva, das quais {rain["hits_without_shared_stop"]} '
               f'sem coincidência de ponto. A diferença absoluta média entre o primeiro aviso e o primeiro '
               f'ponto com chuva foi de {fmt(first["mae_h"])} h. A hora exata de início é desconhecida.'
               if first["n"] else "Ainda não há saídas completas com aviso e chuva para comparar horários."), "",
              "Os números descrevem o painel e incluem versões distintas. Há dependência entre episódios. "
              "O ensaio não mede a precisão da navegação, o trecho entre estações ou a rede viária inteira. "
              "As leituras do Cemaden são provisórias. Nenhum peso é alterado.", "",
              "## Por percurso · chuva de pelo menos 0,2 mm", "",
              "| Região | Percurso | Completas / programadas | Falsos | Perdas | Pares de ponto e hora |",
              "|---|---|---:|---:|---:|---:|"]
    for route in report["routes"]:
        r = route["rain"]
        p = r["checkpoints"]
        lines.append(f'| {route["region"]} | {route["name"]} | {r["complete"]}/{r["scheduled"]} | '
                     f'{events(r,"false_alarms")} | {events(r,"misses")} | {p["n"]}/{p["opportunities"]} |')
    return "\n".join([*lines, "", "[Métricas completas](routes.json) · "
                      "[Método e fontes](https://github.com/antrologos/tempo-no-caminho/blob/main/lab/ROTA.md)", ""])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=Path("lab/data"))
    parser.add_argument("--output", type=Path, default=Path("lab/reports"))
    parser.add_argument("--benchmarks", type=Path, help="Fotografias geradas por lab.operational")
    args = parser.parse_args()
    report = evaluate(args.data, args.benchmarks or args.data.parent / "benchmarks")
    atomic(args.output/"routes.json", encode(report))
    atomic(args.output/"routes.md", markdown(report).encode("utf8"))
    print(report["totals"]["rain"])


if __name__ == "__main__":
    main()
