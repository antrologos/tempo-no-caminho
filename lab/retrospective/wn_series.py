"""WeatherNext 3, archived one-hour amounts at multiple leads for Brazilian stations.

Google WeatherNext 3 from dynamical.org. https://doi.org/10.5281/zenodo.18777399
CC BY 4.0 for historical fields. Original licence and transformations in README.
"""
from __future__ import annotations

import argparse
import asyncio
from datetime import datetime, timezone
import hashlib
from io import BytesIO
from pathlib import Path
import time

import numpy as np

from . import wn3
from ..collect import atomic

SNAPSHOT = "XJ1DB1TAKWPH838SH8Y0"
SLOTS = ((12, 48), (18, 57), (30, 69), (39, 78))
CUTOFF = np.datetime64("2026-12-01T00", "h")
MAX_BYTES = 2_700_000_000
PIXELS = 1801 * 3600


def calendar():
    start = np.datetime64("2026-01-05T00", "h")
    dates = np.arange(start, CUTOFF, np.timedelta64(168, "h"))
    # Distribute seasonal and lead coverage throughout the download, even if interrupted.
    for member in (0, 1):
        for i in sorted(range(len(dates)), key=lambda k: (k % 13, k)):
            t = dates[i]
            h = SLOTS[i % len(SLOTS)][member]
            if t + np.timedelta64(h, 'h') < CUTOFF:
                yield t, h


def check_layout(rate, lead):
    codecs = rate.metadata.codecs
    if (len(codecs) != 3 or [type(c).__name__ for c in codecs] !=
            ["ScaleOffset", "BytesCodec", "ZstdCodec"] or
            codecs[0].offset != 0 or codecs[0].scale != 3.6 or
            rate.dtype != np.dtype("<f4") or str(codecs[1].endian) != "little" or
            not np.array_equal(lead[:78], 3600 * np.arange(1, 79))):
        raise ValueError("Versão ou escala da grade mudou")


def decode_prefix(data, y, x):
    """Decode only the Zstandard prefix containing all sampled Brazilian grid rows."""
    import zstandard as zstd
    if zstd.frame_content_size(data) != 4 * PIXELS:
        raise ValueError("Tamanho de mapa inesperado")
    values = zstd.ZstdDecompressor().decompressobj().decompress(data)
    index = y * 3600 + x
    if len(values) < 4 * (index.max() + 1) or index.min() < 0:
        raise ValueError("Faixa parcial não cobre as estações")
    mm = np.frombuffer(values, dtype="<f4", count=len(values)//4)[index] / np.float32(3.6) * 3600
    return checked(mm, len(index))


def checked(mm, n):
    if (mm.shape != (n,) or np.any(mm < 0) or np.any(mm > 3000)
            or np.isinf(mm).any() or not np.isfinite(mm).any()):
        raise ValueError("Chuva inválida ou inteiramente ausente")
    return mm


def open_archive():
    import icechunk as ic
    import zarr
    auth = ic.containers_credentials({wn3.CHUNKS: ic.Credentials.HttpAccess()})
    config = ic.RepositoryConfig(max_concurrent_requests=2,
            storage=ic.StorageSettings(retries=ic.StorageRetriesSettings(max_tries=1)))
    repo = ic.Repository.open(ic.http_storage(wn3.URL), config=config, authorize_virtual_chunk_access=auth)
    s = repo.readonly_session(snapshot_id=SNAPSHOT)
    group = zarr.open_group(store=s.store, mode="r", zarr_format=3, use_consolidated=False)
    times = np.unique([t for t, h in calendar()])
    indices, stats = wn3.validate(group, times)
    check_layout(group[wn3.FIELD], group["lead_time"])
    return s, dict(zip(times, indices)), stats


async def fetch(store, key, budget):
    from zarr.abc.store import RangeByteRequest
    from zarr.core.buffer import default_buffer_prototype
    n = await store.getsize(key)
    stop = n * 56 // 100
    if stop < 1 or stop > 15_000_000 or stop > budget[0]:
        raise ValueError("Mapa ausente ou acima do orçamento de leitura")
    budget[0] -= stop
    buf = await store.get(key, default_buffer_prototype(), RangeByteRequest(0, stop))
    if buf is None or len(buf) != stop:
        raise ValueError("Faixa incompleta")
    return buf.to_bytes()


def export(path, sites, records, snapshot=SNAPSHOT):
    ids, lat, lon = sites
    y, x = wn3.grid(lat, lon)
    ordered = sorted(records)
    rain = np.stack([records[k] for k in ordered])
    with BytesIO() as stream:
        np.savez_compressed(stream, model="WeatherNext 3", snapshot_id=snapshot, attribution=wn3.CREDIT,
                            license="CC-BY-4.0", station=ids, lat=lat, lon=lon,
                            grid_lat=(y-900)/10, grid_lon=((x+1800)%3600-1800)/10,
                            init_time=np.array([t for t,h in ordered]), lead_hour=[h for t,h in ordered],
                            duration_h=1, rain_mm=rain[:, 0], p90_mm=rain[:, 1])
        atomic(path, stream.getvalue())


def collect(stations, cache, output, offline=False):
    now = np.datetime64(datetime.now(timezone.utc).replace(tzinfo=None))
    if now < CUTOFF:
        raise ValueError("Apenas histórico encerrado há pelo menos uma hora")
    sites = wn3.stations(stations)
    y, x = wn3.grid(*sites[1:])
    digest = hashlib.sha256(np.stack((y, x)).astype('<i4').tobytes()).hexdigest()
    folder = cache / SNAPSHOT / digest
    records = {}
    budget = [MAX_BYTES]
    session = None
    failures = 0
    async def pair_for_date(t, h, paths):
        nonlocal session
        if session is None:
            session = open_archive()
        source, runs, stats = session

        async def request_one(index, path):
            if not path.is_file():
                key = f"{wn3.FIELD}/c/{runs[t]}/{stats[index]}/{h-1}/0/0"
                raw = await fetch(source.store, key, budget)
                mm = decode_prefix(raw, y, x)
                with BytesIO() as stream:
                    np.save(stream, mm)
                    atomic(path, stream.getvalue())

        outcomes = await asyncio.gather(*(request_one(i, path) for i, path in enumerate(paths)),
                                        return_exceptions=True)
        for issue in outcomes:
            if isinstance(issue, Exception):
                raise issue

    for t, h in calendar():
        paths = [folder / f"{str(t)[:10]}-{h}-{name}.npy" for name in ("mean", "p90")]
        if not all(path.is_file() for path in paths):
            if offline:
                continue
            try:
                asyncio.run(pair_for_date(t, h, paths))
            except Exception as exc:
                if isinstance(exc, (ValueError, TypeError, AttributeError, KeyError)):
                    raise
                failures += 1
                print(t, h, 'Falha de leitura', type(exc).__name__, str(exc)[:280], flush=True)
                if failures >= 3 or '429' in str(exc) or 'SlowDown' in str(exc):
                    raise
                time.sleep(15)
                continue
            failures = 0
        records[t, h] = [checked(np.load(path, allow_pickle=False), len(y)) for path in paths]
        if not offline:
            export(output, sites, records)
            print(len(records), t, h, MAX_BYTES-budget[0], flush=True)
    if not records:
        raise ValueError("Nenhuma rodada completa")
    export(output, sites, records)


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    for flag in ("stations", "output", "cache"):
        cli.add_argument(f"--{flag}", type=Path, required=True)
    cli.add_argument("--offline", action="store_true")
    collect(**vars(cli.parse_args()))
