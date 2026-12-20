"""Comparação prospectiva privada. O relatório padrão lê arquivos locais, sem rede."""
import argparse
from collections import Counter
from datetime import timedelta
import json
from pathlib import Path

from . import coverage, prospective, sources
from .collect import HOUR, read
from .science.archive import CORE, batches, numeric, utc

SKEW = timedelta(minutes=15)


def operational(root, first, sealed, now):
    """Escolher uma fotografia por proximidade temporal, antes de ver medições.

    Manter o acervo somente para leitura. Uma fotografia ausente nunca é
    reconstruída aqui, nem mesmo para substituir um lote de menor cobertura.
    """
    files, panels = batches(root, sealed-SKEW, min(now+timedelta(seconds=1), first+SKEW), Counter())
    choices = []
    for decision, raw, info in files["forecasts"]:
        if panels[info["panel_sha256"]] != sources.STATIONS.name:
            continue
        digest = sources.digest(raw.read_bytes())
        if digest != info["sha256"]:
            raise ValueError("lote alterado")
        path = root.parent / "benchmarks" / decision.strftime("%Y/%m/%d") / (digest + ".json")
        if not path.is_file():
            continue
        meta = json.loads(path.read_bytes())
        generated = utc(meta["generated_at"])
        if (meta["schema"] != 1 or meta["input"] != digest or meta["panel"] != sources.STATIONS.name
                or utc(meta["decision_at"]) != decision or generated < decision):
            raise ValueError("fotografia incompatível")
        if generated > now or max(generated, sealed)-min(first, decision) > SKEW:
            continue
        choices.append((abs(generated-sealed), generated, decision, path, meta))
    if not choices:
        return {}, None
    _, generated, decision, path, meta = min(choices, key=lambda x: x[:4])
    payload = path.with_suffix(".jsonl.gz")
    if sources.digest(payload.read_bytes()) != meta["sha256"]:
        raise ValueError("fotografia alterada")
    sites = {p["point_id"]: p for p in sources.stations()}
    seen, forecasts = set(), {}
    for row in read(payload):
        pid, end = row["point"], utc(row["end"])
        if (sites[pid]["region"] != row["region"] or (pid, end) in seen
                or end-HOUR < decision or end.minute or end.second or end.microsecond):
            raise ValueError("ponto ou hora incompatível")
        seen.add((pid, end))
        mm = numeric(row["app"].get("median"), 0)
        if mm is not None and row["app"].get("core") == len(CORE) and generated < end-HOUR:
            forecasts[pid, end] = mm
    if len(seen) != meta["records"]:
        raise ValueError("quantidade de registros inesperada")
    return forecasts, meta


def matched(root, now, day=None):
    rows, first, sealed = prospective.sealed_forecasts(root, now, day)
    app, meta = operational(root, first, sealed, now)
    pairs = {}
    for row in rows:
        key = row["id"], utc(row["end"])
        if key not in app:
            continue
        pairs[key] = dict(app_median=app[key], wn3_mean=row["wn"][0],
                          wn3_p50=row["wn"][3], best_match=row["best"])
    result = dict(status="descriptive_only", publish_allowed=False, notice=prospective.NOTICE,
                  max_skew_minutes=15, pilot_hours=len(rows), matched_forecasts=len(pairs),
                  no_matching_app=len(rows)-len(pairs))
    if meta:
        result.update(app_release=meta["release"], app_engine=meta["engine"],
                      skew_seconds=int((max(utc(meta["generated_at"]), sealed)
                                        - min(utc(meta["decision_at"]), first)).total_seconds()))
        first = min(utc(meta["decision_at"]), first)
    return pairs, first, result


def errors(sample, hourly):
    """Comparar volumes incondicionais. Nunca transformar quantis em probabilidades."""
    if len(sample) < 2:
        return {}
    result = {}
    for key in sample[0][0]:
        residuals = [values[key]-y for values, y in sample]
        result[key] = dict(mae_mm=round(sum(map(abs, residuals))/len(sample), 6),
                           bias_mm=round(sum(residuals)/len(sample), 6))
        if hourly:
            for amount, label in ((.2, "ge_0_2mm"), (6, "ge_6mm")):
                result[key][label] = dict(
                    measured=sum(y >= amount for _, y in sample),
                    below_when_wet=sum(vals[key] < amount <= y for vals, y in sample),
                    above_when_dry=sum(y < amount <= vals[key] for vals, y in sample))
    return result


def report(root, day=None):
    now = sources.now()
    pairs, _, summary = matched(root, now, day)
    eligible = {key: values for key, values in pairs.items() if key[1] <= now-HOUR}
    sites = coverage.panel()
    data = coverage.readings(root, sites, now-HOUR, now, Counter()) if eligible else {}
    sample, regions, hours = [], set(), set()
    for (pid, end), values in eligible.items():
        measured = prospective.rain(data.get(pid, {}).get(end, {}))
        if measured is not None:
            sample.append((values, measured))
            regions.add(sites[pid]["region"])
            hours.add(end)
    return dict(summary, interval_hours=1, pending=len(pairs)-len(eligible),
                missing_inmet=len(eligible)-len(sample), verified=len(sample),
                regions=len(regions), unique_hours=len(hours), volumes=errors(sample, True),
                google_weather="excluded_hourly_cache_1h")


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action", choices=("report", "plan", "daypart"))
    cli.add_argument("--data", required=True, type=Path)
    cli.add_argument("--allow-billable", action="store_true", help="Autorizar até cinco requisições ao Google")
    cli.add_argument("--round", help="Rodada privada AAAA-MM-DD, em UTC")
    args = cli.parse_args()
    try:
        if args.action == "report":
            out = report(args.data, args.round)
        else:
            from .comparison_daypart import evaluate
            if args.action == "daypart" and not args.allow_billable:
                cli.error("a comparação diária exige autorização de cobrança com --allow-billable")
            out = evaluate(args.data, day=args.round, live=args.action == "daypart")
        print(json.dumps(out, ensure_ascii=False, indent=2))
    except (ValueError, RuntimeError, OSError, KeyError, TypeError, IndexError, EOFError) as exc:
        cli.exit(1, f"Comparação privada interrompida ({type(exc).__name__}). Confira o acervo e os prazos.\n")


if __name__ == "__main__":
    main()
