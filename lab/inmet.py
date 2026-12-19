"""Leitor de CSV horário de estações automáticas INMET obtido com autorização."""
from __future__ import annotations

import csv
from datetime import datetime, timedelta
import io
import math
from pathlib import Path
import re
import unicodedata

from . import sources as s
from .collect import save

MAX_CSV = 8_000_000
# Cabeçalhos normalizados, fator de conversão e limites de plausibilidade.
FIELDS = {
    "PRECIPITACAO TOTAL HORARIO MM": ("precipitation_mm", 1, 0, 500),
    "VENTO RAJADA MAXIMA M/S": ("gust_kmh", 3.6, 0, 450),
    "VENTO VELOCIDADE HORARIA M/S": ("wind_speed_kmh", 3.6, 0, 450),
    "TEMPERATURA DO AR BULBO SECO HORARIA C": ("temperature_c", 1, -60, 60),
    "TEMPERATURA DO PONTO DE ORVALHO C": ("dew_point_c", 1, -85, 55),
    "UMIDADE RELATIVA DO AR HORARIA %": ("relative_humidity_pct", 1, 0, 100),
}
META = {
    "CODIGO WMO": "inmet_id", "WMO": "inmet_id", "CODIGO DA ESTACAO": "inmet_id",
    "CODIGO ESTACAO": "inmet_id", "CD ESTACAO": "inmet_id",
    "LATITUDE": "latitude", "LATITUDE GRAUS": "latitude",
    "LONGITUDE": "longitude", "LONGITUDE GRAUS": "longitude",
    "ALTITUDE": "altitude_m", "ALTITUDE M": "altitude_m",
    "ESTACAO": "name", "NOME DA ESTACAO": "name", "UF": "uf", "REGIAO": "region",
}


def norm(text):
    text = unicodedata.normalize("NFD", text.upper())
    text = "".join(c for c in text if not unicodedata.combining(c))
    return re.sub(r"[^A-Z0-9%/]+", " ", text).strip()


def number(text):
    if text.strip().upper() in {"", "NULL", "NAN", "NA", "N/A"}:
        return None
    value = float(text.strip().replace(",", "."))
    if not math.isfinite(value):
        raise ValueError("número não finito")
    return None if value == -9999 else value


def validate_location(meta):
    for key, low, high in (("latitude", -90, 90), ("longitude", -180, 180), ("altitude_m", -500, 9000)):
        if meta.get(key) is None or not low <= meta[key] <= high:
            raise ValueError(f"{key} ausente ou inválida")


def header(payload):
    if not 0 < len(payload) <= MAX_CSV or b"\0" in payload:
        raise ValueError("CSV vazio, binário ou grande demais")
    try:
        text = payload.decode("utf-8-sig")
    except UnicodeDecodeError:
        text = payload.decode("latin1")
    lines = csv.reader(io.StringIO(text), delimiter=";", strict=True)
    meta = {}
    for row in lines:
        if len(row) < 2:
            continue
        key = norm(row[0])
        if key.split()[:1] == ["DATA"] and norm(row[1]) == "HORA UTC":
            headers = [norm(c) for c in row]
            break
        if key in META:
            field = META[key]
            value = row[1].strip()
            if field in ("latitude", "longitude", "altitude_m"):
                value = number(value)
            if field in meta and meta[field] != value:
                raise ValueError(f"metadados conflitantes em {field}")
            meta[field] = value
    else:
        raise ValueError("cabeçalho Data/Hora UTC ausente")
    # Apesar do rótulo CODIGO (WMO), os CSVs usam códigos alfanuméricos
    # INMET. Não inferir a equivalência com identificadores WMO numéricos.
    station = meta.get("inmet_id", "").upper()
    if not re.fullmatch(r"[A-Z][0-9]{3}", station):
        raise ValueError("código INMET ausente ou inválido")
    meta["inmet_id"] = station
    validate_location(meta)
    selected = [(i, *FIELDS[k]) for i, k in enumerate(headers) if k in FIELDS]
    names = {col[1] for col in selected}
    if "precipitation_mm" not in names or len(names) != len(selected):
        raise ValueError("precipitação horária em mm ausente ou campo duplicado")
    return meta, selected, lines


def match(meta, pts):
    points = [p for p in pts if p.get("inmet_id") == meta["inmet_id"]]
    if len(points) != 1:
        raise ValueError("estação ausente ou ambígua no painel")
    point = points[0]
    validate_location(point)
    if (s.distance(point, meta["latitude"], meta["longitude"]) > 5
            or abs(meta["altitude_m"] - point["altitude_m"]) > 100):
        raise ValueError("estação fora da tolerância de 5 km ou 100 m")
    return point


def _utc(day, hour):
    day = day.strip().replace("/", "-")
    if re.fullmatch(r"[0-9]{2}-[0-9]{2}-[0-9]{4}", day):
        day = "-".join(reversed(day.split("-")))
    clock = re.fullmatch(r"([0-9]{2})(?:00|:00(?::00)?)(?:\s*UTC)?", hour.strip().upper())
    if not clock or not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", day):
        raise ValueError("data inválida ou fora da hora cheia UTC")
    return datetime.fromisoformat(day).replace(hour=int(clock[1]), tzinfo=s.UTC)


def hourly(selected, lines, retrieved, year=None):
    if retrieved.utcoffset() is None:
        raise ValueError("coleta sem fuso")
    seen = set()
    for row in lines:
        if not row or not any(row):
            continue
        if len(row) <= selected[-1][0]:
            raise ValueError("linha incompleta")
        dt = _utc(row[0], row[1])
        if year is None:
            year = dt.year
        if dt.year != year or dt > retrieved or dt in seen:
            raise ValueError("ano divergente, data futura ou hora duplicada")
        seen.add(dt)
        values = {}
        for i, field, factor, low, high in selected:
            value = number(row[i])
            values[field] = (round(value * factor, 3)
                             if value is not None and low <= value * factor <= high else None)
        yield dt, values
    if not seen:
        raise ValueError("arquivo sem observações")


def observation(meta, point, dt, values, retrieved):
    row = s.station_record(point, "INMET", meta["inmet_id"], meta["latitude"],
                           meta["longitude"], meta["altitude_m"], dt, retrieved)
    missing = sum(v is None for v in values.values())
    return {**row, "interval_start": s.iso(dt - timedelta(hours=1)), "duration_minutes": 60,
            "model": "automatic", "values": values,
            "quality": "ok" if not missing else "missing" if missing == len(values) else "partial"}


def parse(payload, pts, retrieved):
    meta, selected, lines = header(payload)
    point = match(meta, pts)
    for dt, values in hourly(selected, lines, retrieved):
        yield observation(meta, point, dt, values, retrieved)


def private_directory(root):
    lab = Path(__file__).resolve().parent
    dest = (root / "private" / "inmet").resolve()
    if dest.is_relative_to(lab.parent) and not dest.is_relative_to(lab / "data"):
        raise ValueError("dentro do projeto, arquivos privados só podem ficar em lab/data")
    return dest


def ingest(file, root):
    with file.open("rb") as src:
        payload = src.read(MAX_CSV + 1)
    sha = s.digest(payload)
    rows = list(parse(payload, s.points(), s.now()))
    path = private_directory(root) / rows[0]["station_id"] / f"observations-{sha}.json"
    return save(path, "inmet", rows, [{"sha256": sha, "records": len(rows)}], [], s.now())["records"]
