"""Reconstituição local da primeira hora em dois períodos distintos de dezembro."""
import argparse
import hashlib
from pathlib import Path

from . import goes_rain, pulse, shadow
from .collect import HOUR, atomic, encode
from .goes_check import CUT, FIRST
from .science.archive import utc
from .short_storm_reference import MARGIN
from .short_storm_replay import local_frames

EARLY = utc("2026-12-18T00:00:00Z")


def simulate(folder, first, cycles):
    digest = hashlib.sha256()
    issued = {}
    for i in range(cycles):
        start = first + i*HOUR
        decision = start - MARGIN
        frames = local_frames(folder, decision, digest)
        issued[start] = pulse.issue(frames, shadow.SITES, decision)["rows"]
    return issued, digest.hexdigest()


def verify(simulation, obs):
    issued, digest = simulation
    scores = pulse.window()
    isolated = []
    for start, rows in issued.items():
        for point, row in rows.items():
            previous, observed, following = (shadow.observation(obs, point, start+i*HOUR)
                                             for i in range(3))
            pulse.add(scores, row, previous, observed, following)
            if (None not in (previous, observed, following)
                    and max(previous, following) < pulse.LEVELS["rain"] <= observed):
                isolated.append(dict(start=start.isoformat(), point=point, mm=observed, signal=row))
    return dict(first=min(issued).isoformat(), cycles=len(issued), archive_sha256=digest,
                scores=scores, isolated=isolated)


def replay(data, archive, early_archive):
    # Os dois blocos ficam prontos antes da primeira leitura dos pluviômetros.
    original = simulate(archive, FIRST, 25)
    early = simulate(early_archive, EARLY, 24)
    obs = shadow.records(data, EARLY, CUT)[2]
    if not obs:
        raise ValueError("Acervo de medições ausente")
    return dict(model=pulse.MODEL, status="retrospective", publish_allowed=False,
                cutoff=CUT.isoformat(), product=goes_rain.PRODUCT, sites=len(shadow.SITES),
                original=verify(original, obs), early=verify(early, obs))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--data", type=Path, required=True)
    cli.add_argument("--archive", type=Path, required=True)
    cli.add_argument("--early-archive", type=Path, required=True)
    cli.add_argument("--output", type=Path)
    args = cli.parse_args()
    result = replay(args.data, args.archive, args.early_archive)
    if args.output:
        atomic(args.output, encode(result))
    for period in ("original", "early"):
        block = result[period]
        print(block["first"])
        print("\n".join(pulse.markdown(block["scores"])))
