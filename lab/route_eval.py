"""Passagens simuladas em instrumentos públicos. Nenhuma consulta ou mudança no aplicativo."""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import datetime, timedelta
import json
from pathlib import Path

from . import operational as op, sources as s
from .collect import HOUR, atomic, encode, read
from .route_observations import missing_index, missing_reason
from .route_report import audit_csv, markdown
from .route_panel import EXPANDED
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
MAX_AGE = 2 * STEP
# A lista ampliada e a nova regra foram definidas depois de inspecionar o histórico.
PROSPECTIVE = datetime(2026, 12, 20, 18, tzinfo=s.UTC)


@dataclass
class Snapshot:
    decision: datetime
    generated: datetime
    version: tuple[str, str]
    rows: dict


def forecasts(files, panels, archive, sites, counts, cutoff):
    """Lê apenas resultados congelados, sem recriar previsões nem escolher pelo desfecho."""
    selected = defaultdict(list)
    needed = {point for _, stops in ROUTES + EXPANDED for point, _ in stops}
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
        snapshot = Snapshot(decision, generated, (meta["release"], meta["engine"]), {})
        seen = set()
        for row in read(payload):
            point, end = row["point"], utc(row["end"])
            if (point not in sites or sites[point]["region"] != row["region"]
                    or sites[point]["network"] != source or (point, end) in seen
                    or end.minute or end.second or end.microsecond
                    or end-HOUR < decision):
                raise ValueError("ponto ou hora incompatível no arquivo operacional")
            seen.add((point, end))
            if point not in needed or not departure < end <= departure + MAX_AGE:
                continue
            snapshot.rows[point, end] = row["app"]
        if len(seen) != meta["records"]:
            raise ValueError("contagem de previsões divergente")
        counts["snapshots"] += 1
        # A rodada anterior pode prever a mesma hora. Nunca deslocar a hora prevista.
        for start in (departure, departure + STEP):
            if start < cutoff and start - decision <= MAX_AGE:
                selected[start, source].append(snapshot)
    return selected


def probability(value):
    p = numeric(value, 0)
    return p if p is not None and p <= 1 else None


def select(candidates, departure, sources):
    """Fixar a versão pelo horário e pela rede antes de consultar as medições."""
    available = {src: candidates.get((departure, src), ()) for src in sources}
    primary = {src: seq[-1] for src, seq in available.items()
               if seq and departure - seq[-1].decision <= STEP}
    versions = {item.version for item in primary.values()}
    if len(versions) > 1:
        return {}, {}, True
    latest = max((seq[-1] for seq in available.values() if seq),
                 key=lambda x: (x.decision, x.generated, x.version), default=None)
    if not latest:
        return {}, {}, False
    compatible = {src: [x for x in reversed(seq) if x.version == latest.version]
                  for src, seq in available.items()}
    return primary, compatible, False


def choose(primary, compatible, key, field):
    """Manter inclusive uma probabilidade zero. Só preencher um valor ausente ou inválido."""
    for item in compatible:
        p = probability(item.rows.get(key, {}).get(field))
        if p is not None:
            return p, item, item is not primary
    return None, None, False


def measured(obs, point, source, end, site):
    channels = (source, "NOAA-GHCNh") if source == "INMET" else (source,)
    for channel in channels:
        row = obs.get((point, channel, end))
        expected = site.get("station_id") if source == "CEMADEN" else site.get("inmet_id") or site.get("wmo_id")
        if row and expected and row.station == expected and row.observed == end:
            mm = numeric(row.values.get("precipitation_mm"), 0)
            if mm is not None and mm <= 500:
                return mm, channel
    return None, None


class Score:
    """Avalia pares individuais e saídas completas com denominadores distintos."""

    def __init__(self):
        self.points = Scores(ALERT)
        self.partial_points = Scores(ALERT)
        self.trips = Counter()
        self.errors = []

    def add(self, stops, probabilities, observed, threshold):
        warned, wet, pairs = [], [], []
        missing_forecast = missing_observation = False
        self.trips["scheduled"] += 1
        for (_, offset), p, mm in zip(stops, probabilities, observed, strict=True):
            p = probability(p)
            mm = numeric(mm, 0)
            y = int(mm >= threshold) if mm is not None and mm <= 500 else None
            self.points.add(p, y)
            pairs.append((p, y))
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
            cause = ("missing_both" if missing_observation and missing_forecast else
                     "only_missing_forecast" if missing_forecast else "only_missing_observation")
            self.trips[cause] += 1
            partial = any(p is not None and y is not None for p, y in pairs)
            self.trips["partial" if partial else "no_pairs"] += 1
            if partial:
                for p, y in pairs:
                    self.partial_points.add(p, y)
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
        t, errors = self.trips, self.errors
        return {
            **{k: t[k] for k in ("scheduled", "complete", "missing_forecast", "missing_observation",
                "hits", "misses", "false_alarms", "correct_negatives", "hits_without_shared_stop",
                "partial", "no_pairs", "only_missing_forecast", "only_missing_observation",
                "missing_both", "unforecast_wet_points")},
            "coverage": ratio(t["complete"], t["scheduled"]),
            "false_alarm_ratio": ratio(t["false_alarms"], t["hits"] + t["false_alarms"]),
            "miss_rate": ratio(t["misses"], t["hits"] + t["misses"]),
            "first_encounter": {"n": len(errors), "bias_h": ratio(sum(errors), len(errors)),
                                "mae_h": ratio(sum(map(abs, errors)), len(errors))},
            "checkpoints": point_summary(self.points),
            "partial_checkpoints": point_summary(self.partial_points),
        }


def point_summary(score):
    result = score.summary()
    return {k: result[k] for k in ("opportunities", "forecasts", "observations", "n",
            "coverage", "hits", "false_alarms", "misses", "correct_negatives", "brier")}


def new_scores():
    return {event: Score() for event in EVENTS}


def summaries(scores):
    return {event: score.summary() for event, score in scores.items()}


def evaluate_panel(panel, design, start, cutoff, sites, candidates, obs, gaps, audit):
    totals, strict, prospective, recovered = (new_scores() for _ in range(4))
    counts, missing = Counter(), Counter()
    coverage = defaultdict(lambda: dict(opportunities=0, forecasts=0, observations=0,
                                      n=0, fallback=0, channels=Counter(), missing=Counter()))
    by_engine = defaultdict(Score)
    routes = []
    for name, stops in design:
        region, = {sites[p]["region"] for p, _ in stops}
        sources = [sites[p]["network"] for p, _ in stops]
        scores = new_scores()
        departure = start
        while departure < cutoff:
            if departure + (stops[-1][1] + 1)*HOUR >= cutoff:
                counts["pending_trips"] += 1
                break
            primary, compatible, mixed = select(candidates, departure, sources)
            if mixed:
                counts["mixed_engine_trips"] += 1
            measurements, inputs = [], []
            for (point, offset), source in zip(stops, sources, strict=True):
                end = departure + (offset + 1)*HOUR
                key = point, end
                predictions = {event: choose(primary.get(source), compatible.get(source, ()), key, field)
                               for event, (field, _) in EVENTS.items()}
                inputs.append(predictions)
                mm, channel = measured(obs, point, source, end, sites[point])
                measurements.append(mm)
                reason = None if channel else missing_reason(gaps, point, end, cutoff)
                if channel:
                    counts[channel] += 1
                else:
                    missing[reason] += 1
                p, _, backup = predictions["rain"]
                for group in (("region", region), ("network", source),
                              ("region_network", region, source), ("station", point),
                              ("daily", departure.date().isoformat(), region, source)):
                    row = coverage[group]
                    row["opportunities"] += 1
                    row["forecasts"] += p is not None
                    row["observations"] += mm is not None
                    row["n"] += p is not None and mm is not None
                    row["fallback"] += backup
                    row["channels" if channel else "missing"][channel or reason] += 1
                if audit is not None:
                    for event, (prob, item, fallback) in predictions.items():
                        audit.append(dict(panel=panel, route=name, departure=s.iso(departure),
                            prospective=departure >= PROSPECTIVE, point=point, region=region,
                            network=source, start=s.iso(end-HOUR), end=s.iso(end), mm=mm,
                            channel=channel, missing=reason, event=event, probability=prob,
                            fallback=fallback, mixed_versions=mixed,
                            decision=s.iso(item.decision) if item else None,
                            generated=s.iso(item.generated) if item else None,
                            age_h=round((departure-item.decision)/HOUR, 4) if item else None,
                            release=item.version[0] if item else None,
                            engine=item.version[1] if item else None))
            for event, (_, threshold) in EVENTS.items():
                selected = [row[event] for row in inputs]
                probabilities = [p for p, _, _ in selected]
                original = [None if backup else p for p, _, backup in selected]
                strict[event].add(stops, original, measurements, threshold)
                for score in (totals[event], scores[event]):
                    score.add(stops, probabilities, measurements, threshold)
                if departure >= PROSPECTIVE:
                    prospective[event].add(stops, probabilities, measurements, threshold)
                if any(backup for _, _, backup in selected) and all(
                        p is not None and mm is not None for p, mm in zip(probabilities, measurements, strict=True)):
                    recovered[event].add(stops, probabilities, measurements, threshold)
                # Manter as lacunas no denominador de cada versão identificada.
                if all(compatible.get(source) for source in sources):
                    release, engine = compatible[sources[0]][0].version
                    by_engine[release, engine, event].add(stops, probabilities, measurements, threshold)
                counts[event + "_fallback"] += sum(backup for _, _, backup in selected)
                counts[event + "_fallback_pairs"] += sum(
                    backup and mm is not None for (_, _, backup), mm in zip(selected, measurements, strict=True))
            departure += STEP
        routes.append(dict(name=name, region=region, stops=stops, **summaries(scores)))
    sections = defaultdict(list)
    for (dimension, *key), values in sorted(coverage.items()):
        fields = {"region": ("region",), "network": ("network",),
                  "region_network": ("region", "network"), "station": ("point",),
                  "daily": ("date", "region", "network")}[dimension]
        row = dict(zip(fields, key, strict=True))
        if dimension == "station":
            site = sites[row["point"]]
            row.update(name=site["name"], region=site["region"], network=site["network"])
        sections[dimension].append(dict(**row, **values))
    return dict(counts=counts, missing_reasons=missing, coverage=sections,
                totals=summaries(totals), strict_totals=summaries(strict),
                prospective=summaries(prospective), recovered=summaries(recovered), routes=routes,
                by_engine=[dict(release=release, engine=engine, event=event, **score.summary())
                           for (release, engine, event), score in sorted(by_engine.items())])


def evaluate(data, archive, clock=s.now, days=30, audit=None):
    cutoff = clock()
    since = max(FIRST, cutoff - timedelta(days=days))
    counts = Counter()
    files, panels = batches(data, since-MAX_AGE, cutoff, counts)
    sites = {p["point_id"]: dict(p, network=op.NETWORK[panel.name])
             for panel in (s.STATIONS, s.CEMADEN) for p in s.read_panel(panel)}
    candidates = forecasts(files, panels, archive, sites, counts, cutoff)
    obs = op.observations(files, panels, sites, since, cutoff, counts)
    gaps = missing_index(files, since, cutoff, sites)
    start = FIRST + ((since-FIRST) // STEP) * STEP
    if start < since:
        start += STEP
    args = start, cutoff, sites, candidates, obs, gaps, audit
    base = evaluate_panel("original", ROUTES, *args)
    base["counts"].update(counts)
    return dict(schema=2, since=s.iso(since), as_of=s.iso(cutoff), status="descriptive_only",
                prospective_since=s.iso(PROSPECTIVE), max_age_h=MAX_AGE/HOUR,
                publish_allowed=False, alert=ALERT, thresholds_mm={k:v for k, (_, v) in EVENTS.items()},
                **base, expanded=evaluate_panel("expanded", EXPANDED, *args))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=Path("lab/data"))
    parser.add_argument("--output", type=Path, default=Path("lab/reports"))
    parser.add_argument("--benchmarks", type=Path, help="Fotografias geradas por lab.operational")
    parser.add_argument("--as-of", type=utc, help="Corte ISO 8601 com fuso, exclusivo")
    args = parser.parse_args()
    audit = []
    report = evaluate(args.data, args.benchmarks or args.data.parent / "benchmarks",
                      clock=lambda: args.as_of or s.now(), audit=audit)
    atomic(args.output/"routes.json", encode(report))
    atomic(args.output/"routes.md", markdown(report).encode("utf8"))
    atomic(args.output/"routes-audit.csv", audit_csv(audit))
    print(report["totals"]["rain"])


if __name__ == "__main__":
    main()
