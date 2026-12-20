"""Exploratory checks after opening the test. They never adjust the frozen rule."""
import numpy as np

from . import paired_alerts, study
from .sensitivity import exclude_suspect


def breakdown(y, alert, adjacent):
    wet = y >= .2
    false = alert & ~wet
    # Require measurements on both sides even where one neighbour is already wet.
    complete = np.isfinite(adjacent).all(axis=1)
    next_to_rain = (adjacent >= .2).any(axis=1)
    out = dict(false=int(false.sum()), known_both=int((false & complete).sum()),
               rain_one_hour_away=int((false & complete & next_to_rain).sum()))
    for key, mask in (("light", wet & (y < 1)), ("intermediate", (y >= 1) & (y < 6)),
                      ("strong", y >= 6), ("isolated", wet & complete & ~next_to_rain),
                      ("longer", wet & complete & next_to_rain)):
        out[key] = dict(events=int(mask.sum()), detected=int((mask & alert).sum()))
    return out


def run(root, p, probs, models):
    sites, origin, obs = study.load_gauges(root)
    i, j = p["site"], p["end"]-origin
    if (j <= 0).any() or (j >= obs.shape[1]-1).any():
        raise ValueError("Não há espaço para a vizinhança temporal")
    adjacent = np.column_stack([obs[i, j-1], obs[i, j+1]])
    best = models["winner"]
    cut = models[best]["cutoff"]
    risks = {k: probs[k]["rain"] for k in ("old_gfs", best, "wn3")}
    detail = {k: breakdown(p["y"], risk >= (.3 if k == "old_gfs" else models[k]["cutoff"]), adjacent)
              for k, risk in risks.items()}

    def compare(mask):
        r = paired_alerts.evaluate(p["y"][mask] >= .2, risks["old_gfs"][mask], risks[best][mask],
                                   p["init"][mask], p["lead"][mask], i[mask], candidate_cutoff=cut)
        return {k: r[k] for k in ("base", "combo", "delta")} if r else None

    clean, _ = exclude_suspect(origin, obs)
    tests = {"outside_south": compare(p["region"] != study.REGIONS.index("S")),
             "screened": compare(np.isfinite(clean[i, j]))}
    uf = np.array([s["uf"] for s in sites])[i]
    # All units to avoid singling out states according to performance.
    by_state = {}
    for state in np.unique(uf):
        m = uf == state
        by_state[str(state)] = {k: study.score(p["y"][m] >= .2, risks[k][m], t)
                                for k, t in (("old_gfs", .3), (best, cut))}
    return dict(errors=detail, checks=tests, states=by_state)
