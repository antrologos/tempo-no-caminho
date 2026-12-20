"""Reavaliar o acervo privado. Sem rede ou gravação por padrão, nunca consulta a Weather API."""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from datetime import timedelta
import json
from pathlib import Path
from random import Random

from . import comparison, coverage, prospective as pilot, sources
from .collect import HOUR, atomic, encode
from .science.archive import utc
from .science.metrics import pinball

MIN_WEEKS = 12
DRAWS = 2000
MARGIN = timedelta(minutes=2)


def attempts(root, now):
    """Uma reserva sem selo representa a tentativa, nunca uma previsão válida."""
    if not pilot.PRIVATE.exists() and not pilot.PRIVATE.is_symlink():
        return []
    base = pilot.directory(root)
    records = []
    for folder in (base, *sorted(base.glob("????-??-??"))):
        day = None if folder == base else folder.name
        path = pilot.directory(root, day)
        reservation = path/"reservation.json"
        if not reservation.exists():
            if (path/"seal.json").exists() or (path/"forecast.json").exists():
                raise ValueError("captura sem reserva")
            continue
        start = utc(pilot.load(reservation)["reserved_at"])
        if start > now or (day and start.date().isoformat() != day):
            raise ValueError("instante de reserva inválido")
        records.append((start, day, (path/"seal.json").exists()))
    return sorted(records, key=lambda r: r[0])


def capture(root):
    """Opcional. Só tentar com orçamento e previsão operacional já disponível."""
    now = sources.now()
    day = now.date().isoformat()
    records = attempts(root, now)
    if any(tag == day or now-start <= 24*HOUR for start, tag, _ in records):
        return "already_reserved"
    for _, tag, sealed in records:
        if sealed:
            pilot.sealed_forecasts(root, now, tag)
    try:
        pilot.check_budget(root, now)
    except (OSError, ValueError, RuntimeError):
        return "quota_unavailable"
    app, meta = comparison.operational(root, now, now, now)
    if not meta or now-utc(meta["decision_at"]) > comparison.SKEW-MARGIN:
        return "no_recent_app"
    try:
        sites = pilot.select(root, now)
    except ValueError as error:
        if str(error).startswith("sem chuva horária válida"):
            return "no_valid_inmet"
        raise
    expected = {s["point_id"] for s in sites}
    target = now.replace(minute=0, second=0, microsecond=0)
    if len({pid for pid, end in app if pid in expected and target+2*HOUR <= end <= target+25*HOUR}) < 2:
        return "insufficient_overlap"
    if sources.now()-utc(meta["decision_at"]) > comparison.SKEW-MARGIN:
        return "no_recent_app"
    try:
        # freeze confere de novo o orçamento e serializa a reserva de 24 h.
        pilot.freeze(root, day)
    except (FileExistsError, RuntimeError):
        if any(tag == day for _, tag, _ in attempts(root, sources.now())):
            return "already_reserved"
        raise
    return "captured"


def paired_uncertainty(sample):
    """Diferenças pareadas, reamostragem conjunta de semanas inteiras das rodadas."""
    sums = defaultdict(Counter)
    for week, _, values, y, _ in sample:
        block = sums[week]
        block["n"] += 1
        ref = abs(values["app_median"] - y)
        for key, x in values.items():
            if key != "app_median":
                block[key] += abs(x-y) - ref
    result = dict(weeks=len(sums), minimum_weeks=MIN_WEEKS, reference="app_median",
                  delta_mae_mm={}, paired_week_bootstrap_95_mm=None)
    if len(sample) < 2:
        return result
    blocks = [sums[k] for k in sorted(sums)]
    models = sorted(set(blocks[0])-{"n"})
    result["delta_mae_mm"] = {k: round(sum(b[k] for b in blocks)/len(sample), 6) for k in models}
    if len(blocks) < MIN_WEEKS:
        return result
    rng = Random(20261220)
    draws = defaultdict(list)
    for _ in range(DRAWS):
        subset = rng.choices(blocks, k=len(blocks))
        n = sum(b["n"] for b in subset)
        for key in models:
            draws[key].append(sum(b[key] for b in subset)/n)
    result["paired_week_bootstrap_95_mm"] = {}
    for key, series in draws.items():
        series.sort()
        result["paired_week_bootstrap_95_mm"][key] = [
            round(series[DRAWS//40-1], 6), round(series[-DRAWS//40-1], 6)]
    return result


def summary(sample):
    n = len(sample)
    band = {}
    if n >= 2:
        band = dict(coverage=round(sum(q[0] <= y <= q[-1] for _, _, _, y, q in sample)/n, 6),
                    mean_width_mm=round(sum(q[-1]-q[0] for _, _, _, _, q in sample)/n, 6),
                    pinball_mm={str(p): round(sum(pinball(p/100, q[i], y)
                        for _, _, _, y, q in sample)/n, 6) for i, p in enumerate(pilot.LEVELS)})
    return dict(n=n, unique_hours=len({end for _, end, *_ in sample}),
                volumes=comparison.errors([(v, y) for _, _, v, y, _ in sample], True),
                wn3_p10_p90=band, uncertainty=paired_uncertainty(sample))


def observations(root, now, keys):
    """coverage.readings tem uma janela de 720 h. Percorrer inclusive rodadas antigas."""
    sites = coverage.panel()
    remaining = set(keys)
    result = {}
    while remaining:
        end = max(t for _, t in remaining)
        data = coverage.readings(root, sites, end, now, Counter())
        chunk = {(pid, t) for pid, t in remaining if t > end - 720*HOUR}
        for pid, t in chunk:
            result[pid, t] = pilot.rain(data.get(pid, {}).get(t, {}))
        remaining -= chunk
    return result


def report(root):
    now = sources.now()
    records = attempts(root, now)
    rounds = Counter(attempts=len(records), unsealed=0, mature=0, in_progress=0)
    points = Counter(pilot=0, no_matching_app=0, duplicates=0, pending=0, missing_inmet=0, verified=0)
    eligible, seen = {}, set()
    for start, day, sealed in records:
        if not sealed:
            rounds["unsealed"] += 1
            continue
        # Só incluir a rodada no placar principal depois da última hora planejada + 1 h.
        phase = ("mature" if start.replace(minute=0, second=0, microsecond=0)+26*HOUR <= now
                 else "in_progress")
        rounds[phase] += 1
        rows, first, _ = pilot.sealed_forecasts(root, now, day)
        if first < start:
            raise ValueError("previsão anterior à reserva")
        quantiles = {(r["id"], utc(r["end"])): tuple(r["wn"][1:]) for r in rows}
        pairs, _, info = comparison.matched(root, now, day)
        points["pilot"] += len(rows)
        points["no_matching_app"] += len(rows)-len(pairs)
        week = start.date()-timedelta(days=start.weekday())
        for key, values in pairs.items():
            if key in seen:
                points["duplicates"] += 1
                continue
            seen.add(key)
            if key[1] > now-HOUR:
                points["pending"] += 1
                continue
            version = info["app_release"], info["app_engine"]
            eligible[key] = phase, version, week, values, quantiles[key]

    actual = observations(root, now, eligible)
    samples, versions = defaultdict(list), defaultdict(list)
    for key, (phase, version, week, values, qs) in eligible.items():
        y = actual[key]
        if y is None:
            points["missing_inmet"] += 1
            continue
        record = (week, key[1], values, y, qs)
        points["verified"] += 1
        samples[phase].append(record)
        if phase == "mature":
            versions[version].append(record)
    return dict(schema=1, status="descriptive_only", publish_allowed=False,
                notice=pilot.NOTICE, google_weather="separate_manual_only", rounds=rounds,
                point_hours=points, mature=summary(samples["mature"]),
                in_progress=summary(samples["in_progress"]),
                by_version=[dict(release=v, engine=h, **summary(rows))
                            for (v, h), rows in sorted(versions.items())])


def run(root, *, allow_capture=False, save=False):
    if not root.is_dir():
        raise ValueError("acervo local ausente")
    state = capture(root) if allow_capture else "disabled"
    result = report(root)
    if save:
        path = pilot.directory(root)/"summary.json"
        if path.is_symlink():
            raise PermissionError("destino de resumo inválido")
        if not path.exists() or pilot.load(path) != result:
            atomic(path, encode(result))
    return dict(result, capture=state)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--data", type=Path, required=True)
    cli.add_argument("--capture", action="store_true", help="Autorizar uma tentativa de captura privada Open-Meteo")
    cli.add_argument("--save-summary", action="store_true", help="Gravar somente o agregado em pasta privada")
    args = cli.parse_args()
    try:
        print(json.dumps(run(args.data, allow_capture=args.capture, save=args.save_summary),
                         ensure_ascii=False, indent=2))
    except (OSError, RuntimeError, ValueError, KeyError, TypeError, IndexError) as error:
        cli.exit(1, f"Ciclo privado interrompido ({type(error).__name__}). Verifique os registros locais.\n")


if __name__ == "__main__":
    main()
