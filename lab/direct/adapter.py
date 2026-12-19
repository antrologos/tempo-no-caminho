"""Leitura pontual de um único ciclo. Nenhum acesso ao importar este módulo."""
from __future__ import annotations

import math
from datetime import datetime, timedelta, timezone
from pathlib import Path

from ..sources import iso, location

BUCKET = "weathernext_3_0_0_ensembles"
PREFIX = "zarr/predictions.zarr"
GROUP = "res_0p1"
FIELDS = ("total_precipitation_1hr", "imerg_tp_1hr", "experimental_tp_1hr")
HOUR = timedelta(hours=1)
THRESHOLD = 0.2
MAX_CELLS = 24


def cycle(text):
    dt = datetime.fromisoformat(text.removesuffix("Z") + ("+00:00" if text.endswith("Z") else ""))
    if dt.tzinfo is None or dt.utcoffset() != timedelta(0) or dt.minute or dt.second or dt.microsecond:
        raise ValueError("A rodada deve ser uma hora cheia em UTC, com Z ou +00:00.")
    return dt.astimezone(timezone.utc)


def check_request(init, cells, now, *, spatial=False):
    if not 1 <= len(cells) <= MAX_CELLS:
        raise ValueError(f"Escolha de 1 a {MAX_CELLS} pares de ponto e hora.")
    if init.year < 2024 or (init.year < 2026 and init.hour % (3 if spatial else 6)):
        raise ValueError("Rodada inexistente no arquivo selecionado.")
    for _, h in cells:
        if not 1 <= h <= (48 if init.hour % 6 else 360):
            raise ValueError("Prazo fora do horizonte desta rodada.")
        if init + h * HOUR > now - HOUR:
            raise ValueError("A hora de validade deve estar pelo menos uma hora no passado.")


def open_group(*, project=None, local=None, spatial=False):
    """O layout espacial tem blocos globais. Usá-lo somente com cópia local."""
    if bool(project) == bool(local) or (spatial and not local):
        raise ValueError("Escolha uma origem. O formato espacial exige uma pasta local.")
    import xarray as xr

    if local:
        store = Path(local).resolve(strict=True)
        if not store.is_dir():
            raise ValueError("O Zarr local deve ser uma pasta.")
    else:
        from obstore.store import GCSStore
        from zarr.storage import ObjectStore
        gcs = GCSStore(bucket=BUCKET, prefix=PREFIX, client_options={
            "default_headers": {"x-goog-user-project": project},
        })
        store = ObjectStore(gcs, read_only=True)
    return xr.open_zarr(store, group=None if spatial else GROUP, chunks=None,
                        consolidated=None if spatial else True, decode_timedelta=True)


def mm(values, units):
    factor = {"m": 1000, "mm": 1}.get(units)
    if factor is None:
        raise ValueError("Unidade inesperada para um acumulado horário.")
    return [float(x)*factor if x is not None and math.isfinite(x) and x >= 0 else None
            for x in values]


def frequency(members):
    """Os mesmos IDs precisam estar presentes em todos os pontos do percurso."""
    if not members or any(len(row) != 64 for row in members):
        raise ValueError("Esperados 64 membros por ponto e prazo.")
    complete = [max(seq) for seq in zip(*members) if None not in seq]
    n = len(complete)
    wet = sum(x >= THRESHOLD for x in complete)
    return {"threshold_mm": THRESHOLD, "expected": 64, "member_count": n, "wet_count": wet,
            "fraction_of_complete": wet / n if n else None,
            "quality": "ok" if n == 64 else "partial" if n else "missing"}


def temporal_index(ds, h, spatial):
    import numpy as np
    lead = np.timedelta64(h, "h")
    if not spatial:
        return {"lead_time": lead}
    # No layout espacial os seis deslocamentos podem incluir horas negativas.
    leads, offsets = ds.lead_time.values, ds.lead_subtime.values
    if leads.dtype.kind != "m" or offsets.dtype.kind != "m" or offsets.size != 6:
        raise ValueError("Subtempos inesperados no arquivo espacial.")
    rows, cols = np.where(leads[:, None] + offsets[None, :] == lead)
    if rows.size != 1:
        raise ValueError("O prazo não identifica um único subtempo.")
    return {"lead_time": leads[rows[0]], "lead_subtime": offsets[cols[0]]}


def read_points(ds, init, cells, field, now, *, spatial=False):
    import numpy as np
    check_request(init, cells, now, spatial=spatial)
    if field not in FIELDS:
        raise ValueError("Variável não suportada.")
    stamp = np.datetime64(init.replace(tzinfo=None))
    if "init_time" in ds.dims:
        run = ds.sel(init_time=stamp)
    elif spatial and ds["init_time"].values == stamp:
        run = ds
    else:
        raise ValueError("Inicialização incompatível.")
    if not spatial:
        ready = run["is_processed"].item()
        limit = run["max_lead_hours"].values
        if ready != 1 or np.isnat(limit) or limit < np.timedelta64(max(h for _, h in cells), "h"):
            raise ValueError("Grupo incompleto ou prazo ainda indisponível.")
    values = run[field]
    units = values.attrs.get("units")
    lat, lon = ("lat_0p1", "lon_0p1") if spatial else ("lat", "lon")
    expected = {lat, lon, "lead_time", "sample"}
    if spatial:
        expected.add("lead_subtime")
    if set(values.dims) != expected or values.sizes["sample"] != 64:
        raise ValueError("Dimensões incompatíveis com o conjunto de superfície.")
    if "sample" in values.coords:
        ids = values["sample"].values.tolist()
        if len(set(ids)) != 64 or any(not isinstance(k, (int, str)) for k in ids):
            raise ValueError("Identificadores de membro inválidos.")
    else:
        ids = list(range(64))  # dimensão sem coordenada, índice original do arquivo
    rows = []
    for point, h in cells:
        # Indexar antes de materializar o vetor. Nunca ler o globo ou o ano inteiro.
        arr = values.sel(**temporal_index(run, h, spatial))
        cell = arr.sel({lat: point["latitude"], lon: point["longitude"] % 360},
                       method="nearest", tolerance=0.0501)
        if cell.dims != ("sample",):
            raise ValueError("A seleção deveria conter apenas os membros de uma célula.")
        amounts = mm(cell.values.tolist(), units)
        result = frequency([amounts])
        valid = init + HOUR * h
        rows.append({**location(point), "source": "weathernext3-zarr", "kind": "hindcast",
                     "family": "google_weathernext3", "model": "weathernext_3_0_0", "field": field,
                     "issued_at": iso(init), "available_at": None, "valid_at": iso(valid),
                     "interval_start": iso(valid-HOUR), "duration_minutes": 60,
                     "grid_lat": float(cell[lat]), "grid_lon": (float(cell[lon])+180) % 360 - 180,
                     "quality": result["quality"], "input_units": units, "lead_hours": h,
                     "values": {**result, "member_ids": ids, "members_mm": amounts}})
    return rows
