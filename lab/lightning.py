"""Observações recentes do NOAA GOES-19 GLM. Apenas o último instantâneo.

O LCFA agrupa pixels iluminados em flashes. O centro óptico pode estar longe
do solo e o produto não distingue raios intranuvem de descargas ao solo.
Cobertura descreve recepção de arquivos, nunca ausência de perigo.
"""
from __future__ import annotations

import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta
from http.client import HTTPException
import io
from math import cos, isfinite, radians
from pathlib import Path
import re
from threading import Event
from time import monotonic, sleep
from urllib.error import HTTPError
from urllib.request import Request, urlopen
import xml.etree.ElementTree as ET

from . import sources as s
from .collect import atomic, encode

BASE = "https://noaa-goes19.s3.amazonaws.com/"
SOURCE = "NOAA GOES-19 GLM-L2-LCFA"
# Recorte de uso do app, deliberadamente interno ao campo do GOES Leste.
# Sincronizar com Lightning.inBounds e alterar a versão se mudar a geometria.
DOMAIN = "goes19-americas-v1"
CENTER_LON = -75.2
ANGLE = 55
MIN_COS = cos(radians(ANGLE))
BOUNDS = [-130.2, -50, -31, 50]  # oeste, sul, leste, norte. Envoltória apenas.
STEP = timedelta(seconds=20)
SLOTS = 30
DELAY = timedelta(seconds=40)
KEY = re.compile(r"OR_GLM-L2-LCFA_G19_s([0-9]{14})_e([0-9]{14})_c([0-9]{14})\.nc")
TIME_KEY = "flash_time_offset_of_last_event"
WORKERS = 5
MAX_FILE = 4_000_000
MAX_FLASHES = 25_000


def in_bounds(lat, lon):
    """Calota esférica recortada em latitude e longitude. Os cantos da envoltória ficam de fora."""
    west, south, east, north = BOUNDS
    return (south <= lat <= north and west <= lon <= east and
            cos(radians(lat)) * cos(radians(lon - CENTER_LON)) >= MIN_COS)


def _utc(dt):
    if dt.utcoffset() is None:
        raise ValueError("hora sem fuso")
    return dt.astimezone(s.UTC)


def _prefix(dt):
    return dt.strftime("GLM-L2-LCFA/%Y/%j/%H/")


def _timestamp(label):
    value = datetime.strptime(label[:-1], "%Y%j%H%M%S").replace(
        microsecond=int(label[-1])*100_000, tzinfo=s.UTC)
    if value.strftime("%Y%j%H%M%S") != label[:-1]:
        raise ValueError("dia ordinal inválido")
    return value


def catalog(payload, prefix, starts, now):
    """Selecionar uma versão por faixa de 20 s, inclusive na virada UTC."""
    if len(payload) > 1_000_000 or b"<!DOCTYPE" in payload.upper():
        raise ValueError("catálogo inválido")
    root = ET.fromstring(payload)
    if (root.findtext("{*}Name") != "noaa-goes19" or root.findtext("{*}Prefix") != prefix
            or root.findtext("{*}IsTruncated") != "false"):
        raise ValueError("catálogo incompleto ou origem divergente")
    selected = {}
    for entry in root.findall("{*}Contents"):
        key = entry.findtext("{*}Key", "")
        match = KEY.fullmatch(key.removeprefix(prefix)) if key.startswith(prefix) else None
        if not match:
            continue
        start, end, created = map(_timestamp, match.groups())
        if (_prefix(start) != prefix or start not in starts or end != start+STEP
                or not end <= created <= now):
            continue
        if start not in selected or key > selected[start]:
            selected[start] = key
    return selected


def _text(attr):
    if isinstance(attr, bytes):
        return attr.decode("ascii")
    if isinstance(attr, str):
        return attr
    raise ValueError("atributo textual inesperado")


def _decode(data, name, count, units):
    """Interpretar tipos empacotados CF. h5py não aplica _Unsigned ou escala."""
    import numpy as np

    variable = data[name]
    if (variable.shape != (count,) or variable.dtype.kind not in "ufi"
            or _text(variable.attrs["units"]) != units):
        raise ValueError("campo com tipo, unidade ou dimensão incompatível")
    raw = variable[:]
    if "_FillValue" in variable.attrs:
        missing = raw == np.asarray(variable.attrs["_FillValue"]).item()
    else:
        missing = np.zeros(count, dtype=bool)
    if _text(variable.attrs.get("_Unsigned", "false")).lower() == "true" and raw.dtype.kind == "i":
        raw = raw.view(raw.dtype.str.replace("i", "u"))
    scale = float(np.asarray(variable.attrs.get("scale_factor", 1.0)).item())
    offset = float(np.asarray(variable.attrs.get("add_offset", 0.0)).item())
    if not (isfinite(scale) and scale > 0 and isfinite(offset)):
        raise ValueError("escala incompatível")
    value = raw.astype("float64") * scale + offset
    value[missing] = np.nan
    return value


def parse(payload, key, start, window_start):
    """Último evento óptico de cada flash, resolução de saída de um segundo."""
    import h5py

    if len(payload) > MAX_FILE or not payload.startswith(b"\x89HDF\r\n\x1a\n"):
        raise ValueError("arquivo fora do formato HDF5")
    with h5py.File(io.BytesIO(payload), "r") as data:
        meta = data.attrs
        def date(k):
            return _utc(datetime.fromisoformat(_text(meta[k]).replace("Z", "+00:00")))
        if (_text(meta["platform_ID"]) != "G19" or _text(meta["production_data_source"]) != "Realtime"
                or _text(meta["dataset_name"]) != key.rsplit("/", 1)[-1]
                or date("time_coverage_start") != start or date("time_coverage_end") != start+STEP):
            raise ValueError("boletim de outra origem ou horário")
        # Uma troca de posição do satélite exige rever a área publicada.
        west, south, east, north = BOUNDS
        lo = data["lon_field_of_view_bounds"][:]
        la = data["lat_field_of_view_bounds"][:]
        if not (len(lo) == len(la) == 2 and min(lo) <= west and max(lo) >= east
                and min(la) <= south and max(la) >= north
                and abs(float(data["nominal_satellite_subpoint_lon"][()])-CENTER_LON) < .5
                and abs(float(data["nominal_satellite_subpoint_lat"][()])) < .5):
            raise ValueError("a área de observação mudou")
        count = int(data["flash_count"][()])
        if not 0 <= count <= 50_000 or data["flash_id"].shape != (count,):
            raise ValueError("contagem de flashes incompatível")
        nav, loss = (float(data[name][()]) for name in
                     ("percent_navigated_L1b_events", "percent_uncorrectable_L0_errors"))
        if not (0 < nav <= 1 and 0 <= loss < 1):
            raise ValueError("navegação indisponível ou dados perdidos")
        flags = data["flash_quality_flag"].attrs
        if (_text(flags["flag_meanings"]).split()[0] != "good_quality_qf"
                or int(flags["flag_values"][0]) != 0):
            raise ValueError("código de qualidade não reconhecido")
        qf = _decode(data, "flash_quality_flag", count, "1")
        lats = _decode(data, "flash_lat", count, "degrees_north")
        lons = _decode(data, "flash_lon", count, "degrees_east")
        units = _text(data[TIME_KEY].attrs["units"])
        if not units.startswith("seconds since "):
            raise ValueError("unidade temporal não reconhecida")
        origin = datetime.fromisoformat(units[len("seconds since "):].replace("Z", "+00:00"))
        if origin.tzinfo is None:
            origin = origin.replace(tzinfo=s.UTC)
        if origin != start:
            raise ValueError("base temporal divergente")
        offsets = _decode(data, TIME_KEY, count, units)
        ids = data["flash_id"][:]
    seen, flashes, rejected = set(), [], 0
    for uid, q, dt, lat, lon in zip(ids, qf, offsets, lats, lons, strict=True):
        if (q != 0 or not -5 <= dt < 20 or not -90 <= lat <= 90 or not -180 <= lon <= 180):
            rejected += 1
            continue
        if uid in seen:
            raise ValueError("flash duplicado no produto")
        seen.add(uid)
        # O GLM pode encerrar um grupo iniciado no arquivo anterior. Offsets
        # negativos são legítimos, mas não estender a janela escolhida.
        stamp = int(start.timestamp() + float(dt))
        if stamp >= window_start.timestamp() and in_bounds(lat, lon):
            lat, lon = round(float(lat), 3), round(float(lon), 3)
            if in_bounds(lat, lon):
                flashes.append([stamp, lat, lon])
    return flashes, rejected, nav < 1 or loss > 0


def _get(url):
    req = Request(url, headers={"User-Agent": "TempoNoCaminho/1.0 (https://github.com/antrologos/tempo-no-caminho)"})
    with urlopen(req, timeout=10) as response:
        payload = response.read(MAX_FILE + 1)
    if len(payload) > MAX_FILE:
        raise ValueError("resposta acima do limite")
    return payload


def _request(url, fetch, deadline, stopped):
    for trial in range(2):
        if stopped.is_set() or monotonic() >= deadline:
            raise TimeoutError("limite da rodada")
        try:
            return fetch(url)
        except HTTPError as e:
            e.close()
            if e.code in (401, 403, 429):
                stopped.set()
            if trial or e.code not in (500, 502, 503, 504):
                raise
        except (OSError, HTTPException):
            if trial:
                raise
        sleep(1)


def capture(*, fetch=_get, clock=s.now, budget=100):
    now = _utc(clock())
    cutoff = now - DELAY
    end = cutoff.replace(second=(cutoff.second//20)*20, microsecond=0)
    begin = end-SLOTS*STEP
    starts = {end-i*STEP for i in range(1, SLOTS+1)}
    deadline = monotonic()+budget
    stopped, errors = Event(), Counter()
    keys, files, flashes = {}, [], []
    rejected = degraded = 0
    latest = None
    for prefix in sorted({_prefix(dt) for dt in starts}, reverse=True):
        if stopped.is_set() or monotonic() >= deadline:
            break
        try:
            payload = _request(BASE+"?list-type=2&prefix="+prefix, fetch, deadline, stopped)
            keys.update(catalog(payload, prefix, starts, now))
        except (ET.ParseError, OSError, HTTPException, ValueError, OverflowError) as e:
            errors["catalog_"+type(e).__name__] += 1
    if len(keys) < SLOTS:
        errors["not_listed"] = SLOTS-len(keys)
    batch = sorted(keys.items(), reverse=True)
    with ThreadPoolExecutor(max_workers=WORKERS) as pool:
        for i in range(0, len(batch), WORKERS):
            if stopped.is_set() or monotonic() >= deadline:
                errors["interrupted"] += len(batch)-i
                break
            jobs = [(a, b, pool.submit(_request, BASE+b, fetch, deadline, stopped))
                    for a, b in batch[i:i+WORKERS]]
            for dt, key, result in jobs:
                try:
                    payload = result.result()
                    good, skipped, poor = parse(payload, key, dt, begin)
                except (OSError, HTTPException, ValueError, IndexError, KeyError, TypeError, RuntimeError, OverflowError) as e:
                    errors[type(e).__name__] += 1
                    continue
                files.append({"key":key, "sha256":s.digest(payload)})
                rejected += skipped
                degraded += int(poor)
                latest = latest or dt+STEP
                flashes.extend(good)
    flashes.sort(reverse=True)
    if len(flashes) > MAX_FLASHES:
        errors["truncated"] = len(flashes)-MAX_FLASHES
        del flashes[MAX_FLASHES:]
    coverage = "unavailable" if not files else "partial" if errors or degraded else "complete"
    return dict(schema=1, source=SOURCE, generated_at=s.iso(clock()), window_start=s.iso(begin),
                window_end=s.iso(end), latest_at=s.iso(latest) if latest else None,
                coverage=coverage, expected=SLOTS, received=len(files), domain=DOMAIN, bounds=BOUNDS,
                flashes=flashes, rejected_global=rejected, degraded=degraded, errors=errors, files=files)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    data = capture()
    atomic(args.output, encode(data))
    print(f'GLM {data["received"]}/{SLOTS} arquivos em {data["window_end"]}, '
          f'{len(data["flashes"])} flashes no recorte, cobertura {data["coverage"]}.')
    if data["coverage"] != "complete":
        print("::warning::Cobertura GLM incompleta", data["errors"], "degradados", data["degraded"])
    if not data["received"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
