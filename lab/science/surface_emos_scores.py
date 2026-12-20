"""Controles fixos e placares separados de centro, distribuição e extremos."""
from collections import Counter
from statistics import NormalDist

import numpy as np

from .archive import HOUR
from .surface import CUTS, FIELDS
from .surface_emos_math import bounds, cdf, gaussian, predict


EVENTS = {
    "temperature_c": (35,),
    "dew_point_c": (24,),
    "relative_humidity_pct": (30,),
    "wind_speed_kmh": (35,),
    "gust_kmh": CUTS,
}
ALERT = .30
MIN_SAMPLE = dict(days=14, pairs=1500, stations=20, availability=.60, events=30, non_events=30, event_days=7)
Z90 = NormalDist().inv_cdf(.90)


def normal(field, y, mu, sd):
    """A normal não ajustada admite desvio zero, tratado como massa pontual."""
    limits = bounds(field)
    def clip(x):
        return x if limits == (None, None) else np.clip(x, *limits)
    positive = sd > 0
    score = np.abs(clip(mu) - y)
    score[positive] = gaussian(y[positive], mu[positive], sd[positive], limits)[0]
    return score, clip(mu - Z90*sd), clip(mu + Z90*sd), clip(mu)


def distribution(y, score, low, high):
    width = high - low
    covered = (low <= y) & (y <= high)
    # Escore para o intervalo central de 80%. Cada falha custa 10 vezes o excesso.
    penalty = 10 * (np.maximum(low-y, 0.) + np.maximum(y-high, 0.))
    return dict(crps=float(score.mean()), coverage=float(covered.mean()), covered=int(covered.sum()),
                width=float(width.mean()), interval_score=float((width+penalty).mean()),
                below=int((y < low).sum()), above=int((y > high).sum()))


def exceed(mu, sd, cut, sign):
    # Limiares fixos interiores ao suporte. Censura não altera a probabilidade.
    positive = sd > 0
    p = (sign*(mu-cut) >= 0).astype(float)
    p[positive] = cdf(sign*(mu[positive]-cut)/sd[positive])
    return p


def table(y, p, probabilistic):
    alarm = p >= ALERT
    hits = int((alarm & y).sum())
    false = int((alarm & ~y).sum())
    missed = int((~alarm & y).sum())
    return dict(hits=hits, misses=missed, false_alarms=false, correct_negatives=int((~alarm & ~y).sum()),
                miss_rate=missed/(hits+missed) if hits+missed else None,
                false_alarm_ratio=false/(hits+false) if hits+false else None,
                brier=float(np.mean((p-y)**2)) if probabilistic else None)


def extremes(field, y, members, central, normals, days, closed, limitations):
    out = {}
    sign = -1 if field == "relative_humidity_pct" else 1
    for cut in EVENTS[field]:
        yes = sign*(y-cut) >= 0
        controls = {k: table(yes, sign*(central[k]-cut) >= 0, False)
                    for k in ("best_match", "median", "envelope")}
        controls["raw"] = table(yes, (sign*(members-cut) >= 0).mean(axis=1), True)
        for name, (mu, sd) in normals.items():
            controls[name] = table(yes, exceed(mu, sd, cut, sign), True)
        events = int((yes & closed).sum())
        quiet = int((~yes & closed).sum())
        active_days = len(set(days[yes & closed]))
        gaps = limitations.copy()
        if (events < MIN_SAMPLE["events"] or quiet < MIN_SAMPLE["non_events"]
                or active_days < MIN_SAMPLE["event_days"]):
            gaps.append("few_extremes_or_non_events")
        out[("≤" if sign < 0 else "≥")+str(cut)] = dict(
            positives=int(yes.sum()), closed_positives=events, closed_positive_days=active_days,
            probability_threshold=ALERT, limitations=gaps, controls=controls)
    return out


def typical(x, y):
    err = x-y
    return dict(mae=float(np.abs(err).mean()), bias=float(err.mean()), rmse=float(np.sqrt(np.mean(err**2))))


def summarize(field, groups, inventory):
    if not groups:
        return dict(n=0, limitations=["no_evaluable_fold"])
    rows, days, closed, params = [], [], [], []
    for cut, final, batch, theta in groups:
        rows.extend(batch)
        days.extend([cut]*len(batch))
        closed.extend([final]*len(batch))
        params.append(predict(np.array([r.xs for r in batch], dtype=float), theta))
    days, closed = np.array(days), np.array(closed, dtype=bool)
    x = np.array([r.xs for r in rows], dtype=float)
    y = np.array([r.y for r in rows], dtype=float)
    members = x[:, :4]
    raw = (np.abs(members - y[:, None]).mean(axis=1) -
           .5*np.abs(members[:, :, None] - members[:, None, :]).mean(axis=(1, 2)))
    central = dict(median=np.median(members, axis=1), best_match=x[:, 4],
                   envelope=(members.min(axis=1) if field == "relative_humidity_pct" else members.max(axis=1)))
    curves = dict(raw=distribution(y, raw, members.min(axis=1), members.max(axis=1)))
    normals = dict(normal_unfit=(members.mean(axis=1), members.std(axis=1, ddof=1)),
                   emos=tuple(np.concatenate(v) for v in zip(*params)))
    scores = {"raw": raw}
    for name, (mu, sd) in normals.items():
        score, low, high, center = normal(field, y, mu, sd)
        curves[name] = distribution(y, score, low, high)
        central[name] = center
        scores[name] = score

    gaps = []
    n_closed = int(closed.sum())
    full_days = sorted(set(days[closed]))
    station_count = len({r.point for r, done in zip(rows, closed) if done})
    if (len(full_days) < MIN_SAMPLE["days"] or n_closed < MIN_SAMPLE["pairs"]
            or station_count < MIN_SAMPLE["stations"]):
        gaps.append("few_closed_days_pairs_or_sites")
    if inventory["opportunities"] and len(rows)/inventory["opportunities"] < MIN_SAMPLE["availability"]:
        gaps.append("low_availability")
    if inventory["paired"] > len(rows):
        gaps.append("unfitted_opportunities")
    if not closed.all():
        gaps.append("includes_open_day")
    lead = [(r.end - FIELDS[field][1] - r.decision)/HOUR for r in rows]

    def compact(mask):
        if not mask.any():
            return dict(n=0)
        return dict(n=int(mask.sum()), crps={k: float(v[mask].mean()) for k, v in scores.items()},
                    mae={k: float(np.abs(v[mask]-y[mask]).mean()) for k, v in central.items()})

    def sections(keys):
        keys = np.array(keys)
        return {str(k): compact(keys == k) for k in np.unique(keys)}

    def contrast(control):
        delta = scores["emos"] - scores[control]
        left = [float(delta[closed & (days != d)].mean()) for d in full_days] if len(full_days) > 1 else []
        return dict(mean=float(delta.mean()), leave_one_closed_day_out=[min(left), max(left)] if left else None)

    hours = Counter(r.end for r in rows)
    return dict(n=len(rows), closed_days=len(full_days), closed_pairs=n_closed, limitations=gaps,
                stations=len({r.point for r in rows}), hours=len(hours), decisions=len({r.decision for r in rows}),
                lead_h=[min(lead), max(lead)], best_equals_ifs=int((members[:, 0] == x[:, 4]).sum()),
                typical={k: typical(v, y) for k, v in central.items()}, distribution=curves,
                delta_crps={k: contrast(k) for k in ("raw", "normal_unfit")},
                extremes=extremes(field, y, members, central, normals, days, closed, gaps),
                closed_only=compact(closed), hours_at_least_40_sites=compact(np.array([hours[r.end] >= 40 for r in rows])),
                by_region=sections([r.region for r in rows]), by_cut=sections(days),
                by_lead=sections(["0-6h" if h < 6 else "6-24h" if h < 24 else "24h+" for h in lead]))
