"""Captura prospectiva e importação de observações locais. Python 3.10+."""
from __future__ import annotations

import argparse
import gzip
import json
import os
import time
from collections import Counter
from datetime import timedelta
from pathlib import Path
from tempfile import NamedTemporaryFile
from urllib.error import HTTPError, URLError

from . import sources as s

# Unidades conservadoras estimadas por lote de dez pontos, por produto.
COST = {"forecast": 45, "ensemble": 122, "history": 10, "awc": 0}
BUDGET = 3000
PRODUCTS = {"forecasts": ("forecast", "ensemble"),
            "observations": ("awc",), "hindcasts": ("history",)}
LICENSE = {
    "forecasts": "Open-Meteo / ECMWF, NOAA, DWD, Met Office. CC BY 4.0. Séries normalizadas.",
    "observations": "NOAA Aviation Weather Center. Dados de aeródromos normalizados, sem endosso oficial.",
    "hindcasts": "Google DeepMind WeatherNext 3 via Open-Meteo, somente passado ≥1 h. CC BY 4.0.",
    "ghcnh": "NOAA NCEI GHCNh via AWS. CC0 1.0. Chuva horária em mm, sem endosso oficial.",
    "inmet": "INMET. Uso local conforme autorização do arquivo de origem.",
}


def encode(value):
    return (json.dumps(value, sort_keys=True, ensure_ascii=False, allow_nan=False, separators=(",", ":")) + "\n").encode()


def atomic(path, payload):
    path.parent.mkdir(exist_ok=True, parents=True)
    with NamedTemporaryFile(dir=path.parent, prefix=".stage-", delete=False) as tmp:
        tmp.write(payload)
        tmp.flush()
        os.fsync(tmp.fileno())
    os.replace(tmp.name, path)


def read(path):
    with gzip.open(path, "rt", encoding="utf8") as f:
        yield from map(json.loads, f)


def verify(path):
    manifest = json.loads(path.read_bytes())
    data = path.with_suffix(".jsonl.gz")
    if s.digest(data.read_bytes()) != manifest["sha256"]:
        raise ValueError(f"arquivo corrompido: {data}")
    if sum(1 for _ in read(data)) != manifest["records"]:
        raise ValueError(f"contagem divergente: {data}")
    return manifest


def save(path, name, rows, requests, errors, decision):
    if path.exists():
        return verify(path)
    for row in rows:
        if row["retrieved_at"] > s.iso(decision):
            raise ValueError("decisão anterior à coleta")
        row["decision_at"] = s.iso(decision)
    payload = gzip.compress(b"".join(encode(row) for row in rows), compresslevel=5, mtime=0)
    data = path.with_suffix(".jsonl.gz")
    atomic(data, payload)
    if sum(1 for _ in read(data)) != len(rows):
        raise ValueError("contagem divergente ao gravar")
    manifest = {"schema": 1, "data_type": name, "license": LICENSE[name],
                "panel_sha256": s.digest(s.POINTS.read_bytes()), "decision_at": s.iso(decision),
                "code_sha256": s.digest(Path(__file__).read_bytes() + Path(s.__file__).read_bytes() +
                                        Path(__file__).with_name("ghcnh.py").read_bytes()),
                "records": len(rows), "quality": Counter(r["quality"] for r in rows),
                "points": len({r["point_id"] for r in rows}), "models": Counter(r["model"] for r in rows),
                "sha256": s.digest(payload), "requests": requests, "errors": errors}
    atomic(path, encode(manifest))
    return verify(path)


def quota(directory, cost, now, pause=time.sleep):
    if not cost:
        return
    path = directory / "quota.json"
    ledger = json.loads(path.read_bytes()) if path.exists() else []
    if sum(a["cost"] for a in ledger) + cost > BUDGET:
        raise RuntimeError("cota diária do laboratório atingida")
    fresh = [a for a in ledger if now.timestamp() - a["time"] < 60]
    if sum(a["cost"] for a in fresh) + cost > 500:
        pause(max(0, 61 - (now.timestamp() - fresh[-1]["time"])))
    ledger.append({"time": int(s.now().timestamp()), "cost": cost})
    atomic(path, encode(ledger))


def collect(root, name, hours, fetch=s.get, clock=s.now, compact=False):
    """Uma fotografia por produto e hora UTC. Não substituir a primeira observação."""
    started = clock()
    directory = root / started.strftime("%Y/%m/%d")
    path = directory / f"{name}-{started.hour:02d}.json"
    if path.exists():
        return verify(path)
    pts = s.points()
    rows, requests, errors = [], [], []
    throttled = False
    for product in PRODUCTS[name]:
        batches = [pts] if product == "awc" else [pts[i:i + 10] for i in range(0, len(pts), 10)]
        for batch in batches:
            if throttled:
                break
            url = s.url_for(product, batch, hours)
            quota(directory, COST[product], clock())
            try:
                result, sha, received = fetch(url)
                if product == "awc":
                    part = list(s.awc_records(batch, result, received))
                    if compact:
                        for r in part:
                            r.pop("original", None)
                            r.pop("wx_codes", None)
                else:
                    part = list(s.om_records(product, batch, result, received))
                if not part:
                    raise ValueError("sem registros")
                requests.append({"url": url, "sha256": sha, "retrieved_at": s.iso(received), "records": len(part)})
                rows.extend(part)
            except (HTTPError, URLError, OSError, KeyError, TypeError, IndexError, ValueError) as exc:
                status = getattr(exc, "code", None)
                errors.append({"product": product, "points": [p["point_id"] for p in batch],
                               "reason": f"HTTP {status}" if status else type(exc).__name__})
                throttled = status in (401, 403, 429)
    decision = clock()
    if name == "forecasts":
        # Um lote pode cruzar a hora cheia. Não incluir previsões já vencidas.
        rows = [row for row in rows if row["valid_at"] > s.iso(decision)]
    return save(path, name, rows, requests, errors, decision)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("task", choices=["pilot", "ghcnh", "observations", "forecasts", "hindcasts", "verify", "inmet"])
    cli.add_argument("--data", type=Path, default=Path("lab/data"))
    cli.add_argument("--compact", action="store_true", help="omitir texto e campos originais do METAR")
    cli.add_argument("--hours", type=int, choices=range(1, 169), metavar="1..168", default=72)
    cli.add_argument("--file", type=Path, help="CSV anual oficial de uma estação automática INMET")
    args = cli.parse_args()
    if args.task == "verify":
        paths = list(args.data.glob("*/*/*/*-*.json"))
        if not paths:
            cli.error("nenhum manifesto encontrado")
        for path in paths:
            verify(path)
        print(f"{len(paths)} manifestos validados")
        return
    if args.task == "inmet":
        from .inmet import ingest
        if args.file is None:
            cli.error("informe --file")
        print(ingest(args.file, args.data))
        return
    failed = False
    for name in (["observations", "ghcnh", "forecasts", "hindcasts"] if args.task == "pilot" else [args.task]):
        hours = {"observations": 8, "hindcasts": 6}.get(name, args.hours)
        if name == "ghcnh":
            from .ghcnh import capture
            m = capture(args.data)
        else:
            m = collect(args.data, name, hours, compact=args.compact)
        print(name, m["records"], "registros", m["points"], "locais", dict(m["quality"]), m["errors"], flush=True)
        failed |= bool(m["errors"]) or m["records"] == 0
        if name == "forecasts" and any(error["reason"] in ("HTTP 401", "HTTP 403", "HTTP 429")
                                       for error in m["errors"]):
            print("Consultas Open-Meteo suspensas até a próxima execução.", flush=True)
            break
    if failed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
