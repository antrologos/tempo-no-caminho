"""Volumes de 12 h de dois produtos prontos e dos pluviômetros. Sem ajuste ou mistura."""
from collections import Counter
from datetime import datetime, timedelta
from http.client import HTTPException
import json
from math import fsum, isfinite
from urllib.parse import urlencode

from . import cemaden, sources as s
from .science.archive import hour_matches, read_batch, utc

IDS = ("CM3321", "CM3064", "CM3886", "CM9091", "CM2997")
HOUR = timedelta(hours=1)
WINDOW = 12 * HOUR
INVALID = (AttributeError, IndexError, KeyError, OverflowError, TypeError, ValueError)
UNAVAILABLE = (OSError, HTTPException, *INVALID)


def panel():
    """Petrópolis, Belo Horizonte, Santos, Belém e Camaragibe. Mesma hora local."""
    sites = {p["point_id"]: p for p in cemaden.points()}
    return [sites[key] for key in IDS]


def _ends(start):
    """Tanto o Open-Meteo quanto a série horária do Cemaden rotulam o fim da hora."""
    if start.utcoffset() != timedelta(0) or start.minute or start.second or start.microsecond:
        raise ValueError("Início exige hora cheia em UTC")
    return [start + i * HOUR for i in range(1, 13)]


def _millimeters(value):
    return type(value) in (float, int) and isfinite(value) and value >= 0


def google_amount(payload, start, *, failures=None):
    """Uma única parte do dia do days:lookup, com início e fim explícitos em UTC."""
    def reject(reason):
        if failures is not None:
            failures[reason] = failures.get(reason, 0) + 1
        return None

    end = _ends(start)[-1]
    try:
        found = []
        for day in payload["forecastDays"]:
            for key in ("daytimeForecast", "nighttimeForecast"):
                part = day.get(key)
                if not part:
                    continue
                interval = part["interval"]
                begin = datetime.fromisoformat(interval["startTime"].replace("Z", "+00:00"))
                stop = datetime.fromisoformat(interval["endTime"].replace("Z", "+00:00"))
                if begin == start and stop == end:
                    found.append(part)
        if len(found) != 1:
            return reject("missing_interval" if not found else "duplicate_interval")
    except INVALID:
        return reject("invalid_interval")
    try:
        qpf = found[0]["precipitation"]["qpf"]
        if qpf["unit"] != "MILLIMETERS":
            return reject("invalid_unit")
        if not _millimeters(qpf["quantity"]):
            return reject("invalid_qpf")
        return float(qpf["quantity"])
    except INVALID:
        return reject("invalid_qpf")


def fetch_wn(sites, start):
    """Somar 12 médias horárias na mesma grade de tempo, em uma só consulta."""
    times = [t.strftime("%Y-%m-%dT%H:%M") for t in _ends(start)]
    if not sites:
        return {}
    args = {k: ",".join(str(p[k]) for p in sites) for k in ("latitude", "longitude")}
    args.update(timezone="GMT", models=s.WN3, hourly="precipitation",
                start_hour=times[0], end_hour=times[-1])
    try:
        data, _, received = s.get(s.ENSEMBLE + "?" + urlencode(args, safe=","))
        if received >= start:
            return {}
        if isinstance(data, dict):
            data = [data]
        if not isinstance(data, list) or len(data) != len(sites):
            return {}
    except UNAVAILABLE:
        return {}
    result = {}
    for i, (site, cell) in enumerate(zip(sites, data)):
        try:
            lat, lon = cell["latitude"], cell["longitude"]
            units, series = cell["hourly_units"], cell["hourly"]
            values = series["precipitation"]
            if (cell.get("location_id", 0) != i or cell["utc_offset_seconds"] != 0
                    or not (-90 <= lat <= 90 and -180 <= lon <= 180)
                    or s.distance(site, lat, lon) > 25
                    or units["time"] != "iso8601" or units["precipitation"] != "mm"
                    or series["time"] != times or not isinstance(values, list)
                    or len(values) != 12 or not all(map(_millimeters, values))):
                continue
            result[site["point_id"]] = fsum(values)
        except INVALID:
            continue
    return result


def _complete(rows, times):
    """Aplicar o mesmo critério às duas formas de receber as leituras."""
    if ([row["valid_at"] for row in rows] == times
            and all(row["quality"] == "ok" for row in rows)):
        amounts = [row["values"].get("precipitation_mm") for row in rows]
        if all(_millimeters(mm) and mm <= 500 for mm in amounts):
            return fsum(amounts)


def from_batch(path, start, now):
    """Apenas o lote do coletor de medições. Não completar com outras revisões."""
    info = json.loads(path.read_bytes())
    decision = utc(info["decision_at"])
    ends = _ends(start)
    ready = ends[-1] + cemaden.DELAY
    if not ready <= decision <= now:
        return None
    if (info.get("schema") != 1 or info["data_type"] != "cemaden" or info["panel_file"] != cemaden.PANEL.name
            or info["panel_sha256"] != s.digest(cemaden.PANEL.read_bytes())):
        raise ValueError("Lote do Cemaden incompatível")
    sites = {p["point_id"]: p for p in panel()}
    rows = {pid: [] for pid in sites}
    batch = decision, path.with_suffix(".jsonl.gz"), info
    for row in read_batch(batch, Counter()):
        pid, end = row["point_id"], utc(row["valid_at"])
        if pid not in sites or end not in ends:
            continue
        p = sites[pid]
        if (any(row[k] != p[k] for k in ("station_id", "latitude", "longitude", "uf", "region"))
                or row["station_lat"] != p["latitude"] or row["station_lon"] != p["longitude"]
                or not hour_matches(row, end, required=True) or utc(row["observed_at"]) != end):
            raise ValueError("Estação ou intervalo incompatível")
        if utc(row["retrieved_at"]) < ready:
            return None  # O lote atravessou o início da janela.
        rows[pid].append(row)
    times = [s.iso(t) for t in ends]
    totals = {pid: _complete(series, times) for pid, series in rows.items()}
    return {pid: mm for pid, mm in totals.items() if mm is not None}, info["sha256"]


def observations(sites, start, now):
    """Somar apenas 12 leituras completas, após a espera de estabilização do Cemaden."""
    ends = _ends(start)
    if now < ends[-1] + cemaden.DELAY:
        return {}
    times = [s.iso(t) for t in ends]
    result = {}
    for p in sites:
        pid = p["point_id"]
        try:
            payload, _, received = s.get(f"{cemaden.BASE}/{pid[2:]}/95")
            rows = [row for row in cemaden.parse(payload, p, received)
                    if times[0] <= row["valid_at"] <= times[-1]]
            amount = _complete(rows, times)
            if amount is not None:
                result[pid] = amount
        except UNAVAILABLE:
            continue
    return result
