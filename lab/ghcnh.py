"""Chuva horária do NOAA NCEI. Uma fotografia diária com janela móvel."""
import csv
import io
import math
from datetime import datetime, timedelta
from urllib.error import HTTPError

from . import sources as s
from .collect import save, verify

STATIONS = {"BRM00081682": "N2C", "BRM00086734": "CO1C", "BRM00086705": "CO2A"}
BASE = "https://noaa-ghcnh-pds.s3.amazonaws.com/hourly/access/by-year"


def parse(payload, point, station, start, received):
    seen = set()
    for row in csv.DictReader(io.StringIO(payload.decode("utf-8-sig")), delimiter="|"):
        if row["STATION"] != station:
            raise ValueError("estação inesperada")
        # O campo sem sufixo é horário. Descartar traços, QC, METAR e acumulados parciais.
        if (not row["precipitation"].strip() or row["precipitation_Measurement_Code"].strip()
                or row["precipitation_Quality_Code"].strip() or row["precipitation_Report_Type"] != "FM94_1"
                or row["precipitation_Source_Code"] != "412"
                or row["precipitation_Source_Station_ID"] != "WMO-" + station[-5:]):
            continue
        dt = datetime.strptime(row["DATE"], "%Y-%m-%dT%H:%M:%S").replace(tzinfo=s.UTC)
        if dt.minute or dt.second or not start <= dt <= received:
            continue
        if dt in seen:
            raise ValueError("hora duplicada")
        seen.add(dt)
        lat, lon, alt, mm = (float(row[k]) for k in ("LATITUDE", "LONGITUDE", "ELEVATION", "precipitation"))
        if not all(map(math.isfinite, (lat, lon, alt, mm))) or not 0 <= mm <= 500:
            continue
        data = s.station_record(point, "NOAA-GHCNh", station, lat, lon, alt, dt, received)
        if data["distance_km"] > 5 or abs(data["elevation_delta_m"]) > 100:
            continue
        yield {**data, "interval_start": s.iso(dt - timedelta(hours=1)), "duration_minutes": 60,
               "model": "GHCNh", "quality": "ok", "values": {"precipitation_mm": mm}}


def capture(root, fetch=s.download, clock=s.now):
    now = clock()
    path = root / now.strftime("%Y/%m/%d/ghcnh-00.json")
    if path.exists():
        return verify(path)
    start = now.replace(hour=0, minute=0, second=0) - timedelta(days=30)
    points = {p["point_id"]: p for p in s.points()}
    rows, requests, errors = [], [], []
    for station, key in STATIONS.items():
        for year in range(start.year, now.year + 1):
            url = f"{BASE}/{year}/psv/GHCNh_{station}_{year}.psv"
            try:
                data, sha, received = fetch(url)
                records = list(parse(data, points[key], station, start, received))
                rows.extend(records)
                requests.append({"url": url, "sha256": sha, "retrieved_at": s.iso(received),
                                 "records": len(records)})
            except (OSError, ValueError, KeyError, TypeError, csv.Error, AttributeError) as exc:
                # O arquivo deste ano pode demorar a aparecer em janeiro.
                if isinstance(exc, HTTPError) and exc.code == 404 and year == now.year and now.month == 1:
                    requests.append({"url": url, "status": 404, "records": 0})
                    continue
                errors.append({"station_id": station, "year": year, "reason": type(exc).__name__})
                if isinstance(exc, HTTPError) and exc.code in (401, 403, 429):
                    return save(path, "ghcnh", rows, requests, errors, clock())
    return save(path, "ghcnh", rows, requests, errors, clock())
