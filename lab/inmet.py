"""Importa um CSV horário de estação automática INMET já obtido com autorização."""
from __future__ import annotations

import csv
import math
from datetime import datetime, timedelta
import io
import unicodedata

from . import sources as s
from .collect import save


def norm(text):
    return "".join(c for c in unicodedata.normalize("NFD", text.strip().upper()) if not unicodedata.combining(c))


def number(text):
    if text.strip().upper() in {"", "NULL", "NAN", "-9999", "-9999,0"}:
        return None
    v = float(text.replace(",", "."))
    if not math.isfinite(v):
        raise ValueError("número não finito")
    return v


def parse(payload, pts, retrieved):
    try:
        text = payload.decode("utf-8-sig")
    except UnicodeDecodeError:
        text = payload.decode("latin1")
    lines = csv.reader(io.StringIO(text), delimiter=";")
    meta = {}
    for row in lines:
        if len(row) < 2:
            continue
        key = norm(row[0]).rstrip(":")
        if key.startswith("DATA") and "UTC" in norm(row[1]):
            headers = [norm(c) for c in row]
            break
        meta[key] = row[1].strip()
    else:
        raise ValueError("cabeçalho Data/Hora UTC ausente")
    station = meta["CODIGO (WMO)"]
    point = next((p for p in pts if p["inmet_id"] == station and station), None)
    if not point:
        raise ValueError("estação fora do painel")
    lat, lon, alt = (number(meta[k]) for k in ("LATITUDE", "LONGITUDE", "ALTITUDE"))
    if s.distance(point, lat, lon) > 100:
        raise ValueError("estação distante do corredor")
    fields = {"PRECIPITACAO TOTAL, HORARIO (MM)": ("precipitation_mm", 1),
              "VENTO, RAJADA MAXIMA (M/S)": ("gust_kmh", 3.6),
              "VENTO, VELOCIDADE HORARIA (M/S)": ("wind_speed_kmh", 3.6),
              "TEMPERATURA DO AR - BULBO SECO, HORARIA": ("temperature_c", 1),
              "TEMPERATURA DO PONTO DE ORVALHO": ("dew_point_c", 1)}
    selected = [(i, field, factor) for i, key in enumerate(headers)
                for prefix, (field, factor) in fields.items() if key.startswith(prefix)]
    if not any(f == "precipitation_mm" for _, f, _ in selected):
        raise ValueError("arquivo sem precipitação horária em mm")
    seen = set()
    for row in lines:
        if not row:
            continue
        time = row[1].upper().replace("UTC", "").strip().replace(":", "")
        day = row[0].strip().replace("/", "-")
        dt = datetime.strptime(f"{day} {time}", "%Y-%m-%d %H%M").replace(tzinfo=s.UTC)
        if dt.minute or dt > retrieved or dt in seen:
            raise ValueError("intervalo incompleto, futuro ou duplicado")
        seen.add(dt)
        values = {}
        for i, field, factor in selected:
            v = number(row[i])
            if v is not None and field.endswith(("_mm", "_kmh")) and v < 0:
                v = None
            values[field] = round(v * factor, 3) if v is not None else None
        missing = sum(v is None for v in values.values())
        yield {**s.station_record(point, "INMET", station, lat, lon, alt, dt, retrieved),
               "interval_start": s.iso(dt - timedelta(hours=1)), "duration_minutes": 60,
               "model": "automatic", "values": values,
               "quality": "ok" if not missing else "missing" if missing == len(values) else "partial"}


def ingest(file, root):
    payload = file.read_bytes()
    sha = s.digest(payload)
    received = s.now()
    rows = list(parse(payload, s.points(), received))
    if not rows:
        raise ValueError("arquivo vazio")
    # Arquivos autorizados locais não entram no fluxo do GitHub Actions.
    path = root / "private" / "inmet" / rows[0]["station_id"] / f"observations-{sha}.json"
    return save(path, "inmet", rows, [{"sha256": sha, "records": len(rows)}], [], s.now())["records"]
