"""Reprodução fixa, sem publicar previsões, para a mudança do produto NOAA em 2026."""
import argparse
from collections import Counter
import json
from pathlib import Path

from . import goes_rain as g, near_term, shadow
from .collect import atomic, HOUR
from .science.archive import utc

FIRST = utc("2026-12-19T16:00:00Z")
CUT = utc("2026-12-20T17:13:22Z")


def replay_hour(directory, start, capture):
    # O último trio pode terminar em hh:49. Exigir publicação antes de hh:54.
    before = start - HOUR/10
    prefix = g._enterprise_prefix(before)
    path = directory / before.strftime("%Y%m%dT%H%M")

    def get(name, key, limit):
        file = path/name
        if capture and not file.exists():
            value = g._fetch(g.ENTERPRISE_BASE + key, limit)
            if len(value) > limit:
                raise ValueError('Arquivo NOAA excede o orçamento')
            atomic(file, value)
        with file.open("rb") as f:
            return f.read(limit+1)

    raw = get('enterprise.xml', '?list-type=2&prefix='+prefix, g.MAX_CATALOG)
    entries = g._catalog(raw, prefix, before)
    frames = g._read(entries, before, shadow.SITES, lambda key: get(Path(key).name, key, g.MAX_FILE))
    return near_term.motion(frames, before, start)[1]


def score(rows, threshold, field):
    measured = hits = false = extra = wrong = base_hits = base_false = 0
    for obs, prediction, app in rows:
        wet = obs >= threshold
        alarm = prediction >= threshold
        sign = app[field] >= .30
        measured += wet
        hits += alarm and wet
        false += alarm and not wet
        base_hits += sign and wet
        base_false += sign and not wet
        extra += alarm and wet and not sign
        wrong += alarm and not wet and not sign
    return dict(pairs=len(rows), measured=measured, satellite_hits=hits, satellite_false=false,
                original_hits=base_hits, original_false=base_false, new_hits=extra, new_false=wrong,
                still_missed=measured-base_hits-extra)


def check(data, directory, capture=False):
    files, panels, obs, counts = shadow.records(data, FIRST, CUT)
    original = {(row['point'], end): row['app'] for _, row, end, _ in shadow.ex.selected(
        files, panels, data.parent/'benchmarks', shadow.SITES, FIRST, CUT, counts)}
    common, motion = [], []
    available = Counter()
    for i in range(25):
        start = FIRST + i*HOUR
        for point, result in replay_hour(directory, start, capture).items():
            available[result['status']] += 1
            base = result['persistence_mm']
            pred = result['mm'] if result['mm'] is not None else base
            end = start+HOUR
            observed = shadow.observation(obs, point, end)
            app = original.get((point, end), {})
            if None in (pred, observed, app.get('pop'), app.get('p6')):
                continue
            common.append((observed, pred, app))
            if result['mm'] is not None and base is not None:
                motion.append((observed, pred, base))
    return dict(status=available, rain=score(common, .2, 'pop'), heavy=score(common, 6, 'p6'),
                motion_pairs=len(motion), mae_mm={
                    method: sum(abs(row[0]-row[i]) for row in motion)/len(motion) if motion else None
                    for i, method in ((1, 'motion'), (2, 'persistence'))})


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--data', type=Path, required=True)
    parser.add_argument('--archive', type=Path, required=True)
    parser.add_argument('--capture', action='store_true', help='Baixar 25 catálogos e até 75 imagens da NOAA')
    args = parser.parse_args()
    print(json.dumps(check(args.data, args.archive, args.capture), indent=2, allow_nan=False))
