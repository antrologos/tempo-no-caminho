"""Comparações pareadas de saídas completas. A unidade do risco é uma viagem simulada."""
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import datetime, timedelta
from functools import lru_cache
from random import Random

from . import route_eval as routes
from .science.archive import numeric, utc
from .science.metrics import ratio

START = utc("2026-12-21T00:00:00Z")
BLOCK = timedelta(days=14)
DRAWS = 4000
MIN_BLOCKS = 6
SEED = 20261221
CANDIDATES = ("equal", "gfs", "wn3", "combined")


@dataclass
class Journey:
    departure: datetime
    route: str
    region: str
    panel: str
    schedule: str
    observed: tuple
    forecasts: dict
    release: str = ""
    engine: str = ""
    fallback: bool = False


def _risk(counts):
    a, b, c, d = (counts[k] for k in ("hits", "false_alarms", "misses", "correct_negatives"))
    return dict(n=a+b+c+d, events=a+c, alerts=a+b, hits=a, false_alarms=b, misses=c, correct_negatives=d,
                hits_without_shared_stop=counts["different_stop"], detection=ratio(a, a+c),
                false_alarm_ratio=ratio(b, a+b), risk_without_alert=ratio(c, c+d),
                paired_stops=counts["stops"], stop_brier=ratio(counts["loss"], counts["stops"]))


def _score(counts, values, wet, limit):
    warned = tuple(p >= limit for p in values)
    alert, event = any(warned), any(wet)
    counts["stops"] += len(wet)
    counts["loss"] += sum((p-y)**2 for p, y in zip(values, wet, strict=True))
    if event and alert:
        counts["hits"] += 1
        counts["different_stop"] += not any(a and b for a, b in zip(warned, wet, strict=True))
    elif alert:
        counts["false_alarms"] += 1
    elif event:
        counts["misses"] += 1
    else:
        counts["correct_negatives"] += 1
    return alert


@lru_cache(maxsize=16)
def _draws(n):
    rng = Random(SEED)
    return tuple(rng.choices(range(n), k=n) for _ in range(DRAWS))


def _uncertainty(blocks):
    """Mesmos blocos para as duas regras e os dois erros. Razão das somas por réplica."""
    rows = [blocks[k] for k in sorted(blocks)]
    result = dict(blocks=len(rows), wet_blocks=sum(bool(r[1]) for r in rows),
                  dry_blocks=sum(r[0] > r[1] for r in rows), false_per_1000=None, misses_per_1000=None)
    if len(rows) < MIN_BLOCKS:
        return result
    false, misses = [], []
    for draw in _draws(len(rows)):
        n = f = m = 0
        for i in draw:
            size, _, df, dm = rows[i]
            n += size
            f += df
            m += dm
        false.append(1000*f/n)
        misses.append(1000*m/n)
    for name, support, values in (("false_per_1000", "dry_blocks", false),
                                  ("misses_per_1000", "wet_blocks", misses)):
        if result[support] >= 2:
            values.sort()
            k = DRAWS//80  # 1,25% em cada cauda
            result[name] = [values[k], values[-k-1]]
    return result


def _complete(values, n):
    if len(values) != n:
        raise ValueError("Quantidade de passagens inconsistente")
    return all(routes.probability(p) is not None for p in values)


def compare(trips, target, cuts, *, intervals=False):
    """Uma máscara própria por contraste e uma interseção de todos os métodos."""
    threshold = routes.EVENTS[target][1]
    path = Counter()
    coverage = Counter()
    changes = defaultdict(Counter)
    blocks = {k: defaultdict(lambda: [0, 0, 0, 0]) for k in CANDIDATES}
    paired = {k: (Counter(), Counter()) for k in CANDIDATES}
    common = {k: Counter() for k in cuts}
    for trip in trips:
        mm = trip.observed
        if not mm:
            raise ValueError("Viagem sem pontos")
        observed = all(numeric(v, 0) is not None and v <= 500 for v in mm)
        valid = {name: _complete(trip.forecasts[name], len(mm)) for name in cuts}
        coverage["observed"] += observed
        for name in cuts:
            coverage[name] += valid[name]
        if not (observed and valid["path"]):
            continue
        wet = tuple(v >= threshold for v in mm)
        event = any(wet)
        baseline = trip.forecasts["path"]
        _score(path, baseline, wet, cuts["path"])
        if all(valid.values()):
            for name, score in common.items():
                _score(score, trip.forecasts[name], wet, cuts[name])
        for name in CANDIDATES:
            if not valid[name]:
                continue
            a, b = paired[name]
            old = _score(a, baseline, wet, cuts["path"])
            new = _score(b, trip.forecasts[name], wet, cuts[name])
            if old != new:
                change = ("rescued" if new else "lost") if event else ("extra_false" if new else "avoided_false")
                changes[name][change] += 1
            if intervals:
                block = blocks[name][(trip.departure-START)//BLOCK]
                block[0] += 1
                block[1] += event
                block[2] += (new-old) * (not event)
                block[3] += (old-new) * event

    paired_scores = {}
    for name, (a, b) in paired.items():
        ref, candidate = _risk(a), _risk(b)
        n = ref["n"]
        delta = {k: candidate[k]-ref[k] for k in ("false_alarms", "misses")}
        paired_scores[name] = dict(
            n=n, coverage=ratio(n, len(trips)), reference=ref, candidate=candidate, delta=delta,
            changes={k: changes[name][k] for k in ("rescued", "lost", "extra_false", "avoided_false")},
            delta_per_1000={k: ratio(1000*v, n) for k, v in delta.items()},
            uncertainty=_uncertainty(blocks[name]) if intervals else None)
    return dict(scheduled=len(trips), observed=coverage["observed"],
                forecasts={k: coverage[k] for k in cuts}, path=_risk(path),
                paired=paired_scores, all_common={k: _risk(v) for k, v in common.items()})


def summarize(trips, target, cuts):
    groups = {dim: defaultdict(list) for dim in ("route", "region", "panel", "schedule", "engine", "release")}
    for trip in trips:
        for name, table in groups.items():
            table[getattr(trip, name) or "unknown"].append(trip)
    return dict(total=compare(trips, target, cuts, intervals=True),
                fallback=sum(t.fallback for t in trips),
                **{"by_"+key: {k: compare(v, target, cuts) for k, v in sorted(table.items())}
                   for key, table in groups.items()})
