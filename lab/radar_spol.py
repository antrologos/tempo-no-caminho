"""Ponte Nova (SP), Harvard Dataverse V2. Extrapolação retrospectiva de ecos em dBZ."""
import argparse
from collections import defaultdict
from datetime import datetime, timedelta
from hashlib import sha256
import json
from pathlib import Path

DOI = '10.7910/DVN/ZADDNQ'
# Arquivo original de datas (CSV), depois matriz de refletividade (NPY).
FILES = {
    2015: ((4104978, 'cdbb81319c15d9564b59edc5457f2531059519c9acfb4a5711396707ed4aea15'),
           (4104976, '30e946cece58dc800fea5ad620762ec86104dab973d3eab207703aed17f29a3e')),
    2016: ((4104971, 'feac74710b9fb041f403ebd4fd68ea846c87664badc1cfe300e279e6408cc3fa'),
           (4104977, '58cfa32e660538143a21d2c6f4b5a7f67f20eef881d8e635ad90ed972bde8f58')),
    2017: ((4104970, '6638dd53193a2abccd223b912a511729bdcea258811cf3e87abf161ee438a7ce'),
           (4104973, '6d9640e5396790d500b159b401e1bdf44d9cd860c41717d6fa0cfb398c26474c')),
    2018: ((4104974, '6621ac36aab1a5763a143c9bc84931b690b2d6b6ef39d54c66b4fc9719f2107e'),
           (4104972, '60931037c68e426117fcd39a591949bef7a86d7a87b5e8e585cb4e5a7eafa9b5')),
    2019: ((4104975, '7c460b58db0804543f466a79716425fb960dca1467cc191692f1df2aa06c0b66'),
           (4104979, 'a0a781990fcd65f44c46f1be1990b012bdafe6b9a7ff086c58d0cf378d4c4ca4')),
}
STEP = timedelta(minutes=15)
RADIUS = 4
MARGIN = 2 * RADIUS
TRACK_DBZ, VERIFY_DBZ = 20, 35


def _checked(path, expected):
    digest = sha256()
    with path.open('rb') as f:
        for block in iter(lambda: f.read(1024**2), b''):
            digest.update(block)
    if digest.hexdigest() != expected:
        raise ValueError(f'SHA-256 divergente para {path.name}')


def _timestamps(lines, year):
    stamps = []
    for i, line in enumerate(lines):
        index, stamp = line.strip().split(',')
        t = datetime.strptime(stamp, '%Y-%m-%d_%H%M')
        if str(i) != index or t.year != year or (i and t <= stamps[-1]):
            raise ValueError('Índice ou ordem temporal incompatível')
        stamps.append(t)
    return stamps


def _motion(before, after):
    """Uma translação por par de máscaras, sem consultar o alvo futuro."""
    import numpy as np
    r = RADIUS
    target = after[:, r:-r, r:-r]
    support = target.sum(axis=(1, 2))
    best = np.zeros(len(target))
    shift = np.zeros((len(target), 2), dtype=int)
    # Empates favorecem o menor deslocamento. Sinal escasso mantém persistência.
    offsets = sorted((i*i+j*j, i, j) for i in range(-r, r+1) for j in range(-r, r+1)
                     if i*i+j*j <= r*r)
    for _, dy, dx in offsets:
        patch = before[:, r-dy:40-r-dy, r-dx:40-r-dx]
        hit = (target & patch).sum(axis=(1, 2))
        union = support + patch.sum(axis=(1, 2)) - hit
        iou = hit / np.maximum(1, union)
        better = (support >= 8) & (iou > best)
        shift[better] = dy, dx
        best[better] = iou[better]
    return shift


def _counts(pred, obs):
    """Contingência por quadro e por método. Colunas acerto, falso alarme e omissão."""
    import numpy as np
    hit = (pred & obs).sum(axis=(1, 2))
    return np.column_stack((hit, pred.sum(axis=(1, 2))-hit, obs.sum(axis=(1, 2))-hit))


def _scores(total):
    h, f, m = map(int, total)
    return dict(hits=h, false_alarms=f, misses=m,
                csi=round(h/(h+f+m), 6) if h+f+m else None)


def _summary(daily):
    import numpy as np
    if not daily:
        return None
    counts = np.stack(list(daily.values()))
    motion, persistence = map(_scores, counts.sum(axis=0))
    # Reamostragem pareada por dia nominal do quadro verificado.
    rng = np.random.default_rng(20261220)
    idx = rng.integers(len(counts), size=(2000, len(counts)))
    resampled = counts[idx].sum(axis=1)
    totals = resampled.sum(axis=2)
    ok = (totals > 0).all(axis=1)
    csi = resampled[ok, :, 0] / totals[ok]
    ci = None
    if ok.all() and len(daily) >= 30:
        ci = np.quantile(csi[:, 0]-csi[:, 1], [.025, .975]).round(6).tolist()
    return dict(days=len(daily), motion=motion, persistence=persistence,
                delta_csi_day_bootstrap_95=ci)


def verify(stamps, grid):
    """Só sequências contíguas válidas, sem interpolação nem ajuste no alvo."""
    import numpy as np
    if grid.shape != (len(stamps), 40, 40) or grid.dtype.kind != 'f' or len(stamps) < 3:
        raise ValueError('Matriz incompatível com o índice')
    bad = (~np.isfinite(grid) | (grid < 0) | (grid > 1)).sum(axis=(1, 2))
    cadence = np.array([b-a == STEP for a, b in zip(stamps, stamps[1:])])
    tracking, strong = grid >= TRACK_DBZ / 60, grid >= VERIFY_DBZ / 60
    result = dict(scans=len(grid), first_nominal=stamps[0].isoformat(),
                  last_nominal=stamps[-1].isoformat(), invalid_pixels=int(bad.sum()),
                  invalid_scans=int((bad > 0).sum()), pairs_15min=int(cadence.sum()))
    m = MARGIN
    y, x = np.mgrid[m:40-m, m:40-m]
    shifts = np.zeros((len(stamps), 2), dtype=int)
    for lead in (1, 2):
        n = len(stamps)-1-lead
        regular = np.logical_and.reduce([cadence[j:j+n] for j in range(lead+1)])
        clean = np.logical_and.reduce([bad[j:j+n] == 0 for j in range(lead+2)])
        candidates = np.flatnonzero(regular & clean)
        daily = defaultdict(lambda: np.zeros((2, 3), dtype=np.int64))
        shifted = 0
        for start in range(0, len(candidates), 256):
            i = candidates[start:start+256]
            # Todo quarteto elegível começa com uma trinca elegível.
            if lead == 1:
                shifts[i] = _motion(tracking[i], tracking[i+1])
            dy, dx = shifts[i].T * lead
            shifted += int(np.count_nonzero((dy != 0) | (dx != 0)))
            current = strong[i+1]
            future = strong[i+1+lead, m:-m, m:-m]
            pred = current[np.arange(len(i))[:, None, None],
                           y-dy[:, None, None], x-dx[:, None, None]]
            baseline = current[:, m:-m, m:-m]
            for k, a, b in zip(i+1+lead, _counts(pred, future), _counts(baseline, future)):
                daily[stamps[k].date()] += np.stack((a, b))
        result[f'lead_{15*lead}min'] = dict(regular=int(regular.sum()), evaluated=len(candidates),
                                           translated=shifted, scores=_summary(daily))
    return result


def combine(years):
    """CSI pela soma das tabelas de contingência. Cada pixel-tempo tem peso igual."""
    total = {key: sum(row[key] for row in years.values())
             for key in ('scans', 'invalid_scans', 'invalid_pixels', 'pairs_15min')}
    for lead in ('lead_15min', 'lead_30min'):
        parts = [row[lead] for row in years.values()]
        combined = {key: sum(part[key] for part in parts)
                    for key in ('regular', 'evaluated', 'translated')}
        for method in ('motion', 'persistence'):
            combined[method] = _scores(
                sum(part['scores'][method][field] for part in parts if part['scores'])
                for field in ('hits', 'false_alarms', 'misses'))
        total[lead] = combined
    return total


def replay(root, years):
    import numpy as np
    out = dict(doi=DOI, version=2, usable_rate=False, tracking_dbz=TRACK_DBZ,
               verification_dbz=VERIFY_DBZ, interior_side=40-2*MARGIN, years={})
    for year in years:
        csv, npy = (Path(root)/f'{year}.{suffix}' for suffix in ('csv', 'npy'))
        for path, (_, digest) in zip((csv, npy), FILES[year]):
            _checked(path, digest)
        stamps = _timestamps(csv.read_text(encoding='ascii').splitlines(), year)
        out['years'][str(year)] = verify(stamps, np.load(npy, mmap_mode='r', allow_pickle=False))
    out['combined'] = combine(out['years'])
    return out


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('directory', type=Path)
    cli.add_argument('--years', type=int, choices=FILES, nargs='+', default=list(FILES))
    args = cli.parse_args()
    print(json.dumps(replay(args.directory, args.years), indent=2, allow_nan=False))
