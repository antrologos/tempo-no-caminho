"""Complementa o painel de estações com precipitação horária observada pelo NOAA GHCNh.

Executar depois do WIS2 com python3 -m lab.ghcnh_fill --data lab/data.
Requer duckdb==1.4.4. A consulta ao S3 é anônima, sem extensão HTTP do DuckDB.
"""
from __future__ import annotations

import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
import csv
from datetime import timedelta
import io
import math
from pathlib import Path
import re
from tempfile import TemporaryDirectory
from urllib.error import HTTPError

from . import ghcnh
from . import sources as s
from .collect import read, save, verify

HOUR = timedelta(hours=1)
WORKERS = 4
FILENAME = "ghcnh-gauges-00.json"
COLUMNS = ("STATION", "DATE", "LATITUDE", "LONGITUDE", "ELEVATION", "precipitation",
           "precipitation_Measurement_Code", "precipitation_Quality_Code", "precipitation_Report_Type",
           "precipitation_Source_Code", "precipitation_Source_Station_ID")


def _stations(pts):
    selected = {}
    for point in pts:
        code = point.get("archive_id")
        if not code:
            continue
        if (not re.fullmatch(r"BRM000[0-9]{5}", code) or code[-5:] != str(point["wmo_id"])
                or code in selected or not point["point_id"]
                or (point.get("station_id") and point["station_id"] != code)):
            raise ValueError("arquivo GHCNh sem correspondência WMO única")
        if not (-90 <= point["latitude"] <= 90 and -180 <= point["longitude"] <= 180
                and -500 <= point["altitude_m"] <= 9000):
            raise ValueError("posição ou cota inválida no painel")
        selected[code] = point
    if not selected or len({p["point_id"] for p in selected.values()}) != len(selected):
        raise ValueError("painel sem arquivos GHCNh ou com locais duplicados")
    return selected


def _window(root, now):
    """Escolher os arquivos anuais a baixar, inclusive o anterior na virada do ano."""
    end = now.replace(minute=0, second=0, microsecond=0)
    # Após a primeira semana de janeiro, buscar o ano anterior só na revisão
    # semanal ou na recuperação de falhas, preservando o limite de downloads.
    monday = end.replace(hour=0) - timedelta(days=end.weekday())
    previous = max(root.glob(f"*/*/*/{FILENAME}"), default=None)
    if previous is not None:
        info = verify(previous)
        if (info["data_type"] == "ghcnh" and not info["errors"]
                and info["panel_sha256"] == s.digest(s.STATIONS.read_bytes())
                and previous >= root / monday.strftime("%Y/%m/%d") / FILENAME
                and s.iso(monday) <= info["decision_at"] <= s.iso(now)):
            return end - 167 * HOUR, end
    return end - 719 * HOUR, end


def _wis2(root, start, now):
    """Evitar duplicata e não contornar falha de qualidade do instrumento original."""
    panel = s.digest(s.STATIONS.read_bytes())
    blocked, latest = {}, {}
    for path in sorted(root.glob("*/*/*/inmet-wis2-*.json")):
        if "/".join(path.parts[-4:-1]) < start.strftime("%Y/%m/%d"):
            continue
        info = verify(path)
        if info["panel_sha256"] != panel or info["decision_at"] > s.iso(now):
            continue
        if info["data_type"] != "inmet":
            raise ValueError("manifesto incompatível com WIS2")
        for row in read(path.with_suffix(".jsonl.gz")):
            if (row["source"] != "INMET" or row["model"] != "automatic"
                    or row["duration_minutes"] != 60 or row["decision_at"] != info["decision_at"]
                    or row["retrieved_at"] > info["decision_at"]):
                raise ValueError("proveniência WIS2 inconsistente")
            key = (str(row["wmo_id"]), row["valid_at"])
            # Mesmo corte de revisão usado na avaliação. Um lote posterior
            # pode corrigir o veto ou retirar um valor que existia no primeiro.
            if info["decision_at"] < latest.get(key, ""):
                continue
            latest[key] = info["decision_at"]
            amount = row["values"].get("precipitation_mm")
            if (any(row.get("quality_flags", {}).values())
                    or row["quality"] not in {"ok", "partial", "missing"}):
                blocked[key] = "wis2_quality_rejected"
            elif (row["quality"] != "missing" and isinstance(amount, (float, int))
                  and not isinstance(amount, bool) and math.isfinite(amount) and 0 <= amount <= 500):
                blocked[key] = "already_in_wis2"
            else:
                blocked.pop(key, None)
    return blocked


def _reading(row):
    return (row["values"]["precipitation_mm"], row["station_lat"], row["station_lon"],
            row["station_altitude_m"])


def _previous(root, start, now):
    """Última leitura arquivada por instrumento e hora. Manter as revisões reais."""
    panel = s.digest(s.STATIONS.read_bytes())
    previous = {}
    first = s.iso(start)
    for path in sorted(root.glob(f"*/*/*/{FILENAME}")):
        if "/".join(path.parts[-4:-1]) < start.strftime("%Y/%m/%d"):
            continue
        info = verify(path)
        if info["panel_sha256"] != panel or info["decision_at"] > s.iso(now):
            continue
        if info["data_type"] != "ghcnh":
            raise ValueError("manifesto incompatível com GHCNh")
        for row in read(path.with_suffix(".jsonl.gz")):
            if (row["source"] != "NOAA-GHCNh" or row["model"] != "GHCNh"
                    or row["duration_minutes"] != 60 or row["decision_at"] != info["decision_at"]
                    or row["retrieved_at"] > info["decision_at"]):
                raise ValueError("proveniência GHCNh inconsistente")
            if row["valid_at"] >= first and row["quality"] == "ok":
                previous[row["station_id"], row["point_id"], row["valid_at"]] = _reading(row)
    return previous


@contextmanager
def _reader():
    import duckdb

    config = {"threads": 1, "memory_limit": "96MB", "max_temp_directory_size": "0B",
              "autoinstall_known_extensions": "false", "autoload_known_extensions": "false"}
    with TemporaryDirectory() as tmp, duckdb.connect(config=config) as db:
        path = Path(tmp) / "station.parquet"
        db.execute("SET allowed_paths = ?", [[str(path)]])
        db.execute("SET enable_external_access = false")
        db.execute("SET lock_configuration = true")
        yield db, path


def _psv(reader, payload, start, end):
    """Projetar só os onze campos do parser GHCNh sem consultar um caminho remoto."""
    db, path = reader
    if len(payload) > 12_000_000 or not payload.startswith(b"PAR1") or not payload.endswith(b"PAR1"):
        raise ValueError("Parquet inválido ou grande demais")
    path.write_bytes(payload)
    projection = ", ".join(COLUMNS)
    stream = db.execute(
        f"SELECT {projection} FROM read_parquet(?) WHERE DATE BETWEEN ? AND ? ORDER BY DATE",
        [str(path), s.iso(start)[:-1], s.iso(end)[:-1]])
    text = io.StringIO()
    writer = csv.writer(text, delimiter="|")
    writer.writerow(COLUMNS)
    while batch := stream.fetchmany(256):
        writer.writerows(batch)
        if text.tell() > 8_000_000:
            raise ValueError("projeção GHCNh grande demais")
    return text.getvalue().encode()


def _fill(reader, payload, point, start, end, received, blocked):
    stats = Counter()
    rows = []
    station = point["archive_id"]
    code = str(point["wmo_id"])
    data = _psv(reader, payload, start, end)
    for row in ghcnh.parse(data, point, station, start, received, end=end, stats=stats):
        reason = blocked.get((code, row["valid_at"]))
        if reason:
            stats[reason] += 1
        elif row["quality"] != "ok":
            stats["diagnostic_only"] += 1
        else:
            rows.append({**row, "wmo_id": code, "inmet_id": point.get("inmet_id", "")})
    return rows, stats


def capture(root, pts, *, fetch=s.download, clock=s.now):
    """Um manifesto diário separado do painel de corredores, inclusive se não houver lacunas."""
    import duckdb

    now = clock()
    path = root / now.strftime("%Y/%m/%d") / FILENAME
    if path.exists():
        return verify(path)
    stations = _stations(pts)
    window, end = _window(root, now)
    # O arquivo já vem inteiro. Projetar até 30 dias em cada leitura diária
    # recupera publicações tardias sem pedir outro Parquet nem repetir medições.
    start = max(end - (ghcnh.HOURS - 1) * HOUR, window.replace(month=1, day=1, hour=0))
    blocked = _wis2(root, start, now)
    previous = _previous(root, start, now)
    jobs = []
    for code, point in stations.items():
        for year in range(start.year, end.year + 1):
            url = f"{ghcnh.BASE}/{year}/parquet/GHCNh_{code}_{year}.parquet"
            jobs.append((point, {"station_id": code, "wmo_id": code[-5:], "year": year, "url": url,
                                 "window_first_end": s.iso(start), "window_last_end": s.iso(end)}))
    rows, requests, errors = [], [], []
    stop = False
    with _reader() as reader, ThreadPoolExecutor(max_workers=WORKERS) as workers:
        for i in range(0, len(jobs), WORKERS):
            group = [(p, req, workers.submit(fetch, req["url"])) for p, req in jobs[i:i+WORKERS]]
            transient = 0
            for point, request, task in group:
                try:
                    payload, sha, received = task.result()
                    jan1 = end.replace(year=request["year"], month=1, day=1, hour=0)
                    dec31 = jan1.replace(month=12, day=31, hour=23)
                    part, stats = _fill(reader, payload, point, max(start, jan1), min(end, dec31),
                                        received, blocked)
                    additions = [r for r in part if previous.get(
                        (r["station_id"], r["point_id"], r["valid_at"])) != _reading(r)]
                    if len(additions) != len(part):
                        stats["unchanged_archive"] += len(part) - len(additions)
                    rows.extend(additions)
                    requests.append({**request, "sha256": sha, "retrieved_at": s.iso(received),
                                     "records": len(additions), "availability": stats})
                except HTTPError as exc:
                    exc.close()
                    transient += exc.code in (500, 502, 503, 504)
                    if exc.code == 404 and request["year"] == now.year and now.month == 1:
                        requests.append({**request, "status": 404, "records": 0})
                    else:
                        errors.append({**request, "reason": f"HTTP {exc.code}"})
                        stop |= exc.code in (401, 403, 429)
                except (OSError, ValueError, TypeError, KeyError, csv.Error, duckdb.Error) as exc:
                    transient += isinstance(exc, OSError)
                    errors.append({**request, "reason": type(exc).__name__})
            if stop or transient == len(group):
                break
    return save(path, "ghcnh", rows, requests, errors, clock(), panel=s.STATIONS)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--data", type=Path, default=Path("lab/data"))
    args = cli.parse_args()
    info = capture(args.data, s.stations())
    counts = Counter()
    for request in info["requests"]:
        counts.update(request.get("availability", {}))
    print("GHCNh", info["records"], "horas complementares em", info["points"], "estações", dict(counts))
    if info["errors"]:
        print(info["errors"])
        raise SystemExit(1)


if __name__ == "__main__":
    main()
