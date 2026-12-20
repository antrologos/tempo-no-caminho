"""WeatherNext 3 histórico de 0,1°, 12 segundas às 00 UTC, hora +24.

python -m pip install icechunk==2.5.0 zarr==3.4.2
python -m lab.retrospective.wn3 --stations stations.csv --output wn3.npz

Google WeatherNext 3 from dynamical.org. https://doi.org/10.5281/zenodo.18777399
https://dynamical.org/catalog/google-weathernext3-forecast-15-day-0-1-degree-virtual/
Dados históricos © 2024-6 Google LLC sob CC BY 4.0. Recorte na célula mais
próxima e conversão de unidade. A rodada não comprova disponibilidade original.
"""
from __future__ import annotations

import argparse
import asyncio
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

from .gfs import stations

COLLECTION = "google-weathernext3-forecast-15-day-0-1-degree-virtual"
VERSION = "v0.1.0"
URL = f"https://google-weathernext3.r2.dynamical.org/{COLLECTION}/{VERSION}.icechunk"
CHUNKS = "https://wn.dynamical.org/chunks/"
FIELD = "precipitation_surface"  # total_precipitation_1hr nativo do Google
CREDIT = "Google WeatherNext 3 from dynamical.org. https://doi.org/10.5281/zenodo.18777399"
TERMS = "https://storage.googleapis.com/weathernext-public/terms-of-use.pdf"
# Calendário fixado antes de ler os valores. Cada mapa global custa ~24 MB.
WEEKS = (0, 4, 8, 12, 16, 20, 24, 28, 32, 36, 41, 46)
LEAD = 24
MAX_MAP_BYTES = 560 * 1024**2


def dates(now):
    if now.utcoffset() is None:
        raise ValueError("corte sem fuso horário")
    runs = np.datetime64("2026-01-05T00", "h") + 168 * np.array(WEEKS)
    cutoff = np.datetime64(now.astimezone(timezone.utc).replace(tzinfo=None))
    if runs[-1] + np.timedelta64(LEAD + 1, "h") > cutoff:
        raise ValueError("a última hora válida precisa ter terminado há pelo menos uma hora")
    return runs


def grid(lat, lon):
    """A grade Dynamical começa em -90° e as longitudes vão de 0° a 359,9°."""
    return np.rint(lat * 10).astype(int) + 900, np.rint(lon * 10).astype(int) % 3600


def validate(group, times):
    rate = group[FIELD]
    if (rate.metadata.dimension_names != ("init_time", "statistic", "lead_time", "y", "x")
            or rate.chunks != (1, 1, 1, 1801, 3600)
            or rate.attrs.get("units") != "kg m-2 s-1" or rate.attrs.get("step_type") != "avg"
            or group["init_time"].attrs.get("units") != "seconds since 1970-01-01"
            or group["lead_time"].attrs.get("units") != "seconds"
            or not np.array_equal(group["lead_time"][:LEAD], np.arange(1, LEAD+1)*3600)
            or not np.allclose(group["y"][:], np.arange(-900, 901)/10, atol=1e-5, rtol=0)
            or not np.allclose(group["x"][:], np.arange(3600)/10, atol=2e-5, rtol=0)):
        raise ValueError("grade, unidade ou eixos incompatíveis com WeatherNext 3")
    axis = group["init_time"][:].astype("datetime64[s]")
    runs = np.searchsorted(axis, times)
    if np.any(runs >= axis.size) or not np.array_equal(axis[runs], times):
        raise ValueError("rodada ausente do arquivo WeatherNext 3")
    stats = list(group["statistic"][:])
    return runs, (stats.index("mean"), stats.index("p90"))


def amounts(rate, run, stat, y, x):
    """O Zarr decodifica a escala. A taxa em mm/s corresponde ao intervalo (+23, +24]."""
    flux = rate[int(run), stat, LEAD - 1, :, :][y, x]
    mm = np.asarray(flux, dtype=np.float32) * 3600
    if np.any(mm < 0) or np.isinf(mm).any():
        raise ValueError("precipitação horária inválida")
    return mm


async def map_bytes(store, runs, stats):
    """Consulta apenas o índice Icechunk antes de baixar os mapas globais."""
    total = 0
    for run in runs:
        for stat in stats:
            key = f"{FIELD}/c/{run}/{stat}/{LEAD-1}/0/0"
            total += await store.getsize(key)
            if total > MAX_MAP_BYTES:
                raise ValueError("mapas excedem 560 MiB comprimidos")
    return total


def save(path, sites, times, amounts_mm, snapshot):
    codes, lat, lon = sites
    y, x = grid(lat, lon)
    if amounts_mm.shape != (len(times), 2, len(codes)):
        raise ValueError("dimensões inesperadas")
    with path.open("wb") as f:
        np.savez_compressed(
            f, model="WeatherNext 3", collection=COLLECTION, version=VERSION, snapshot_id=snapshot,
            attribution=CREDIT, terms=TERMS, license="CC-BY-4.0", field=FIELD,
            station=codes, lat=lat, lon=lon, grid_lat=(y-900)/10, grid_lon=((x+1800)%3600-1800)/10,
            init_time=times, lead_hour=[LEAD], rain_mm=amounts_mm[:, 0, :, None],
            p90_mm=amounts_mm[:, 1, :, None])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stations", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--snapshot", help="ID de versão Icechunk para reprodução")
    args = parser.parse_args()
    times = dates(datetime.now(timezone.utc))
    sites = stations(args.stations)
    y, x = grid(*sites[1:])

    import icechunk
    import zarr

    auth = icechunk.containers_credentials({CHUNKS: icechunk.Credentials.HttpAccess()})
    config = icechunk.RepositoryConfig(
        max_concurrent_requests=2,
        storage=icechunk.StorageSettings(retries=icechunk.StorageRetriesSettings(max_tries=1)))
    repo = icechunk.Repository.open(icechunk.http_storage(URL), config=config,
                                    authorize_virtual_chunk_access=auth)
    session = (repo.readonly_session(snapshot_id=args.snapshot) if args.snapshot
               else repo.readonly_session("main"))
    group = zarr.open_group(store=session.store, mode="r", zarr_format=3, use_consolidated=False)
    runs, stats = validate(group, times)
    size = asyncio.run(map_bytes(session.store, runs, stats))
    print("Mapas comprimidos", size, "bytes", session.snapshot_id, flush=True)
    rate = group[FIELD]
    values = np.empty((len(runs), len(stats), len(y)), dtype=np.float32)
    for i, run in enumerate(runs):
        for j, stat in enumerate(stats):
            values[i, j] = amounts(rate, run, stat, y, x)
        print(times[i], "média e P90", np.isfinite(values[i]).sum(axis=1), flush=True)
    save(args.output, sites, times, values, session.snapshot_id)
    print("WeatherNext 3", session.snapshot_id, len(times), "rodadas", len(y), "estações")


if __name__ == "__main__":
    main()
