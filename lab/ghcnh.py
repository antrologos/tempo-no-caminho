"""Chuva horária do NOAA NCEI. `python3 -m lab.ghcnh --data lab/data` diagnostica o último lote local."""
import argparse
import csv
import io
import json
import math
from collections import Counter
from datetime import datetime, timedelta
from pathlib import Path
from urllib.error import HTTPError

from . import sources as s
from .collect import read, save, verify

STATIONS = {"BRM00081682": "N2C", "BRM00086734": "CO1C", "BRM00086705": "CO2A"}
BASE = "https://noaa-ghcnh-pds.s3.amazonaws.com/hourly/access/by-year"
HOURS = 30 * 24

# OMM OSCAR/Surface, 2026-12-19. Os metadados GHCNh podem indicar localização antiga
# ou a cota do barômetro. Posição e cota do solo OSCAR coincidem com o cadastro BRN da
# NOAA. Tratar como instrumentos potencialmente compartilhados com INMET, nunca réplicas.
# https://oscar.wmo.int/surface/  (WIGOS 0-20000-0-XXXXX, últimos cinco dígitos)
# https://noaa-ghcnh-pds.s3.amazonaws.com/hourly/doc/ghcnh-station-list.csv
INMET_ALIAS = {"BRM00081682": "A202", "BRM00086734": "A002", "BRM00086705": "A901"}
OSCAR = {
    "BRM00081682": (-1.300833, -47.948056, 47.1, "operational", "operational"),
    "BRM00086734": (-16.642778, -49.220278, 727.3, "silent", "operational"),
    "BRM00086705": (-15.559295, -56.062951, 241.6, "operational", "partlyOperational"),
}
# Bloquear os mesmos pares ao reavaliar fotografias anteriores à revisão de metadados.
DIAGNOSTIC_ONLY = {
    ("BRM00086705", "CO2A"): "oscar_distance",
    ("BRM00086734", "CO1C"): "oscar_status_conflict",
}


def _window(instant):
    # Fins de hora no intervalo (H - 720 h, H], mesmo na mudança do ano.
    end = instant.replace(minute=0, second=0, microsecond=0)
    return end - timedelta(hours=HOURS - 1), end


def parse(payload, point, station, start, received, *, end=None, stats=None):
    """PSV GHCNh, data UTC e precipitação em mm. Contar cada exclusão uma única vez."""
    if stats is None:
        stats = Counter()
    seen = set()
    latest = min(end, received) if end is not None else received
    reason = DIAGNOSTIC_ONLY.get((station, point["point_id"]))
    for row in csv.DictReader(io.StringIO(payload.decode("utf-8-sig")), delimiter="|"):
        if row["STATION"] != station:
            raise ValueError("estação inesperada")
        dt = datetime.fromisoformat(row["DATE"])
        if dt.tzinfo is not None:
            raise ValueError("PSV GHCNh requer DATE em UTC sem sufixo")
        dt = dt.replace(tzinfo=s.UTC)
        if not start <= dt <= latest:
            continue
        if dt.minute or dt.second or dt.microsecond:
            stats["off_hour_rows"] += 1
            continue
        if dt in seen:
            raise ValueError("hora duplicada")
        seen.add(dt)
        stats["reported_hours"] += 1
        # GHCNh Documentation, seções IV, VI, VII e IX. O controle geral não cobre
        # chuva. Flags vazias significam falta de marcação, sem garantia do sensor.
        if row["precipitation_Measurement_Code"].strip() == "T":
            stats["trace"] += 1
            continue
        if row["precipitation_Measurement_Code"].strip():
            stats["measurement_flag"] += 1
            continue
        if row["precipitation_Quality_Code"].strip():
            stats["quality_flag"] += 1
            continue
        if not row["precipitation"].strip():
            stats["missing_precipitation"] += 1
            continue
        if (row["precipitation_Report_Type"] != "FM94_1" or row["precipitation_Source_Code"] != "412"
                or row["precipitation_Source_Station_ID"] != "WMO-" + station[-5:]):
            stats["other_origin"] += 1
            continue
        try:
            lat, lon, alt, mm = (float(row[k]) for k in ("LATITUDE", "LONGITUDE", "ELEVATION", "precipitation"))
        except ValueError:
            stats["invalid_value"] += 1
            continue
        if (not all(map(math.isfinite, (lat, lon, alt, mm))) or not 0 <= mm <= 500
                or not -90 <= lat <= 90 or not -180 <= lon <= 180):
            stats["invalid_value"] += 1
            continue
        data = s.station_record(point, "NOAA-GHCNh", station, lat, lon, alt, dt, received)
        if data["distance_km"] > 5 or abs(data["elevation_delta_m"]) > 100:
            stats["unmatched_location"] += 1
            continue
        stats["positive" if mm > 0 else "explicit_zero"] += 1
        yield {**data, "interval_start": s.iso(dt - timedelta(hours=1)), "duration_minutes": 60,
               "model": "GHCNh", "quality": "suspect" if reason else "ok", "quality_reason": reason,
               "values": {"precipitation_mm": mm}}


def capture(root, fetch=s.download, clock=s.now):
    now = clock()
    path = root / now.strftime("%Y/%m/%d/ghcnh-00.json")
    if path.exists():
        return verify(path)
    start, end = _window(now)
    points = {p["point_id"]: p for p in s.points()}
    rows, requests, errors = [], [], []
    for station, key in STATIONS.items():
        for year in range(start.year, end.year + 1):
            url = f"{BASE}/{year}/psv/GHCNh_{station}_{year}.psv"
            request = {"url": url, "station_id": station, "year": year,
                       "window_first_end": s.iso(start), "window_last_end": s.iso(end)}
            try:
                data, sha, received = fetch(url)
                stats = Counter()
                records = list(parse(data, points[key], station, start, received, end=end, stats=stats))
                rows.extend(records)
                requests.append({**request, "sha256": sha, "retrieved_at": s.iso(received),
                                 "records": len(records), "availability": stats})
            except (OSError, ValueError, KeyError, TypeError, csv.Error, AttributeError) as exc:
                # O arquivo deste ano pode demorar a aparecer em janeiro.
                if isinstance(exc, HTTPError) and exc.code == 404 and year == now.year and now.month == 1:
                    requests.append({**request, "status": 404, "records": 0})
                    continue
                errors.append({"station_id": station, "year": year, "reason": type(exc).__name__})
                if isinstance(exc, HTTPError) and exc.code in (401, 403, 429):
                    return save(path, "ghcnh", rows, requests, errors, clock())
    return save(path, "ghcnh", rows, requests, errors, clock())


def diagnose(root):
    """Lê só o lote diário mais recente. Nenhum download ou soma de janelas sobrepostas."""
    path = max(root.glob("*/*/*/ghcnh-00.json"), default=None)
    if path is None:
        raise ValueError("nenhum lote GHCNh disponível")
    info = verify(path)
    if info["data_type"] != "ghcnh" or info["panel_sha256"] != s.digest(s.POINTS.read_bytes()):
        raise ValueError("lote de outro produto ou painel")
    # Manifestos anteriores à revisão preservam valores, mas não os motivos de exclusão.
    last = next((r["window_last_end"] for r in info["requests"] if "window_last_end" in r), info["decision_at"])
    start, end = _window(datetime.fromisoformat(last.replace("Z", "+00:00")))
    stations = {}
    points = {p["point_id"]: p for p in s.points()}
    rows = list(read(path.with_suffix(".jsonl.gz")))
    for station, key in STATIONS.items():
        selected = [r for r in rows if r["station_id"] == station and r["point_id"] == key
                    and s.iso(start) <= r["valid_at"] <= s.iso(end)]
        count = len(selected)
        if len({r["valid_at"] for r in selected}) != count:
            raise ValueError("horários duplicados no lote")
        reason = DIAGNOSTIC_ONLY.get((station, key))
        raw = Counter()
        requests = [r for r in info["requests"] if r.get("station_id") == station]
        complete = ({r["year"] for r in requests if "availability" in r}
                    == set(range(start.year, end.year + 1)))
        if complete:
            for request in requests:
                raw.update(request["availability"])
            if raw["positive"] + raw["explicit_zero"] != count or not count <= raw["reported_hours"] <= HOURS:
                raise ValueError("diagnóstico incompatível com a série")
        lat, lon, elevation, declared, assessed = OSCAR[station]
        latest = max((r["valid_at"] for r in selected), default=None)
        stations[station] = {
            "point_id": key, "possible_inmet_alias": INMET_ALIAS[station],
            "oscar_2026_12_19": {"distance_km": s.distance(points[key], lat, lon),
                                 "elevation_m": elevation, "declared": declared, "assessed": assessed},
            "raw_counts": dict(raw) if complete else None,
            "hours_without_report": HOURS - raw["reported_hours"] if complete else None,
            "available_hours": count, "coverage_fraction": count / HOURS,
            "hours_with_positive_mm": sum(r["values"]["precipitation_mm"] > 0 for r in selected),
            "hours_with_explicit_zero": sum(r["values"]["precipitation_mm"] == 0 for r in selected),
            "last_measurement": latest, "exclusion": reason,
            "eligible_hours": 0 if reason else sum(r["quality"] == "ok" for r in selected),
        }
    return {"as_of": info["decision_at"], "first_end": s.iso(start), "last_end": s.iso(end),
            "expected_hours": HOURS, "stations": stations, "errors": info["errors"]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=Path("lab/data"))
    args = parser.parse_args()
    try:
        summary = diagnose(args.data)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    print(json.dumps(summary, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
