"""Recorte histórico fixo da NOAA. Download público opcional, fora da rotina de emissão."""
from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
from pathlib import Path
from time import sleep
import argparse
import xml.etree.ElementTree as ET

from . import goes_rain as abi, lightning as glm, sources as s
from .collect import atomic
from .science.archive import HOUR, utc

FIRST = utc('2026-12-19T18:00:00Z')
LOCK = utc('2026-12-20T05:00:00Z')
LAST = utc('2026-12-20T16:00:00Z')
CUT = utc('2026-12-20T20:44:20Z')
LEADS = (15, 30, 60, 120)
MIN = timedelta(minutes=1)
GLM_SLOTS = 6


def schedule():
    start = FIRST
    while start <= LAST:
        # Excluir a transição. Só entram alvos encerrados até o ajuste
        # ou horas para as quais todas as decisões sucedem ao ajuste.
        if start+HOUR <= LOCK or start-max(LEADS)*MIN >= LOCK:
            for lead in LEADS:
                yield start, lead, start-lead*MIN
        start += HOUR


def stamps(xml):
    return {entry.findtext('{*}Key'): utc(entry.findtext('{*}LastModified'))
            for entry in ET.fromstring(xml).findall('{*}Contents')}


def glm_keys(xml, cut):
    end = cut-MIN
    instants = {end-i*glm.STEP for i in range(1, GLM_SLOTS+1)}
    prefix = glm._prefix(min(instants))
    times = stamps(xml)
    keys = glm.catalog(xml, prefix, instants, cut)
    if set(keys) != instants or any(times[key] > cut for key in keys.values()):
        return {}
    return keys


def scan(xml, cut):
    prefix = abi._enterprise_prefix(cut-MIN)
    rows = abi._catalog(xml, prefix, cut)
    candidates = []
    for key, size in rows:
        match = abi.ENTERPRISE_KEY.fullmatch(Path(key).name)
        begin, end, made = map(abi._enterprise_time, match.groups())
        if (key == abi._enterprise_prefix(begin)+match.group()
                and begin < end <= made <= cut and cut-end <= abi.MAX_AGE
                and 480 <= (end-begin).total_seconds() <= 660 and 0 < size <= abi.MAX_FILE):
            candidates.append((begin, end, key, size))
    return max(candidates) if candidates else None


def slot(cut):
    return (cut-MIN).strftime('%Y%m%dT%H')


def capture(folder, existing=None):
    """25 catálogos de cada fonte no máximo. Nenhum arquivo externo é modificado."""
    folder.mkdir(parents=True, exist_ok=True)
    cuts = sorted({t for _, _, t in schedule()})
    def fetch(job):
        name, url, limit, cached = job
        path = folder/name
        if path.exists():
            return
        if cached and cached.is_file():
            raw = cached.read_bytes()
        else:
            for attempt in range(3):
                try:
                    raw = abi._fetch(url, limit)
                    break
                except OSError as err:
                    if attempt == 2 or getattr(err, 'code', None) in (401, 403, 429):
                        raise
                    sleep(1+attempt)
        if not 0 < len(raw) <= limit:
            raise ValueError(f'Tamanho inesperado em {name}')
        atomic(path, raw)

    catalogs = {}
    for t in cuts:
        hour = t-MIN
        key = slot(t)
        for name, base, prefix, limit in (
                ('abi', abi.ENTERPRISE_BASE, abi._enterprise_prefix(hour), abi.MAX_CATALOG),
                ('glm', glm.BASE, glm._prefix(hour), 1_000_000)):
            cache = existing/(key+'54')/'enterprise.xml' if name == 'abi' and existing else None
            catalogs[name, key] = (f'{key}.{name}.xml', base+'?list-type=2&prefix='+prefix, limit, cache)
    with ThreadPoolExecutor(max_workers=5) as pool:
        list(pool.map(fetch, catalogs.values()))
        tasks = {}
        for t in cuts:
            key = slot(t)
            files = glm_keys((folder/f'{key}.glm.xml').read_bytes(), t)
            for name in files.values():
                tasks[name] = (Path(name).name, glm.BASE+name, glm.MAX_FILE, None)
            image = scan((folder/f'{key}.abi.xml').read_bytes(), t)
            if image:
                name = image[2]
                cache = existing/(key+'54')/Path(name).name if existing else None
                tasks[name] = (Path(name).name, abi.ENTERPRISE_BASE+name, abi.MAX_FILE, cache)
        print(f'{len(tasks)} arquivos NOAA previstos', flush=True)
        list(pool.map(fetch, tasks.values()))


def remote_features(folder, cut, sites, manifest):
    """Recupera a última taxa no centro e o GLM completo de dois minutos."""
    import numpy as np

    def read(name, limit):
        path = folder/Path(name).name
        with path.open('rb') as f:
            payload = f.read(limit+1)
        if len(payload) > limit:
            raise ValueError('Insumo NOAA acima do limite')
        manifest[name] = s.digest(payload)
        return payload

    hour = slot(cut)
    image = scan(read(f'{hour}.abi.xml', abi.MAX_CATALOG), cut)
    rates = {}
    if image:
        end, grids = abi._decode(read(image[2], abi.MAX_FILE), image, sites)
        for point, grid in grids.items():
            center = float(grid[abi.SIZE//2, abi.SIZE//2])
            if np.isfinite(center) and 0 <= center <= 500:
                rates[point] = center
    keys = glm_keys(read(f'{hour}.glm.xml', 1_000_000), cut)
    counts = {}
    if keys:
        flashes = []
        for stamp, key in sorted(keys.items()):
            good, _, degraded = glm.parse(read(key, glm.MAX_FILE), key, stamp, min(keys))
            if degraded:
                break
            flashes.extend(good)
        else:
            for point, site in sites.items():
                if glm.in_bounds(site['latitude'], site['longitude']):
                    counts[point] = sum(abs(site['latitude']-y) < .19 and s.distance(site, y, x) <= 20
                                        for _, y, x in flashes)
    return rates, counts, s.iso(image[1]) if image else None


def surface_index(data, manifest):
    """Cortes de lote distintos para insumos, treino e verificação."""
    from collections import Counter
    from . import shadow
    from .science.archive import batches, load_observations

    counts = Counter()
    files, panels = batches(data, FIRST-7*HOUR, CUT, counts)
    inputs = files['inmet'] + [b for b in files['cemaden']
                               if panels[b[2]['panel_sha256']] == s.CEMADEN.name]
    inputs.sort()
    for _, path, info in inputs:
        manifest[str(path.relative_to(data))] = info['sha256']
    cache = {}

    def snapshot(cut):
        # Filtrar os lotes antes de resolver revisões. Um registro retirado
        # depois do corte não deve desaparecer da fotografia anterior.
        eligible = [b for b in inputs if b[0] < cut]
        key = len(eligible)
        if key not in cache:
            obs, _ = load_observations(eligible, FIRST-6*HOUR, cut, Counter(), False)
            result = {}
            for (point, source, end), record in obs.items():
                if point not in shadow.SITES or source != shadow.SITES[point]['network']:
                    continue
                mm = shadow.observation(obs, point, end)
                if mm is not None and record.observed == end and end <= record.known < cut:
                    result[point, end] = (mm, record.known)
            cache[key] = result
        return cache[key]
    return snapshot


def previous(snapshot, point, cut):
    """Última hora inteira com leitura conhecida e idade máxima de três horas."""
    hour = cut.replace(minute=0, second=0, microsecond=0)
    for age in range(4):
        end = hour-age*HOUR
        value = snapshot.get((point, end))
        if value and end <= value[1] < cut and cut-end <= 3*HOUR:
            return value[0], s.iso(end), s.iso(value[1])
    return None, None, None


def build_rows(folder, data):
    from . import shadow

    hashes, satellite = {}, {}
    lookup = surface_index(data, hashes)
    # Os alvos só são anexados depois que as entradas estão fixas.
    rows = []
    for start, lead, cut in schedule():
        if cut not in satellite:
            satellite[cut] = remote_features(folder, cut, shadow.SITES, hashes)
        rates, counts, scan_end = satellite[cut]
        prior = lookup(cut)
        for point in shadow.SITES:
            amount, observed, known = previous(prior, point, cut)
            rows.append(dict(point=point, start=s.iso(start), lead=lead, decision=s.iso(cut),
                             goes=rates.get(point), scan_end=scan_end,
                             flashes=counts.get(point), gauge=amount, gauge_end=observed,
                             gauge_known=known, split='train' if start+HOUR <= LOCK else 'test'))
    for row in rows:
        target_end = utc(row['start'])+HOUR
        cutoff = LOCK if row['split'] == 'train' else CUT
        label = lookup(cutoff).get((row['point'], target_end))
        row.update(mm=label[0] if label else None, label_known=s.iso(label[1]) if label else None)
    return rows, hashes


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--archive', type=Path, required=True)
    cli.add_argument('--reuse-goes', type=Path)
    args = cli.parse_args()
    capture(args.archive, args.reuse_goes)
