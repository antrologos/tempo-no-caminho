"""GFS histórico semanal na célula de 0,25° mais próxima da estação.

python -m pip install icechunk==2.5.0 zarr==3.4.2
python -m lab.retrospective.gfs --stations stations.csv --output gfs.npz --cache blocos

O padrão é segunda às 00 UTC. Para quinta às 12 UTC, use --weekday 3 --cycle 12.
Para repetir localmente, acrescente --offline --snapshot ID à chamada com cache.
CSV com station,lat,lon. O NPZ guarda rain_mm[rodada, estação, hora].
lead_hour indica o fim do intervalo de uma hora em UTC, a partir de init_time.
A inicialização do modelo não atesta a disponibilidade operacional da previsão.
https://dynamical.org/catalog/noaa-gfs-forecast/ · CC BY 4.0
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
from datetime import date, timedelta
from io import BytesIO
from pathlib import Path

import numpy as np

from ..collect import atomic

VERSION = "v0.2.7"
COLLECTION = "noaa-gfs-forecast"
URL = f"https://dynamical-noaa-gfs.s3.us-west-2.amazonaws.com/{COLLECTION}/{VERSION}.icechunk"
ATTRIBUTION = ("NOAA NWS NCEP GFS data processed by dynamical.org "
               "from NOAA Open Data Dissemination archives.")
# A primeira fatia de tempo contém +0 a +104 h. A hora zero não é previsão.
LEADS = np.arange(1, 105)


def stations(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    codes = np.array([r["station"].strip() for r in rows])
    if not rows or "" in codes or len(set(codes)) != len(rows):
        raise ValueError("cadastro vazio ou código de estação ausente ou duplicado")
    lat = np.array([float(r["lat"]) for r in rows])
    lon = np.array([float(r["lon"]) for r in rows])
    if not (np.all(abs(lat) <= 90) and np.all(abs(lon) <= 180)):
        raise ValueError("coordenada inválida")
    return codes, lat, lon


def grid(lat, lon):
    """Índices de latitude decrescente e longitude crescente na grade global."""
    y = np.rint((90 - lat) * 4).astype(int)
    x = np.rint((180 + lon) * 4).astype(int) % 1440
    return y, x


def dates(start, end, weekday=0, cycle=0):
    """Inicializações semanais dentro do intervalo de datas UTC, incluindo os dois limites."""
    if weekday not in range(7) or cycle not in (0, 6, 12, 18):
        raise ValueError("dia da semana ou ciclo GFS inválido")
    if end < start:
        raise ValueError("período invertido")
    start += timedelta(days=(weekday - start.weekday()) % 7)
    if start > end:
        raise ValueError("período sem o dia da semana solicitado")
    days = np.arange(np.datetime64(start), np.datetime64(end) + np.timedelta64(1, "D"),
                     np.timedelta64(7, "D"))
    return days.astype("datetime64[h]") + np.timedelta64(cycle, "h")


def calendar(path, times):
    """Lê apenas as rodadas que o resultado publicado efetivamente avaliou."""
    with path.open(encoding="utf-8") as stream:
        result = json.load(stream)
    if not isinstance(result, dict) or not isinstance(result.get("gfs"), dict):
        raise ValueError("resultado sem calendário GFS")
    selected = result["gfs"].get("dates")
    allowed = {str(t) for t in times}
    if (not isinstance(selected, list) or not selected
            or any(not isinstance(t, str) or t not in allowed for t in selected)
            or selected != sorted(set(selected))):
        raise ValueError("o calendário deve listar as rodadas solicitadas em ordem crescente na janela")
    return np.array(selected, dtype="datetime64[h]")


def validate(group, times):
    rate = group["precipitation_surface"]
    if (rate.metadata.dimension_names != ("init_time", "lead_time", "latitude", "longitude")
            or rate.attrs.get("units") != "kg m-2 s-1" or rate.attrs.get("step_type") != "avg"
            or group["lead_time"].attrs.get("units") != "seconds"
            or not np.array_equal(group["lead_time"][:105], np.arange(105) * 3600)
            or not np.array_equal(group["latitude"][:], 90 - np.arange(721) / 4)
            or not np.array_equal(group["longitude"][:], np.arange(1440) / 4 - 180)
            or group["init_time"].attrs.get("units") != "seconds since 1970-01-01"):
        raise ValueError("grade, variável ou eixo de tempo incompatível com o GFS")
    runs = group["init_time"][:].astype("datetime64[s]")
    index = np.searchsorted(runs, times)
    if np.any(index >= runs.size) or not np.array_equal(runs[index], times):
        raise ValueError("rodada ausente do eixo de inicializações")
    return index


def hourly(rate, run, y, x):
    """Uma leitura vetorizada por rodada, preservando as lacunas do arquivo."""
    # kg/m²/s é mm/s médios desde o passo anterior, inclusive em +1 h.
    flux = rate.vindex[int(run), LEADS, y[:, None], x[:, None]]
    mm = np.asarray(flux, dtype=np.float32) * 3600
    return checked(mm, len(y))


def checked(mm, count):
    if (mm.dtype != np.float32 or mm.shape != (count, len(LEADS))
            or np.any(mm < 0) or np.isinf(mm).any()):
        raise ValueError("precipitação horária inválida")
    return mm


def save(path, sites, times, rain_mm, snapshot):
    codes, lat, lon = sites
    y, x = grid(lat, lon)
    with BytesIO() as f:
        np.savez_compressed(f, model="GFS", collection=COLLECTION, version=VERSION,
                            snapshot_id=snapshot, attribution=ATTRIBUTION, license="CC-BY-4.0",
                            station=codes, lat=lat, lon=lon, grid_lat=90-y/4, grid_lon=x/4-180,
                            init_time=times, lead_hour=LEADS, rain_mm=rain_mm, duration_h=1)
        atomic(path, f.getvalue())


def cache_dir(cache, snapshot, y, x):
    """A chave distingue a versão e as células em ordem."""
    grid_key = np.stack((y, x)).astype("<i4").tobytes()
    key = hashlib.sha256(f"{URL}/{snapshot}/mm-1-104".encode() + grid_key).hexdigest()
    return cache / key


def series(times, y, x, snapshot, cache, rate=None, runs=None):
    folder = cache_dir(cache, snapshot, y, x) if cache else None
    mm = np.empty((len(times), len(y), len(LEADS)), dtype=np.float32)
    for i, t in enumerate(times):
        path = folder / f"{t}.npz" if folder else None
        if path and path.is_file():
            with np.load(path, allow_pickle=False) as data:
                mm[i] = checked(data["rain_mm"], len(y))
        elif rate is None:
            raise ValueError(f"rodada ausente no cache em {t}")
        else:
            mm[i] = hourly(rate, runs[i], y, x)
            if path:
                with BytesIO() as f:
                    np.savez_compressed(f, rain_mm=mm[i])
                    atomic(path, f.getvalue())
    return mm


def download(times, y, x, snapshot, cache):
    import icechunk
    import zarr

    retries = icechunk.StorageRetriesSettings(
        max_tries=2, initial_backoff_ms=60_000, max_backoff_ms=120_000)
    config = icechunk.RepositoryConfig(
        max_concurrent_requests=3, storage=icechunk.StorageSettings(retries=retries))
    repo = icechunk.Repository.open(icechunk.http_storage(URL), config=config)
    session = (repo.readonly_session(snapshot_id=snapshot) if snapshot
               else repo.readonly_session("main"))
    print(f"Versão para retomar com --snapshot {session.snapshot_id}", flush=True)
    with zarr.config.set({"array.sharding_coalesce_max_gap_bytes": 0}):
        group = zarr.open_group(store=session.store, mode="r", zarr_format=3, use_consolidated=False)
        runs = validate(group, times)
        rate = group["precipitation_surface"]
        return series(times, y, x, session.snapshot_id, cache, rate, runs), session.snapshot_id


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stations", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--start", type=date.fromisoformat, default=date(2024, 1, 1))
    parser.add_argument("--end", type=date.fromisoformat, default=date(2026, 11, 30))
    parser.add_argument("--weekday", type=int, choices=range(7), default=0,
                        help="dia da semana em UTC, de 0 (segunda) a 6 (domingo)")
    parser.add_argument("--cycle", type=int, choices=(0, 6, 12, 18), default=0,
                        help="hora de inicialização em UTC")
    parser.add_argument("--snapshot", help="ID de versão Icechunk para reprodução")
    parser.add_argument("--cache", type=Path, help="salva por rodada para retomar a coleta")
    parser.add_argument("--offline", action="store_true")
    parser.add_argument("--calendar", type=Path, help="reproduz as datas do JSON de resultados")
    args = parser.parse_args()
    sites = stations(args.stations)
    y, x = grid(*sites[1:])
    times = dates(args.start, args.end, args.weekday, args.cycle)
    if args.calendar:
        times = calendar(args.calendar, times)

    if args.offline:
        if not args.cache or not args.snapshot:
            parser.error("--offline exige --cache e --snapshot")
        snapshot = args.snapshot
        mm = series(times, y, x, snapshot, args.cache)
    else:
        mm, snapshot = download(times, y, x, args.snapshot, args.cache)
    save(args.output, sites, times, mm, snapshot)
    print(f"GFS {snapshot} · {len(times)} rodadas · {len(y)} estações · "
          f"{np.isfinite(mm).sum()} horas válidas")


if __name__ == "__main__":
    main()
