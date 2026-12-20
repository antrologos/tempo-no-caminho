"""Diagnóstico cronológico de superfície no INMET. Nunca muda a previsão do app."""
import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import datetime, timedelta
import json
from pathlib import Path

import numpy as np

from .. import sources
from ..collect import atomic
from .archive import CORE, HOUR, MODELS, batches, hour_matches, numeric, read_batch, utc
from .surface import FIELDS, Surface, value
from .surface_emos_math import fit
from .surface_emos_scores import ALERT, EVENTS, MIN_SAMPLE, summarize


DAY = timedelta(days=1)
TRAIN = 14 * DAY
TEST = 28 * DAY
VERSION = "surface-emos-2"
MAX_LEAD = 72*HOUR
GRACE = 48*HOUR
HORIZONS = ("0-6h", "6-24h", "24h+")
MIN_TRAIN = dict(pairs=200, hours=12, decisions=3, stations=20)


@dataclass(frozen=True, slots=True)
class Pair:
    point: str
    region: str
    decision: datetime
    end: datetime
    known: datetime
    xs: tuple
    y: float


def windows(as_of):
    """28 dias fechados e a fração corrente. O início dos cortes nunca flutua."""
    anchor = as_of.replace(hour=9, minute=0, second=0, microsecond=0)
    if anchor > as_of:
        anchor -= DAY
    start = anchor - TEST
    while start < as_of:
        yield start, min(as_of, start + DAY)
        start += DAY


def same_point(row, panel):
    ref = panel.get(row["point_id"])
    return bool(ref and all(row.get(k) == ref[k] for k in
                ("wmo_id", "wigos_id", "latitude", "longitude", "region")))


def load(root, since, end, counts):
    """Agrupa previsões sem consultar medições. Preserva a história das revisões."""
    panel = {p["point_id"]: p for p in sources.stations()}
    # Contagens de lotes fora do corte não pertencem ao relatório congelado.
    files, panels = batches(root, since, end, Counter())
    forecast = Surface()
    horizons = {}
    pending_long = None
    inputs = []
    seen = set()
    for batch in files["forecasts"]:
        decision, path, info = batch
        if panels[info["panel_sha256"]] != "stations.csv":
            continue
        inputs.append((info["data_type"], info["decision_at"], info["sha256"]))
        if decision in seen:
            raise ValueError(f"Decisão de superfície duplicada em {path}")
        seen.add(decision)
        frames = defaultdict(dict)
        for r in read_batch(batch, counts):
            if r["model"] not in MODELS or r.get("operational_only"):
                continue
            t = utc(r["valid_at"])
            if not decision < t or t-decision > MAX_LEAD:
                continue
            if not same_point(r, panel) or not hour_matches(r, t, required=True):
                counts["incompatible_forecast"] += 1
                continue
            if t >= end:
                if t-decision >= DAY and (pending_long is None or t < pending_long):
                    pending_long = t
                continue
            frame = frames[r["point_id"], t, r["region"]]
            if r["model"] in frame:
                raise ValueError(f"Previsão duplicada em {path}")
            frame[r["model"]] = r["values"]
        for (point, t, region), frame in frames.items():
            forecast.capture(point, t, region, decision, frame)
            # A mesma hora pode ser verificada com antecedências diferentes.
            # Cada faixa tem seleção e ajuste próprios, fora do agregado principal.
            for key, (_, duration, _, _) in FIELDS.items():
                lead = (t - duration - decision)/HOUR
                if lead >= 0:
                    horizon = HORIZONS[0 if lead < 6 else 1 if lead < 24 else 2]
                    horizons[point, t, key, horizon] = forecast.latest[point, t, key]
    obs = defaultdict(list)
    for batch in files["inmet"]:
        known, path, info = batch
        if panels[info["panel_sha256"]] != "stations.csv":
            continue
        inputs.append((info["data_type"], info["decision_at"], info["sha256"]))
        for r in read_batch(batch, counts):
            t = utc(r["valid_at"])
            if (r.get("distribution") != "WIS2" or r["model"] != "automatic"
                    or not same_point(r, panel) or not hour_matches(r, t, required=True)
                    or not r.get("observed_at") or utc(r["observed_at"]) != t
                    or not since < t <= utc(r["retrieved_at"])
                    or numeric(r.get("distance_km")) != 0 or numeric(r.get("elevation_delta_m")) != 0):
                counts["incompatible_observation"] += 1
                continue
            seq = r.get("bufr_update_sequence")
            if type(seq) is not int or not 0 <= seq <= 255:
                raise ValueError(f"Revisão BUFR sem ordem em {path}")
            history = obs[r["point_id"], t]
            if history and known == history[-1][0] and seq == history[-1][1]:
                raise ValueError(f"Observação ambígua em {path}")
            values = dict(r["values"]) if r["quality"] in ("ok", "partial") else {}
            values["wind_speed_10min_kmh"] = values.get("wind_speed_kmh") if (
                r.get("wind_average_minutes") == 10) else None
            history.append((known, seq, values))
    counts["forecast_batches"] = len(seen)
    counts["observation_hours"] = len(obs)
    counts["retransmissions"] = sum(len(v)-1 for v in obs.values())
    if pending_long is not None:
        counts["first_pending_24h_valid_at"] = sources.iso(pending_long)
    forecast.latest.update(horizons)
    return forecast.latest, obs, sources.digest(json.dumps(sorted(inputs)).encode())


def snapshot(obs, cutoff, *, verification=False):
    """Sequência e recepção mais recentes apenas entre as revisões já disponíveis."""
    out = {}
    for key, history in obs.items():
        limit = min(cutoff, key[1]+GRACE) if verification else cutoff
        row = max((h for h in history if h[0] < limit), key=lambda h: (h[1], h[0]), default=None)
        if row:
            out[key] = row
    return out


def select(latest, observed, start, end, *, verify_until=None):
    limit = verify_until or end
    selected = defaultdict(list)
    counts = {k: Counter(opportunities=0, complete=0, measured=0, paired=0) for k in FIELDS}
    for (point, valid, key), (decision, region, xs) in latest.items():
        if not (start <= decision < end and decision < valid < limit
                and valid-decision <= MAX_LEAD and decision <= valid - FIELDS[key][1]):
            continue
        counts[key]["opportunities"] += 1
        counts[key]["complete"] += int(None not in xs)
        hit = observed.get((point, valid))
        if not hit or not valid <= hit[0] < limit:
            continue
        y = value(hit[2], key, False)
        if y is None:
            continue
        counts[key]["measured"] += 1
        if None not in xs:
            counts[key]["paired"] += 1
            selected[key].append(Pair(point, region, decision, valid, hit[0], xs, y))
    return selected, counts


def support(rows):
    return dict(pairs=len(rows), hours=len({r.end for r in rows}),
                decisions=len({r.decision for r in rows}), stations=len({r.point for r in rows}))


def evaluate(data, as_of):
    if as_of.tzinfo is None:
        raise ValueError("Instante sem fuso")
    if tuple(MODELS) != (*CORE, "best_match") or len(CORE) != 4:
        raise ValueError("O painel de modelos mudou. Revise o protocolo EMOS.")
    as_of = utc(sources.iso(as_of))
    cuts = list(windows(as_of))
    counts = Counter()
    latest, obs, inputs = load(data, cuts[0][0]-TRAIN, as_of, counts)
    panels = {h: {} for h in ("latest", *HORIZONS)}
    for index, frame in latest.items():
        name = index[3] if len(index) == 4 else "latest"
        panels[name][index[:3]] = frame
    pending = counts.pop("first_pending_24h_valid_at", None)
    return dict(protocol=VERSION, publish_allowed=False, as_of=sources.iso(as_of), members=list(CORE),
                first_pending_24h_valid_at=pending,
                train_days=TRAIN.days, test_days=TEST.days, min_train=MIN_TRAIN, counts=counts,
                min_sample=MIN_SAMPLE, events=EVENTS, alarm_probability=ALERT,
                max_lead_h=MAX_LEAD/HOUR, observation_grace_h=GRACE/HOUR, inputs_sha256=inputs,
                horizons={h: run_panel(panels[h], obs, cuts, as_of) for h in HORIZONS},
                **run_panel(panels["latest"], obs, cuts, as_of))


def run_panel(latest, obs, cuts, as_of):
    scores = defaultdict(list)
    folds = []
    if latest:
        first = min(decision for decision, _, _ in latest.values())
        for start, end in cuts:
            if end <= first:
                continue
            training, _ = select(latest, snapshot(obs, start), start-TRAIN, start)
            # As decisões definem o dia. Validades e boletins podem atravessar as 09h.
            freeze = start + DAY + MAX_LEAD + GRACE
            limit = min(freeze, as_of)
            test, inventory = select(latest, snapshot(obs, limit, verification=True), start, end,
                                     verify_until=limit)
            fold = dict(cut=sources.iso(start), until=sources.iso(end), verify_until=sources.iso(limit),
                        closed=freeze <= as_of, fields={})
            for key in FIELDS:
                train = training[key]
                sample = support(train)
                entry = dict(train=sample, test=inventory[key], status="short_train",
                             last_training_observation=max((sources.iso(r.known) for r in train), default=None))
                fold["fields"][key] = entry
                if any(sample[k] < floor for k, floor in MIN_TRAIN.items()):
                    continue
                if not test[key]:
                    entry["status"] = "no_test"
                    continue
                theta = fit(key, np.array([r.xs for r in train], dtype=float),
                            np.array([r.y for r in train], dtype=float))
                if theta is None:
                    entry["status"] = "fit_unavailable"
                    continue
                entry.update(status="evaluated", parameters=theta)
                scores[key].append((fold["cut"], fold["closed"], test[key], theta))
            folds.append(fold)
    fields = {}
    for key in FIELDS:
        total = Counter()
        fitted = Counter()
        for fold in folds:
            item = fold["fields"][key]
            total.update(item["test"])
            if item["status"] == "evaluated":
                fitted.update(item["test"])
        fields[key] = dict(inventory=total, fitted=fitted, **summarize(key, scores[key], total))
    return dict(folds=folds, fields=fields)


def markdown(report):
    lines = ["# EMOS de superfície", "", f"Corte exclusivo em {report['as_of']}.",
             "Ensaio exploratório nacional com previsões abertas e INMET. Sem alteração nos aplicativos.",
             "A cada dia, o ajuste usa somente dados anteriores às 09h UTC. As janelas recentes ainda recebem medições.",
             "", "## Previsão típica", "",
             "O erro médio absoluto (MAE) mede o desvio do valor central. O CRPS mede a distribuição "
             "inteira. Nos dois casos, menor é melhor. Cada linha compara os mesmos pares.",
             "", "| Variável | Pares / oportunidades com ajuste | Pares / todas as oportunidades | MAE best_match / mediana / EMOS | "
             "CRPS bruto / normal sem ajuste / EMOS | Cobertura / largura EMOS | Amostra |",
             "|---|---:|---:|---:|---:|---:|---|"]
    for key, m in report["fields"].items():
        label = FIELDS[key][0]
        all_cases = m["inventory"].get("opportunities", 0)
        if not m["n"]:
            lines.append(f"| {label} | 0 / 0 | 0 / {all_cases} | — | — | — | insuficiente |")
            continue
        central, curves = m["typical"], m["distribution"]
        mae = " / ".join(f"{central[k]['mae']:.3f}" for k in ("best_match", "median", "emos"))
        crps = " / ".join(f"{curves[k]['crps']:.3f}" for k in ("raw", "normal_unfit", "emos"))
        cal = curves["emos"]
        status = "limitada" if m["limitations"] else "mínimos atingidos"
        lines.append(f"| {label} | {m['n']} / {m['fitted']['opportunities']} | {m['n']} / {all_cases} | " + (f"{mae} | {crps} | "
                     f"{cal['coverage']:.1%} / {cal['width']:.2f} | {status} |").replace(".", ","))
    lines.extend(["", "A cobertura almejada é 80%. A faixa bruta dos quatro membros coincide com "
                  "o mínimo e o máximo. Essa faixa discreta tem resolução limitada. A umidade prevista usa Magnus. O vento de grade é comparado "
                  "à média observada de dez minutos, com diferença de suporte temporal.",
                  "", "## Extremos", "", "Acertos / falsos avisos / perdas em simulação. A regra "
                  "probabilística sinaliza a partir de 30%. Os controles pontuais usam o limiar físico. "
                  "O envelope usa o mínimo para baixa umidade e o máximo para os demais eventos.",
                  "", "| Variável | Evento | best_match | Mediana | Envelope | EMOS | Amostra |",
                  "|---|---:|---:|---:|---:|---:|---|"])
    for key, m in report["fields"].items():
        for cut, alarm in m.get("extremes", {}).items():
            row = []
            for name in ("best_match", "median", "envelope", "emos"):
                values = alarm["controls"][name]
                row.append(f"{values['hits']} / {values['false_alarms']} / {values['misses']}")
            status = "limitada" if alarm["limitations"] else "mínimos atingidos"
            label = "Umidade (%)" if key == "relative_humidity_pct" else FIELDS[key][0]
            lines.append(f"| {label} | {cut} | " + " | ".join(row) + f" | {status} |")
    lines.extend(["", "## Avaliações independentes por antecedência", "",
                  "Cada faixa seleciona a última decisão disponível dentro dela e treina um ajuste próprio. "
                  "As faixas podem repetir a mesma hora e não são somadas ao placar acima. "
                  "A suficiência usa todas as oportunidades, inclusive o período inicial sem treino.", "",
                  "| Faixa | Variável | Pares / oportunidades com ajuste | Pares / todas | CRPS bruto / EMOS |",
                  "|---|---|---:|---:|---:|"])
    for horizon, panel in report["horizons"].items():
        for key, row in panel["fields"].items():
            curves = row.get("distribution")
            crps = (" / ".join(f"{curves[k]['crps']:.3f}" for k in ("raw", "emos")).replace(".", ",")
                    if curves else "—")
            n = row["n"]
            lines.append(f"| {horizon} | {FIELDS[key][0]} | {n} / {row['fitted'].get('opportunities', 0)} | "
                         f"{n} / {row['inventory'].get('opportunities', 0)} | {crps} |")
    pending = report["first_pending_24h_valid_at"]
    if pending:
        lines.extend(["", f"Próxima validade registrada com pelo menos 24h de antecedência em {pending}."])
    lines.extend(["", "Os alertas reais do aparelho dependem de outras regras. Consulte "
                  "[o JSON](surface-emos.json) para denominadores, lacunas, controles e regiões. "
                  "Nenhum resultado autoriza promoção automática.", ""])
    return "\n".join(lines)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--data", type=Path, default=Path("lab/data"))
    cli.add_argument("--output", type=Path, default=Path("lab/reports"))
    cli.add_argument("--as-of", type=utc, help="instante ISO 8601 exclusivo")
    args = cli.parse_args()
    report = evaluate(args.data, args.as_of or sources.now())
    atomic(args.output/"surface-emos.json", json.dumps(report, ensure_ascii=False,
                                                      allow_nan=False, indent=2).encode())
    atomic(args.output/"surface-emos.md", markdown(report).encode())
    print("EMOS de superfície", {k: r["n"] for k, r in report["fields"].items()})


if __name__ == "__main__":
    main()
