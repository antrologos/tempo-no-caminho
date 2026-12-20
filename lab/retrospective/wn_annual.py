"""Precipitação horária WeatherNext 3 nos arquivos anuais de 2024 e 2025.

Google WeatherNext 3 from dynamical.org. https://doi.org/10.5281/zenodo.18777399
Histórico CC BY 4.0. Acesso aos arquivos espaciais da distribuição estatística.
https://developers.google.com/weathernext/guides/gcs
"""
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
from io import BytesIO
import json
from pathlib import Path
from threading import Lock
import time
from urllib.request import Request, urlopen

import numpy as np

from ..collect import atomic
from . import wn3, wn_series

SOURCE = "weathernext_3_0_0_statistics/zarr"
BASE = wn3.CHUNKS + SOURCE
ARCHIVE = f"{SOURCE}/2024-2025/6hr_inits.zarr"
LEADS = (12, 18, 30, 39, 48, 57, 69, 78)
LIMIT = 2_900_000_000


def calendar():
    start = np.datetime64("2024-01-01T00", "h")
    for i in sorted(range(105), key=lambda k: (k % 13, k)):
        yield start + np.timedelta64(168*i, "h"), LEADS[i % len(LEADS)]


def root(year):
    if year not in (2024, 2025):
        raise ValueError("Ano fora do histórico anual")
    return f"{BASE}/{year}/6hr_inits.zarr"


def key(t, h, stat):
    year = int(str(t)[:4])
    first = np.datetime64(f"{year}-01-01T00", "h")
    index = (t-first) // np.timedelta64(6, "h")
    if t != first + index * np.timedelta64(6, "h") or h not in LEADS or stat not in ("mean", "p90"):
        raise ValueError("Rodada, prazo ou estatística inválida")
    return f"{root(year)}/total_precipitation_1hr_{stat}/c/{index}/{h-1}/0/0"


def validate(meta, year):
    """O calendário anual tem quatro rodadas diárias e prazos +1 a +360 em horas."""
    # O espelho fornece os metadados consolidados, mas não os vetores avulsos
    # de coordenadas. Usamos a convenção espacial e temporal do guia do Google.
    nruns = 1464 if year == 2024 else 1460
    if (meta["init_time"]["attributes"]["units"] != f"hours since {year}-01-01 00:00:00"
            or meta["lead_time"]["attributes"]["units"] != "hours"
            or [meta[k]["shape"] for k in ("init_time", "lead_time", "lat_0p1", "lon_0p1")]
            != [[nruns], [360], [1801], [3600]]):
        raise ValueError("Eixos incompatíveis com o arquivo anual")
    for stat in ("mean", "p90"):
        field = meta[f"total_precipitation_1hr_{stat}"]
        attrs = field["attributes"]
        if (field["shape"] != [nruns, 360, 1801, 3600] or field["data_type"] != "float32"
                or field["dimension_names"] != ["init_time", "lead_time", "lat_0p1", "lon_0p1"]
                or field["chunk_grid"]["configuration"]["chunk_shape"] != [1, 1, 1801, 3600]
                or [c["name"] for c in field["codecs"]] != ["bytes", "zstd"]
                or field["codecs"][0]["configuration"]["endian"] != "little"
                or attrs["units"] != "m" or attrs["grid_degrees"] != .1
                or attrs["step_type"] != "accumulated"):
            raise ValueError("Unidade, grade ou formato de precipitação incompatível")


def fetch(url, ledger, lock):
    with urlopen(Request(url, method="HEAD"), timeout=30) as head:
        size = int(head.headers["Content-Length"])
        etag = head.headers["ETag"]
    stop = size * 56 // 100
    headers = {"Range": f"bytes=0-{stop-1}"}
    if etag:
        headers["If-Match"] = etag
    # Reserve o volume antes de consumir o corpo. Apenas o par média/P90 é concorrente.
    with lock:
        used = int(ledger.read_text()) if ledger.exists() else 0
        if stop <= 0 or stop > 15_000_000 or used + stop > LIMIT:
            raise ValueError("Orçamento de leitura esgotado ou mapa de tamanho inesperado")
        response = urlopen(Request(url, headers=headers), timeout=60)
        try:
            if (response.status != 206 or response.headers["Content-Range"] != f"bytes 0-{stop-1}/{size}"
                    or int(response.headers["Content-Length"]) != stop):
                raise ValueError("Resposta incompatível com o intervalo solicitado")
            atomic(ledger, str(used + stop).encode())
        except Exception:
            response.close()
            raise
    with response:
        data = response.read(stop)
        if len(data) != stop:
            raise OSError("Faixa de bytes incompleta")
        return data


def read_field(path, url, y, x, ledger, lock):
    if path.exists():
        return wn_series.checked(np.load(path, allow_pickle=False), len(y))
    data = fetch(url, ledger, lock)
    mm = wn_series.decode_prefix(data, y, x)
    with BytesIO() as stream:
        np.save(stream, mm)
        atomic(path, stream.getvalue())
    return mm


def collect(stations, cache, output, offline=False):
    sites = wn3.stations(stations)
    y, x = wn3.grid(*sites[1:])
    digest = hashlib.sha256(np.stack((y, x)).astype("<i4").tobytes()).hexdigest()
    folder = cache / ARCHIVE / digest
    ledger = folder / "bytes"
    records = {}
    remaining = []
    # Ao preencher uma falha antiga, mantenha na saída os pares posteriores já lidos.
    for t, h in calendar():
        files = [(folder / f"{str(t)[:10]}-{h}-{name}.npy", key(t, h, name))
                 for name in ("mean", "p90")]
        if all(path.is_file() for path, _ in files):
            records[t, h] = [wn_series.checked(np.load(path, allow_pickle=False), len(y))
                             for path, _ in files]
        elif not offline:
            remaining.append((t, h, files))
    checked = set()
    failures = 0
    lock = Lock()
    for t, h, files in remaining:
        year = int(str(t)[:4])
        try:
            if year not in checked:
                with urlopen(f"{root(year)}/zarr.json", timeout=30) as response:
                    meta = json.loads(response.read(500_000))
                validate(meta["consolidated_metadata"]["metadata"], year)
                checked.add(year)
            with ThreadPoolExecutor(max_workers=2) as pool:
                pending = [pool.submit(read_field, path, url, y, x, ledger, lock) for path, url in files]
                pair = [future.result() for future in pending]
        except OSError as exc:
            failures += 1
            print(t, h, "Falha de leitura", str(exc)[:220], flush=True)
            if failures >= 3 or getattr(exc, "code", None) == 429:
                raise
            time.sleep(15)
            continue
        failures = 0
        records[t, h] = pair
        wn_series.export(output, sites, records, ARCHIVE)
        print(len(records), t, h, ledger.read_text(), flush=True)
    if not records:
        raise ValueError("Nenhuma rodada completa")
    wn_series.export(output, sites, records, ARCHIVE)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    for flag in ("stations", "output", "cache"):
        cli.add_argument(f"--{flag}", type=Path, required=True)
    cli.add_argument("--offline", action="store_true")
    collect(**vars(cli.parse_args()))
