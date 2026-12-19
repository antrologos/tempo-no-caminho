"""Completa APENAS lacunas retrospectivas de transporte do WeatherNext 3."""
from collections import defaultdict
from datetime import timedelta
import argparse
import json
from pathlib import Path
from urllib.error import HTTPError

from . import sources as s
from .collect import COST, HOUR, encode, quota, read, save, verify
from .science.archive import utc

RETRY = {"URLError", "ConnectionError", "TimeoutError", "IncompleteRead", "OSError",
         "ConnectionResetError", "HTTP 500", "HTTP 502", "HTTP 503", "HTTP 504"}


def retriable(manifest):
    errors = manifest.get("errors")
    return manifest.get("data_type") == "hindcasts" and bool(errors) and all(
        e.get("product") == "history" and e.get("reason") in RETRY and e.get("points")
        for e in errors)


def target_hours(manifest, error):
    # Uma consulta pode terminar na hora seguinte. Os arquivos anteriores
    # à gravação de requested_at usavam a hora de fechamento do manifesto.
    started = utc(error.get("requested_at", manifest["decision_at"]))
    origin = started.replace(minute=0, second=0, microsecond=0)
    hours = error.get("hours", 6)
    if not isinstance(hours, int) or not 1 <= hours <= 24:
        raise ValueError("janela histórica inválida")
    return {s.iso(origin-i*HOUR) for i in range(1, hours+1)}


def recent_paths(root, now):
    return [p for day in (now-24*HOUR, now) for p in
            sorted((root/day.strftime("%Y/%m/%d")).glob("hindcasts-*.json"))]


def verified_recovery(root, sources, now):
    """Exigir exatamente os pares da falha atual, com vínculo ao arquivo original."""
    paths = recent_paths(root, now)
    originals = {s.digest(p.read_bytes()): p for p in paths if not p.name.startswith("hindcasts-recovered-")}
    total = 0
    for source in sources:
        digest = s.digest(encode(source))
        origin = originals.get(digest)
        if not retriable(source) or origin is None or verify(origin) != source:
            raise ValueError("manifesto de recuperação inválido ou ausente")
        expected = {(point, hour) for e in source["errors"]
                    for hour in target_hours(source, e) for point in e["points"]}
        restored = set()
        for path in paths:
            if not path.name.startswith(f"hindcasts-recovered-{digest[:16]}-"):
                continue
            m = verify(path)
            if m["errors"] or m["data_type"] != "hindcasts" or m["panel_sha256"] != source["panel_sha256"]:
                continue
            if len(m["requests"]) != 1:
                continue
            request = m["requests"][0]
            if (request.get("original_manifest_sha256") != digest or
                    request.get("recovery_for") != str(origin.relative_to(root))):
                continue
            for row in read(path.with_suffix(".jsonl.gz")):
                pair = (row["point_id"], row["valid_at"])
                if (pair in restored or pair not in expected or row["model"] != s.WN3 or
                        row["kind"] != "hindcast" or row["quality"] != "ok" or
                        any(row["values"].get(field) is None for field, _ in s.SUMMARY.values()) or
                        utc(row["valid_at"]) + HOUR > utc(row["retrieved_at"])):
                    raise ValueError(f"suplemento histórico inconsistente em {path.name}")
                restored.add(pair)
        if restored != expected:
            raise ValueError(f"{origin.name}: faltam {len(expected-restored)} pares de ponto e hora")
        total += len(restored)
    return total


def recover(root, fetch=s.get, clock=s.now, *, required=()):
    # Não repetir 401/403/429 nem solicitar previsões futuras em substituição
    # às não coletadas. Cada suplemento registra o instante em que chegou.
    now = clock()
    paths = recent_paths(root, now)
    by_hash = {s.digest(panel.read_bytes()):panel for panel in (s.POINTS,s.STATIONS,s.CEMADEN,s.EXTRA)}
    seen, pending, saved = defaultdict(set), [], []
    # Na execução atual um horário sobreposto de uma rodada anterior não
    # substitui o suplemento vinculado à consulta que acaba de falhar.
    linked = {s.digest(encode(m)): defaultdict(set) for m in required}
    for path in paths:
        m = verify(path)
        if m["data_type"] != "hindcasts":
            raise ValueError("produto incorreto")
        if m["panel_sha256"] not in by_hash:
            continue
        panel = by_hash[m["panel_sha256"]]
        original = m["requests"][0].get("original_manifest_sha256") if len(m["requests"]) == 1 else None
        for row in read(path.with_suffix(".jsonl.gz")):
            if row["model"] != s.WN3 or row["kind"] != "hindcast":
                raise ValueError("série incompatível")
            if row["quality"] != "missing":
                seen[row["point_id"]].add(row["valid_at"])
                if original in linked:
                    linked[original][row["point_id"]].add(row["valid_at"])
        if path.name.startswith("hindcasts-recovered-") or not m["errors"]:
            continue
        stamp = utc(m["decision_at"])
        if not timedelta(0) <= now-stamp <= 24*HOUR:
            continue
        for i, error in enumerate(m["errors"]):
            if error.get("product") == "history" and error.get("reason") in RETRY:
                pending.append((s.digest(path.read_bytes()), path, panel, i, error["points"], target_hours(m, error)))
    pending.sort(key=lambda item: item[0] not in linked)
    for digest, path, panel, index, ids, targets in pending:
        if len(saved) >= 8:
            break
        covered = linked.get(digest, seen)
        points = [p for p in s.read_panel(panel) if p["point_id"] in ids and targets-covered[p["point_id"]]]
        if not points:
            continue
        started = clock()
        directory = root/started.strftime("%Y/%m/%d")
        label = digest[:16]
        dest = directory/f"hindcasts-recovered-{label}-{index}-{started:%H}.json"
        if dest.exists():
            continue
        lookback = int((started-utc(min(targets)))//HOUR) + 1
        url = s.url_for("history",points,max(32, lookback))
        quota(directory,COST["history"],started)
        requests, errors, rows = [], [], []
        try:
            result, response_sha, received = fetch(url)
            for row in s.om_records("history",points,result,received):
                point, end = row["point_id"], row["valid_at"]
                if end in targets and end not in covered[point] and row["quality"] != "missing":
                    rows.append(row)
                    covered[point].add(end)
                    seen[point].add(end)
            requests.append({"url":url,"sha256":response_sha,"retrieved_at":s.iso(received),
                             "records":len(rows),"recovery_for":str(path.relative_to(root)),
                             "original_manifest_sha256":digest})
            missing = sum(len(targets-covered[p["point_id"]]) for p in points)
            if missing:
                errors.append({"reason":"retorno incompleto","missing":missing})
        except (OSError,KeyError,ValueError,TypeError,IndexError) as e:
            status = e.code if isinstance(e, HTTPError) else None
            errors.append({"reason":f"HTTP {status}" if status else type(e).__name__})
        saved.append(save(dest,"hindcasts",rows,requests,errors,clock(),panel=panel))
        if errors:
            break
    return saved


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--data", type=Path,required=True)
    cli.add_argument("--output",type=Path,required=True)
    cli.add_argument("--pending-history", type=Path)
    args = cli.parse_args()
    sources = json.loads(args.pending_history.read_bytes()) if args.pending_history else []
    results = recover(args.data, required=sources)
    n = sum(m["records"] for m in results)
    print(f"{n} registros históricos recuperados em {len(results)} suplementos")
    with args.output.open("a") as out:
        print(f'changed={"true" if results else "false"}',file=out)
    if any(m["errors"] for m in results):
        raise SystemExit("Persistem lacunas no histórico do WeatherNext.")
    if sources:
        count = verified_recovery(args.data, sources, s.now())
        print(f"::notice::WeatherNext 3 recuperado. Conferidos {count} pares de ponto e hora da rodada.")


if __name__ == "__main__":
    main()
