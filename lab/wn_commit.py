"""Recibos de igualdade de um bloco WeatherNext 3. Não arquivar valores futuros.

O recibo cobre dez locais e oito campos por hora indivisível. Se a fonte mudar
um campo ou uma célula, o histórico não permite recuperar a previsão original.
A verificação de anterioridade do manifesto é independente da igualdade.
"""
from datetime import datetime, timedelta
from functools import lru_cache
import json
from math import isfinite

from . import sources as s

HOUR = timedelta(hours=1)
SLOTS = 6
N = 10
FIELDS = tuple(field for field, _ in s.SUMMARY.values())
INVALID = (ValueError, TypeError, KeyError, IndexError, AttributeError, OverflowError)


@lru_cache(maxsize=1)
def _panels():
    panels = {}
    for path in (s.STATIONS, s.CEMADEN):
        sites = s.read_panel(path)
        for index in range(0, len(sites), N):
            block = {p["point_id"]: p for p in sites[index:index + N]}
            if len(block) == N:
                panels[frozenset(block)] = path.name, block
    return panels


def _number(value):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not isfinite(value):
        raise ValueError("valor não numérico ou não finito")
    return float(value) or 0.0


def _signature(end, cells):
    """Normalização idêntica das células recebidas agora e das lidas depois."""
    if len(cells) != N:
        return None
    panel, sites = _panels()[frozenset(p["point_id"] for p, *_ in cells)]
    block = []
    for point, lat, lon, values in cells:
        pid = point["point_id"]
        site = sites[pid]
        lat, lon = _number(lat), _number(lon)
        if (any(point[k] != site[k] for k in ("latitude", "longitude", "region"))
                or abs(lat) > 90 or abs(lon) > 180 or s.distance(site, lat, lon) > 25
                or values.keys() != set(FIELDS)):
            return None
        data = [_number(values[k]) for k in FIELDS]
        # Média, P10, P25, P50, P75, P90, temperatura, ponto de orvalho.
        if min(data[:6]) < 0 or data[1:6] != sorted(data[1:6]):
            return None
        block.append([pid, site["latitude"], site["longitude"], lat, lon, data])
    canonical = ["wn3-block-v1", s.WN3, panel, s.iso(end), FIELDS, sorted(block)]
    return s.digest(json.dumps(canonical, separators=(",", ":"), allow_nan=False).encode())


def _utc(value):
    dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if dt.utcoffset() != timedelta(0):
        raise ValueError("hora UTC obrigatória")
    return dt


def digest(rows):
    """SHA-256 de dez linhas históricas da mesma hora e lote canônico, ou None."""
    try:
        rows = list(rows)
        if len(rows) != N:
            return None
        end = _utc(rows[0]["valid_at"])
        if end.minute or end.second or end.microsecond:
            return None
        received = _utc(rows[0]["retrieved_at"])
        cells = []
        for row in rows:
            if (row["source"] != "open-meteo" or row["model"] != s.WN3 or row["kind"] != "hindcast"
                    or row["quality"] != "ok" or row.get("issued_at") is not None
                    or _utc(row["valid_at"]) != end or _utc(row["interval_start"]) != end - HOUR
                    or row["duration_minutes"] != 60 or received < end + HOUR
                    or _utc(row["retrieved_at"]) != received
                    or ("decision_at" in row and _utc(row["decision_at"]) < received)):
                return None
            cells.append((row, row["grid_lat"], row["grid_lon"], row["values"]))
        return _signature(end, cells)
    except INVALID:
        return None


def past(result, hours):
    """Isolar o prefixo past_hours. O filtro adicional de ≥1 h continua em om_records.

    Mesmo um eixo futuro corrompido não deve invalidar o histórico já recebido.
    """
    if not isinstance(result, list):
        return result
    return [dict(loc, hourly={k: v[:hours] for k, v in loc["hourly"].items()
                              if k == "time" or k in s.SUMMARY}) for loc in result]


def _times(loc, i):
    if (loc["utc_offset_seconds"] != 0 or loc.get("location_id", i) != i
            or loc["hourly_units"]["time"] != "iso8601"):
        raise ValueError("identidade, fuso ou unidade do eixo de tempo inválida")
    # A API em GMT devolve YYYY-MM-DDTHH:00 sem sufixo.
    values = loc["hourly"]["time"]
    times = [datetime.fromisoformat(t).replace(tzinfo=s.UTC) for t in values]
    if (not times or any(t.strftime("%Y-%m-%dT%H:00") != v for t, v in zip(times, values))
            or any(b - a != HOUR for a, b in zip(times, times[1:]))):
        raise ValueError("eixo horário inválido")
    return times


def receipts(points, result, received):
    """Seis posições fixas para os fins +2 a +7 h desde a hora do recebimento."""
    out = [None] * SLOTS
    try:
        if len(points) != N or len(result) != N or received.utcoffset() is None:
            return out
        base = received.astimezone(s.UTC).replace(minute=0, second=0, microsecond=0)
        times = _times(result[0], 0)
        if any(_times(loc, i) != times for i, loc in enumerate(result[1:], 1)):
            return out
        for slot in range(SLOTS):
            end = base + (slot + 2) * HOUR
            if end not in times:
                continue
            index = times.index(end)
            try:
                cells = []
                for point, loc in zip(points, result):
                    values = {field: s.measure(loc["hourly"], loc["hourly_units"], name, unit, index)
                              for name, (field, unit) in s.SUMMARY.items()}
                    cells.append((point, loc["latitude"], loc["longitude"], values))
                out[slot] = _signature(end, cells)
            except INVALID:
                continue
    except INVALID:
        return [None] * SLOTS
    return out


def finalize(requests, decision):
    """O lote inteiro tem de estar pronto antes do início da hora de chuva."""
    for request in requests:
        received = _utc(request["retrieved_at"])
        base = received.replace(minute=0, second=0, microsecond=0)
        for i in range(SLOTS):
            if not received <= decision < base + (i + 1) * HOUR:
                request["wn3_receipts"][i] = None
