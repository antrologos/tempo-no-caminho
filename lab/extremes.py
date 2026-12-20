"""Auditoria de chuva por hora nas estações, sem refazer previsões nem treinar modelos."""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from datetime import timedelta
import json
from pathlib import Path

from . import operational as op, sources as s
from .collect import HOUR, atomic, encode, read
from .route_eval import measured, probability
from .science.archive import CORE, ENSEMBLES, batches, numeric, utc
from .science.metrics import Scores, ratio
from .science.report import horizon

EVENTS = {"rain": ("pop", .2), "heavy": ("p6", 6)}
ALERT = .30
# Primeiro intervalo iniciado após o lançamento da coleta operacional em tempo hábil.
LAUNCH = utc("2026-12-19T16:00:00Z")


def raw_diagnostics(models):
    """As famílias são dependentes. O máximo é diagnóstico, nunca chance ou limite físico."""
    counts = {}
    for family in ENSEMBLES:
        members = [x for x in models.get(family, ()) if x is not None]
        counts[family] = dict(n=len(members), maximum_mm=max(members, default=None),
                              ge6=sum(x >= 6 for x in members))
    deterministic = {model: models.get(model) for model in CORE}
    return dict(deterministic_mm=deterministic, ensemble=counts,
                members=sum(c["n"] for c in counts.values()),
                members_ge6=sum(c["ge6"] for c in counts.values()),
                maximum_mm=max((c["maximum_mm"] for c in counts.values() if c["n"]), default=None))


def selected(files, panels, archive, sites, since, cutoff, counts):
    """Uma emissão por ponto e hora. Não usar a resposta do instrumento na seleção."""
    seen = set()
    for batch in reversed(files["forecasts"]):
        decision, raw, info = batch
        panel = panels[info["panel_sha256"]]
        if panel not in op.NETWORK:
            continue
        signature = s.digest(raw.read_bytes())
        if signature != info["sha256"]:
            raise ValueError("previsões incompatíveis com o manifesto")
        manifest = archive / decision.strftime("%Y/%m/%d") / (signature + ".json")
        if not manifest.exists():
            counts["no_snapshot"] += 1
            continue
        meta = json.loads(manifest.read_bytes())
        payload = manifest.with_suffix(".jsonl.gz")
        generated = utc(meta["generated_at"])
        if (meta["schema"] != 1 or meta["input"] != signature or meta["panel"] != panel
                or utc(meta["decision_at"]) != decision or generated < decision
                or meta["sha256"] != s.digest(payload.read_bytes())):
            raise ValueError("fotografia operacional inconsistente")
        if generated - decision > HOUR/2 or generated >= cutoff:
            counts["late_or_replayed_batches"] += 1
            continue
        counts["eligible_batches"] += 1
        keys, series = set(), None
        for row in read(payload):
            point, end = row["point"], utc(row["end"])
            start = end - HOUR
            key = point, end
            if (point not in sites or sites[point]["network"] != op.NETWORK[panel]
                    or sites[point]["region"] != row["region"] or key in keys
                    or end.minute or end.second or end.microsecond or start < decision):
                raise ValueError("ponto ou hora inválida na fotografia")
            keys.add(key)
            if start < since or end >= cutoff or generated >= start:
                continue
            if key in seen:
                counts["earlier_releases"] += 1
                continue
            seen.add(key)
            if series is None:
                series = op.compact(batch, counts)
            models = series.get(point, {}).get(end)
            if models is None:
                raise ValueError("previsão sem insumos de origem")
            # Conferir os três conjuntos diretamente no lote, inclusive lacunas.
            for event, (_, threshold) in EVENTS.items():
                if row[event] != op.references(models, threshold):
                    raise ValueError("referências incompatíveis com as previsões originais")
            yield meta, row, end, models
        if len(keys) != meta["records"]:
            raise ValueError("contagem de previsões divergente")


def metrics(score):
    d = score.summary()
    return {k: d[k] for k in ("n", "brier", "hits", "misses", "false_alarms",
                               "correct_negatives", "pod", "far", "mean_probability_bias")}


class Evaluation:
    """Separa todos os pares disponíveis do subconjunto com referência comum."""

    def __init__(self):
        self.app, self.paired, self.equal = Scores(ALERT), Scores(ALERT), Scores(ALERT)
        self.zero = Counter()
        self.absent_events = 0

    def add(self, p, ref, observed):
        self.app.add(p, observed)
        if observed is None:
            return
        if p is None:
            self.absent_events += observed
            return
        if p == 0:
            self.zero["n"] += 1
            self.zero["events"] += observed
        elif p < .005:
            self.zero["rounded_n"] += 1
            self.zero["rounded_events"] += observed
        if ref is not None:
            self.paired.add(p, observed)
            self.equal.add(ref, observed)

    def result(self):
        zeros = {key:self.zero[key] for key in ("n", "events", "rounded_n", "rounded_events")}
        zeros["observed_frequency"] = ratio(zeros["events"], zeros["n"])
        # Análise de sensibilidade. O teste de qualquer sinal usa os mesmos pares.
        any_signal = dict(hits=self.app.tp + self.app.fn - zeros["events"],
                          misses=zeros["events"],
                          false_alarms=self.app.fp + self.app.tn - zeros["n"] + zeros["events"],
                          correct_negatives=zeros["n"] - zeros["events"])
        return dict(eligible=self.app.potential, measured=self.app.observed, any_signal=any_signal,
                    forecasts=self.app.forecasts, events_without_probability=self.absent_events,
                    zeros=zeros, all_app=metrics(self.app),
                    paired_app=metrics(self.paired), paired_equal=metrics(self.equal))


def evaluate(data, archive, clock=s.now, days=30):
    cutoff = clock()
    since = min(cutoff, max(LAUNCH, cutoff - timedelta(days=days)))
    counts, channels = Counter(), Counter()
    # Incluir previsões emitidas antes do início da janela, se a hora alvo estiver nela.
    files, panels = batches(data, since-72*HOUR, cutoff, counts)
    sites = {p["point_id"]: dict(p, network=op.NETWORK[panel.name])
             for panel in (s.STATIONS, s.CEMADEN) for p in s.read_panel(panel)}
    observations = op.observations(files, panels, sites, since, cutoff, counts)
    unpaired = {(point, end) for point, _, end in observations if point in sites and since <= end-HOUR}
    groups = defaultdict(lambda: {event:Evaluation() for event in EVENTS})
    cases, stations, hours = [], set(), set()
    volumes = Scores()
    for meta, row, end, models in selected(files, panels, archive, sites, since, cutoff, counts):
        point, app = row["point"], row["app"]
        site = sites[point]
        source = site["network"]
        start = end - HOUR
        lead = horizon((start-utc(meta["generated_at"]))/HOUR)
        unpaired.discard((point, end))
        mm, channel = measured(observations, point, source, end, site)
        if mm is not None:
            channels[channel] += 1
            stations.add(point)
            hours.add(end)
        dimensions = [("all", "all"), ("region", row["region"]), ("network", source),
                      ("lead", lead), ("engine", (meta["release"], meta["engine"]))]
        for event, (field, threshold) in EVENTS.items():
            observed = int(mm >= threshold) if mm is not None else None
            p, ref = probability(app.get(field)), probability(row[event].get("equal"))
            for key in dimensions:
                groups[key][event].add(p, ref, observed)
        if mm is None or mm < 6:
            continue
        p6 = probability(app.get("p6"))
        median = numeric(app.get("median"), 0)
        volumes.add(median, mm)
        raw = raw_diagnostics(models)
        cases.append(dict(point=point, name=site["name"], region=site["region"], channel=channel,
                          start=s.iso(start), end=s.iso(end), volume_mm=mm, median_mm=median,
                          wet_median_mm=numeric(app.get("wet_median"), 0), pop=probability(app.get("pop")),
                          p6=p6, equal_p6=row["heavy"].get("equal"), raw=raw,
                          release=meta["release"], engine=meta["engine"], input=meta["input"],
                          decision_at=meta["decision_at"], generated_at=meta["generated_at"]))
    outside = Counter()
    for point, end in unpaired:
        mm, _ = measured(observations, point, sites[point]["network"], end, sites[point])
        if mm is not None:
            outside["measured"] += 1
            for event, (_, threshold) in EVENTS.items():
                outside[event] += int(mm >= threshold)
    results = defaultdict(list)
    for (dimension, key), pair in sorted(groups.items()):
        if dimension == "all":
            continue
        name = dict(release=key[0], engine=key[1]) if dimension == "engine" else {dimension:key}
        results[dimension].append(dict(**name, **{k:v.result() for k,v in pair.items()}))
    first = since.replace(minute=0, second=0, microsecond=0)
    if first < since:
        first += HOUR
    n_hours = max(0, (cutoff - timedelta(microseconds=1) - first)//HOUR)
    calendar = dict(available_sites=len(sites), elapsed_hours=n_hours,
                    opportunities=len(sites)*n_hours, first_start=s.iso(first) if n_hours else None)
    return dict(schema=1, as_of=s.iso(cutoff), since=s.iso(since), publish_allowed=False,
                calendar=calendar,
                status="descriptive_only", alert=ALERT, counts=counts, channels=channels,
                stations=len(stations), unique_hours=len(hours),
                without_eligible_snapshot={k:outside[k] for k in ("measured", *EVENTS)},
                total={k:v.result() for k,v in groups["all", "all"].items()},
                breakdown=results, median_on_heavy_mm=volumes.summary(),
                heavy_cases=sorted(cases, key=lambda c:(c["end"], c["point"])))


def markdown(report):
    def fmt(x, places=1):
        return "—" if x is None else f"{x:.{places}f}".replace(".", ",")

    def pct(x):
        return "—" if x is None else "0%" if x == 0 else "<0,1%" if x < .001 else fmt(100*x)+"%"

    n = report["calendar"]["opportunities"]
    rain, heavy = report["total"]["rain"], report["total"]["heavy"]
    lines = ["# Quando a chuva supera a previsão", "",
             f'De {report["since"]} até {report["as_of"]}. Horários em UTC. '
             f'Pares com medição em {report["stations"]} instrumentos e {report["unique_hours"]} horas distintas.', "",
             "Uma única previsão por estação e hora, registrada antes do início do intervalo. "
             "Aviso experimental a partir de 30%. As regras completas do celular podem produzir avisos diferentes.", "",
             f'Das {n} combinações de estação e hora do calendário, {rain["forecasts"]} tinham previsão '
             f'de chuva e {heavy["forecasts"]} tinham previsão do risco de pelo menos 6 mm. '
             "Este teste aceita atualizações até o início de cada hora, inclusive depois da partida simulada. "
             "Ele não mede disponibilidade no celular.", "",
             "| Chuva em 1 h | Pares válidos | Acertos com chuva | Perdas | Falsos avisos | Previsões de zero com medição | Ocorrências entre esses zeros |",
             "|---|---:|---:|---:|---:|---:|---:|"]
    for event, title in (("rain", "≥ 0,2 mm"), ("heavy", "≥ 6 mm")):
        d = report["total"][event]
        m, z = d["all_app"], d["zeros"]
        lines.append(f'| {title} | {m["n"]} | {m["hits"]} | {m["misses"]} | {m["false_alarms"]} | '
                     f'{z["n"]} | {z["events"]} |')
    outside = report["without_eligible_snapshot"]
    lines += ["", "Zero significa que o cálculo não atribuiu peso a cenários que atingissem o limiar. "
              "Ainda pode chover mais do que todos os cenários indicam.", "",
              f'Horas medidas sem registro antecipado elegível · {outside["measured"]}, '
              f'das quais {outside["heavy"]} com pelo menos 6 mm. Com registro elegível e sem chance '
              f'calculada para esse volume, houve {heavy["events_without_probability"]} ocorrências. '
              "Essas lacunas ficam fora das perdas.", "",
              "## E se qualquer chance acima de zero gerasse aviso?", "",
              "Simulação exploratória com os mesmos pares. Se nenhum cenário atinge o limiar, "
              "reduzir o corte da chance ainda deixa passar a ocorrência.", "",
              "| Chuva | Avisos adicionais corretos | Falsos avisos adicionais | Perdas que restariam |",
              "|---|---:|---:|---:|"]
    for event, title in (("rain", "≥ 0,2 mm"), ("heavy", "≥ 6 mm")):
        d = report["total"][event]
        base, alt = d["all_app"], d["any_signal"]
        lines.append(f'| {title} | {alt["hits"]-base["hits"]} | '
                     f'{alt["false_alarms"]-base["false_alarms"]} | {alt["misses"]} |')
    lines += ["", "## Comparação nas mesmas estações e horas", "",
              "Inclui apenas pares com probabilidade do aplicativo e três conjuntos completos. "
              "Cada conjunto recebe um terço do peso na referência. Brier menor indica erro médio menor. "
              "Horas secas dominam amostras curtas.", "",
              "| Chuva | Cálculo | Pares | Perdas | Falsos avisos | Brier |",
              "|---|---|---:|---:|---:|---:|"]
    for event, title in (("rain", "≥ 0,2 mm"), ("heavy", "≥ 6 mm")):
        for key, label in (("paired_app", "Aplicativo"), ("paired_equal", "Referência")):
            m = report["total"][event][key]
            lines.append(f'| {title} | {label} | {m["n"]} | {m["misses"]} | {m["false_alarms"]} | {fmt(m["brier"], 4)} |')
    lines += ["", "## Registros mais recentes de pelo menos 6 mm em uma hora", "",
              "O máximo considera os membros disponíveis das três famílias no horário indicado. "
              "A mediana considera os modelos detalhados. O aplicativo pode também usar horários vizinhos.", "",
              "| Início UTC | Local | Versão | Medido | Mediana | Máximo dos conjuntos | Membros ≥ 6 mm / válidos | Chance ≥ 0,2 mm | Chance ≥ 6 mm |",
              "|---|---|---|---:|---:|---:|---:|---:|---:|"]
    for c in reversed(report["heavy_cases"][-25:]):
        raw = c["raw"]
        lines.append(f'| {c["start"][:13].replace("T", " ")}h | {c["name"]} | {c["release"]} | '
                     f'{fmt(c["volume_mm"])} | {fmt(c["median_mm"], 2)} | {fmt(raw["maximum_mm"], 2)} | '
                     f'{raw["members_ge6"]}/{raw["members"]} | {pct(c["pop"])} | {pct(c["p6"])} |')
    lines += ["", "Volumes em mm. Dados do Cemaden são provisórios. As horas podem pertencer ao mesmo episódio. "
              "Este recorte combina versões e não autoriza recalibração.", "",
              "[Todos os registros e recortes por versão, antecedência, rede e região](extremes.json) · "
              "[Método](https://github.com/antrologos/tempo-no-caminho/blob/main/lab/EXTREMES.md)", ""]
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=Path("lab/data"))
    parser.add_argument("--output", type=Path, default=Path("lab/reports"))
    parser.add_argument("--as-of", type=utc, help="Corte ISO 8601 exclusivo com fuso")
    args = parser.parse_args()
    report = evaluate(args.data, args.data.parent/"benchmarks", clock=lambda:args.as_of or s.now())
    atomic(args.output/"extremes.md", markdown(report).encode("utf8"))
    atomic(args.output/"extremes.json", encode(report))
    print(report["total"]["heavy"])


if __name__ == "__main__":
    main()
