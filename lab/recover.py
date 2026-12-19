"""Completa APENAS lacunas retrospectivas de transporte do WeatherNext 3."""
from collections import defaultdict
from datetime import timedelta
import argparse
from pathlib import Path
from urllib.error import HTTPError

from . import sources as s
from .collect import COST, HOUR, quota, read, save, verify
from .science.archive import utc

RETRY = {"URLError", "ConnectionError", "TimeoutError", "IncompleteRead", "OSError",
         "ConnectionResetError", "HTTP 500", "HTTP 502", "HTTP 503", "HTTP 504"}


def recover(root, fetch=s.get, clock=s.now):
    # Não repetir 401/403/429 nem solicitar previsões futuras em substituição
    # às não coletadas. Cada suplemento registra o instante em que chegou.
    now = clock()
    paths = [p for day in (now-24*HOUR, now) for p in
             sorted((root/day.strftime("%Y/%m/%d")).glob("hindcasts-*.json"))]
    by_hash = {s.digest(panel.read_bytes()):panel for panel in (s.POINTS,s.STATIONS,s.CEMADEN)}
    seen, pending, saved = defaultdict(set), [], []
    for path in paths:
        m = verify(path)
        if m["data_type"] != "hindcasts":
            raise ValueError("produto incorreto")
        if m["panel_sha256"] not in by_hash:
            continue
        panel = by_hash[m["panel_sha256"]]
        for row in read(path.with_suffix(".jsonl.gz")):
            if row["model"] != s.WN3 or row["kind"] != "hindcast":
                raise ValueError("série incompatível")
            if row["quality"] != "missing":
                seen[row["point_id"]].add(row["valid_at"])
        if path.name.startswith("hindcasts-recovered-") or not m["errors"]:
            continue
        stamp = utc(m["decision_at"])
        if not timedelta(0) <= now-stamp <= 24*HOUR:
            continue
        # A rodada regular pede as seis horas encerradas ao menos uma hora antes.
        origin = stamp.replace(minute=0,second=0,microsecond=0)
        targets = {s.iso(origin-i*HOUR) for i in range(1,7)}
        for i, error in enumerate(m["errors"]):
            if error.get("product") == "history" and error.get("reason") in RETRY:
                pending.append((path, panel, i, error["points"], targets))
    for path, panel, index, ids, targets in pending[:8]:
        points = [p for p in s.read_panel(panel) if p["point_id"] in ids and targets-seen[p["point_id"]]]
        if not points:
            continue
        started = clock()
        directory = root/started.strftime("%Y/%m/%d")
        label = s.digest(path.read_bytes())[:16]
        dest = directory/f"hindcasts-recovered-{label}-{index}-{started:%H}.json"
        if dest.exists():
            continue
        url = s.url_for("history",points,32)
        quota(directory,COST["history"],started)
        requests, errors, rows = [], [], []
        try:
            result, digest, received = fetch(url)
            for row in s.om_records("history",points,result,received):
                point, end = row["point_id"], row["valid_at"]
                if end in targets and end not in seen[point] and row["quality"] != "missing":
                    rows.append(row)
                    seen[point].add(end)
            requests.append({"url":url,"sha256":digest,"retrieved_at":s.iso(received),
                             "records":len(rows),"recovery_for":str(path.relative_to(root)),
                             "original_manifest_sha256":s.digest(path.read_bytes())})
            missing = sum(len(targets-seen[p["point_id"]]) for p in points)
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
    args = cli.parse_args()
    results = recover(args.data)
    n = sum(m["records"] for m in results)
    print(f"{n} registros históricos recuperados em {len(results)} suplementos")
    with args.output.open("a") as out:
        print(f'changed={"true" if results else "false"}',file=out)
    if any(m["errors"] for m in results):
        raise SystemExit("Persistem lacunas no histórico do WeatherNext.")


if __name__ == "__main__":
    main()
