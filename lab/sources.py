"""Coleta de observações e previsões nos pontos públicos do ensaio."""
from __future__ import annotations

import csv
import hashlib
import json
import math
import re
import ssl
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen

UTC = timezone.utc
POINTS = Path(__file__).with_name("points.csv")
STATIONS = Path(__file__).with_name("stations.csv")
CEMADEN = Path(__file__).with_name("cemaden.csv")
EXTRA = Path(__file__).with_name("extra.csv")
OM = "https://api.open-meteo.com/v1/forecast"
ENSEMBLE = "https://ensemble-api.open-meteo.com/v1/ensemble"
AWC = "https://aviationweather.gov/api/data/metar"
MODELS = ("ecmwf_ifs", "gfs_seamless", "icon_seamless", "ukmo_seamless", "best_match")
ENSEMBLES = {
    "ecmwf_ifs025": ("ecmwf_ifs025_ensemble", 51),
    "gfs_seamless": ("ncep_gefs_seamless", 31),
    "icon_seamless": ("icon_seamless_eps", 40),
}
WN3 = "google_weathernext3_ensemble_mean"
VARS = {
    "precipitation": ("precipitation_mm", "mm"),
    "temperature_2m": ("temperature_c", "°C"),
    "dew_point_2m": ("dew_point_c", "°C"),
    "wind_speed_10m": ("wind_speed_kmh", "km/h"),
    "wind_gusts_10m": ("gust_kmh", "km/h"),
    "weather_code": ("weather_code", "wmo code"),
    "visibility": ("visibility_m", "m"),
    "cape": ("cape_jkg", "J/kg"),
    "precipitation_probability": ("provider_probability", "%"),
}
SUMMARY = {
    "precipitation": ("precipitation_mm", "mm"),
    **{f"precipitation_p{p}": (f"p{p}_mm", "mm") for p in (10, 25, 50, 75, 90)},
    "temperature_2m": VARS["temperature_2m"],
    "dew_point_2m": VARS["dew_point_2m"],
}


def now():
    return datetime.now(UTC).replace(microsecond=0)


def iso(dt):
    if dt.tzinfo is None:
        raise ValueError("data sem fuso")
    return dt.astimezone(UTC).isoformat(timespec="seconds").replace("+00:00", "Z")


def digest(payload):
    return hashlib.sha256(payload).hexdigest()


def read_panel(panel):
    with panel.open(encoding="utf8") as src:
        pts = list(csv.DictReader(src))
    for p in pts:
        for k in ("latitude", "longitude", "altitude_m"):
            p[k] = float(p[k])
        if not (-90 <= p["latitude"] <= 90 and -180 <= p["longitude"] <= 180 and -500 <= p["altitude_m"] < 9000):
            raise ValueError("local ou altitude inválida no painel")
    if not pts or len({p["point_id"] for p in pts}) != len(pts):
        raise ValueError("painel vazio ou identificadores de ponto duplicados")
    return pts


def stations():
    pts = read_panel(STATIONS)
    ids = [p["wmo_id"] for p in pts]
    if len(set(ids)) != len(ids) or not all(re.fullmatch(r"8[0-9]{4}", x) for x in ids):
        raise ValueError("cadastro de estações WMO inválido")
    for p in pts:
        if p["archive_id"] and p["archive_id"] != "BRM000" + p["wmo_id"]:
            raise ValueError("código de estação divergente entre NOAA e WMO")
    return pts


def points():
    pts = read_panel(POINTS)
    if len(pts) != 30:
        raise ValueError("painel v1 requer 30 pontos distintos")
    return pts


def location(p):
    return {k: v for k, v in p.items() if k not in ("station_id", "inmet_id")}


def download(url):
    req = Request(url, headers={"User-Agent": "TempoNoCaminho/1.0 (https://github.com/antrologos/tempo-no-caminho)"})
    with urlopen(req, timeout=40, context=ssl.create_default_context()) as response:
        data = response.read(12_000_001)
    if len(data) > 12_000_000:
        raise ValueError("resposta grande demais")
    return data, digest(data), now()


def get(url):
    data, sha, received = download(url)
    return json.loads(data or b"[]"), sha, received


def url_for(product, pts, hours):
    if product == "awc":
        return AWC + "?" + urlencode({
            "ids": ",".join(p["station_id"] for p in pts if p["station_id"]),
            "hours": hours, "format": "json",
        }, safe=",")
    query = {k: ",".join(str(p[k]) for p in pts) for k in ("latitude", "longitude")}
    query.update(timezone="GMT", forecast_hours=hours + 1)
    if product == "ensemble":
        query.update(models=",".join(ENSEMBLES), hourly="precipitation")
    elif product == "forecast":
        query.update(models=",".join(MODELS), hourly=",".join(VARS))
    elif product == "history":
        # Só horas encerradas há pelo menos uma hora. Impedir repetição em tempo real.
        query.update(models=WN3, hourly=",".join(SUMMARY), past_hours=hours, forecast_hours=0)
    else:
        raise ValueError(product)
    return (OM if product == "forecast" else ENSEMBLE) + "?" + urlencode(query, safe=",")


def measure(hourly, units, key, unit, i):
    if key not in hourly:
        return None
    if units.get(key) != unit or len(hourly[key]) != len(hourly["time"]):
        raise ValueError(f"unidade ou dimensão inesperada em {key}")
    value = hourly[key][i]
    if value is None:
        return None
    if not isinstance(value, (int, float)) or not math.isfinite(value):
        raise ValueError("medida inválida")
    if unit in ("mm", "km/h", "m") and value < 0:
        return None
    if unit == "%":
        return value / 100 if 0 <= value <= 100 else None
    return value


def om_records(product, pts, result, received):
    locations = result if isinstance(result, list) else [result]
    if len(locations) != len(pts):
        raise ValueError("número incorreto de locais")
    for p, loc in zip(pts, locations):
        if loc["utc_offset_seconds"] != 0 or distance(p, loc["latitude"], loc["longitude"]) > 60:
            raise ValueError("grade ou fuso inesperado")
        h, units = loc["hourly"], loc["hourly_units"]
        history = product == "history"
        ensemble = product == "ensemble"
        members = {}
        if ensemble:
            for m, (alias, count) in ENSEMBLES.items():
                # O controle aparece sem sufixo member00. Validar a ordem numérica.
                prefix = "precipitation"
                names = [f"{prefix}_{alias}"] + [f"{prefix}_member{j:02d}_{alias}" for j in range(1, count)]
                if not all(k in h for k in names):
                    raise ValueError(f"esquema do conjunto {m} mudou")
                members[m] = names
        times = [datetime.fromisoformat(t).replace(tzinfo=UTC) for t in h["time"]]
        if not times or any(b - a != timedelta(hours=1) for a, b in zip(times, times[1:])):
            raise ValueError("série horária inválida")
        for i, dt in enumerate(times):
            if history and received - dt < timedelta(hours=1):
                continue
            if not history and dt <= received:
                continue
            for model in ((WN3,) if history else ENSEMBLES if ensemble else MODELS):
                if ensemble:
                    mm = [measure(h, units, key, "mm", i) for key in members[model]]
                    good = [x for x in mm if x is not None]
                    probability = sum(v >= 0.2 for v in good) / len(good) if len(good) == len(mm) else None
                    values = {"threshold_mm": 0.2, "member_count": len(good),
                              "precipitation_probability": probability,
                              "precipitation_mm": sum(good) / len(good) if probability is not None else None,
                              "members_mm": mm}
                    quality = "ok" if probability is not None else "partial" if good else "missing"
                else:
                    values = {}
                    for variable, (field, unit) in (SUMMARY if history else VARS).items():
                        name = variable if history else f"{variable}_{model}"
                        values[field] = measure(h, units, name, unit, i)
                    missing = sum(v is None for v in values.values())
                    quality = "ok" if missing == 0 else "missing" if missing == len(values) else "partial"
                yield {**location(p), "source": "open-meteo", "kind": "hindcast" if history else "forecast",
                       "model": ("ensemble_" if ensemble else "") + model,
                       "issued_at": None, "retrieved_at": iso(received), "valid_at": iso(dt),
                       "grid_lat": loc["latitude"], "grid_lon": loc["longitude"],
                       "interval_start": iso(dt - timedelta(hours=1)), "duration_minutes": 60,
                       "quality": quality, "values": values}


def distance(p, lat, lon):
    a, b = map(math.radians, (lat, p["latitude"]))
    d = math.radians(lon - p["longitude"])
    x = math.sin((a - b) / 2)**2 + math.cos(a) * math.cos(b) * math.sin(d / 2)**2
    return round(12742 * math.asin(min(1, math.sqrt(x))), 3)


def station_record(point, provider, station, lat, lon, altitude, observed, received):
    return {**location(point), "kind": "observation", "station_id": station,
            "source": provider, "distance_km": distance(point, lat, lon),
            "station_lat": lat, "station_lon": lon, "station_altitude_m": altitude,
            "elevation_delta_m": None if altitude is None else round(altitude - point["altitude_m"], 2),
            "issued_at": None, "retrieved_at": iso(received), "observed_at": iso(observed),
            "valid_at": iso(observed)}


def knots(value):
    return round(value * 1.852, 2) if isinstance(value, (float, int)) and value >= 0 else None


def visibility(raw, miles):
    # Buscar grupo métrico após o vento para não capturar QNH ou horários.
    if "CAVOK" in raw.split():
        return 10000, True
    match = re.search(r"(?:KT|MPS)\s+(?:\d{3}V\d{3}\s+)?(\d{4})(?:NDV)?\b", raw)
    if match:
        m = int(match[1])
        return (10000, True) if m == 9999 else (m, m == 0)
    if miles is None:
        return None, None
    try:
        value = float(str(miles).rstrip("+"))
        return (round(value * 1609.344), str(miles).endswith("+")) if value >= 0 else (None, None)
    except ValueError:
        return None, None


def awc_records(pts, reports, received):
    if not isinstance(reports, list) or len(reports) >= 400:
        raise ValueError("lote METAR inválido ou possivelmente truncado")
    by_station = {p["station_id"]: p for p in pts if p["station_id"]}
    for r in reports:
        station = r["icaoId"]
        if station not in by_station or r["metarType"] not in ("METAR", "SPECI"):
            continue
        raw = r["rawOb"]
        if not raw or "NIL" in raw.split() or not raw.strip():
            continue
        obs = datetime.fromtimestamp(r["obsTime"], UTC)
        row = station_record(by_station[station], "NOAA-AWC", station, r["lat"], r["lon"],
                             r.get("elev"), obs, received)
        vis, censored = visibility(raw, r.get("visib"))
        codes = (r.get("wxString") or "").split()
        local = [code for code in codes if not code.startswith("VC")]
        def event(code):
            if any(code in token for token in local):
                return True
            if vis is None or " // " in raw or ("AUTO" in raw.split() and not codes and "CAVOK" not in raw):
                return None
            return False
        values = {"temperature_c": r.get("temp"), "dew_point_c": r.get("dewp"),
                  "wind_speed_kmh": knots(r.get("wspd")), "gust_kmh": knots(r.get("wgst")),
                  "visibility_m": vis, "visibility_censored": censored,
                  "fog": event("FG"), "mist": event("BR"), "thunder": event("TS"),
                  "thunder_vicinity": "VCTS" in codes, "rain": event("RA")}
        qc = r.get("qcField")
        yield {**row, "model": r["metarType"], "values": values,
               "quality": "suspect" if qc not in (None, 0) else "partial" if vis is None else "ok",
               "qc": qc, "wx_codes": codes, "station_reported_at": r.get("receiptTime"),
               "original": {k: r.get(k) for k in ("rawOb", "wspd", "wgst", "wdir", "visib", "clouds")}}
