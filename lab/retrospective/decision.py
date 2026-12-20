"""Separate probability calibration from decisions. Offline, see PROVA-12Z.md."""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np

from . import diagnostics, extension, paired_alerts, study, wn_annual, wn_series

FEATURES = {"gfs": ("rain", "near"), "wn3": ("wn3", "q90"),
            "mean": ("rain", "near", "wn3"), "joint": ("rain", "near", "wn3", "q90")}
LOCK = Path(__file__).with_name("frozen.json")
EVENTS = {"rain": .2, "heavy": 6.}


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, allow_nan=False, indent=2) + "\n")


def panel(root, fresh, *, saturdays=False):
    sites, origin, obs = study.load_gauges(root)
    if fresh:
        plan = list(wn_series.saturday_calendar() if saturdays else wn_series.fresh_calendar())
        folder = root/("reserva" if saturdays else "new")
        records = extension.series(folder/"wn.npz", sites, False, fresh=True, saturdays=saturdays)
        gfs_path = folder/"gfs.npz"
    else:
        plan = list(wn_annual.calendar()) + list(wn_series.calendar())
        records = {**extension.series(root/"x3/annual.npz", sites, True),
                   **extension.series(root/"x3/weather.npz", sites, False)}
        gfs_path = root/"bulk/expanded.npz"
    gfs = study.forecast(gfs_path, sites, "GFS")
    dates = gfs["init_time"].astype(int)
    if (str(gfs["snapshot_id"]) != "PZ7PP2KEKZEYXKE2QHE0"
            or not {int(t.astype(int)) for t, _ in plan} <= set(dates)
            or (fresh and len(dates) != 22)
            or len(records) != len(plan)):
        raise ValueError("Calendário incompleto ou versão divergente")
    # Keep only the forecast hours needed for the ±2 h predictor.
    for i, t in enumerate(dates):
        use = np.zeros(104, dtype=bool)
        for cycle, h in records:
            if cycle == t:
                use[h-3:h+2] = True
        gfs["rain_mm"][i, :, ~use] = np.nan
    p = extension.pairs(study.aligned(sites, origin, obs, gfs), records)
    if fresh:
        if (p["init"] < extension.JULY).any() or (p["end"] >= extension.END).any():
            raise ValueError("Período de prova inválido")
        return p, len(plan)*len(sites)
    train, dev = extension.masks(p)
    dev &= (~p["held"]) & (p["end"] < extension.JULY) & extension.early_screen(obs, origin)[p["site"]]
    if p["end"][train].max() >= p["init"][dev].min():
        raise ValueError("Treino e seleção não estão separados")
    return study.select(p, train), study.select(p, dev)


def matrix(p, columns):
    mm = np.column_stack([p[k] for k in columns]).astype(float)
    if not np.isfinite(mm).all() or (mm < 0).any():
        raise ValueError("Preditor de chuva inválido")
    return np.column_stack([np.ones(len(mm)), np.log1p(5*mm)])


def logistic(x, y):
    """Newton steps for penalised binomial likelihood. Never penalise the intercept."""
    if not 0 < y.sum() < len(y):
        raise ValueError("São necessários casos dos dois tipos")
    b = np.zeros(x.shape[1])
    b[0] = np.log(y.mean()/(1-y.mean()))
    penalty = np.eye(len(b))*10.
    penalty[0, 0] = 0.
    for _ in range(60):
        prob = 1/(1+np.exp(-x@b))
        step = np.linalg.solve(x.T @ ((prob*(1-prob))[:, None]*x) + penalty,
                               x.T @ (prob-y) + penalty@b)
        b -= step
        if np.max(np.abs(step)) < 1.e-10:
            return b.round(10).tolist()
    raise ValueError("Regressão sem convergência")


def probabilities(p, models):
    out = {}
    for key, columns in FEATURES.items():
        x = matrix(p, columns)
        wet, conditional = (1/(1+np.exp(-x@models[key][target]))
                            for target in ("rain", "conditional"))
        out[key] = {"rain": wet, "heavy": wet*conditional}
    out["pool"] = {k: (out["wn3"][k]+out["gfs"][k])/2 for k in EVENTS}
    return out


def references(train, p):
    out = {}
    for name, mode in (("old_gfs", False), ("old_joint", "wn3"), ("old_wn3", False)):
        a, b = train, p
        if name == "old_wn3":
            a, b = (dict(x, rain=x["wn3"], near=x["q90"]) for x in (a, b))
        mask = np.ones(len(a["y"]), bool)
        out[name] = {target: study.predict(b, study.fit(a, mask, level, mode), mode)
                     for target, level in EVENTS.items()}
    return out


def choose(y, risk, ref):
    if min(ref["false"], ref["misses"]) <= 0:
        raise ValueError("Referência insuficiente para escolher um corte")

    def rank(k):
        alert = risk >= k/100
        f = int((alert & ~y).sum()) / ref["false"]
        m = int((~alert & y).sum()) / ref["misses"]
        return max(f, m), f+m, -k
    return min(range(1, 101), key=rank)/100


def freeze(train, dev):
    if (train["held"].any() or dev["held"].any() or train["end"].max() >= study.FIT_END
            or dev["init"].min() < study.TEST_START or dev["end"].max() >= extension.JULY):
        raise ValueError("Treino ou seleção invadem a reserva espacial ou temporal")
    wet = train["y"] >= .2
    models = {}
    for key, columns in FEATURES.items():
        x = matrix(train, columns)
        models[key] = dict(rain=logistic(x, wet), conditional=logistic(x[wet], train["y"][wet] >= 6))
    base = references(train, dev)["old_gfs"]
    scores = {k: study.score(dev["y"] >= lvl, base[k]) for k, lvl in EVENTS.items()}
    for key, pr in probabilities(dev, models).items():
        cut = choose(dev["y"] >= .2, pr["rain"], scores["rain"])
        check = {k: study.score(dev["y"] >= lvl, pr[k], cut if k == "rain" else .3)
                 for k, lvl in EVENTS.items()}
        criterion = sum(check[k]["brier"]/scores[k]["brier"] for k in EVENTS)
        models.setdefault(key, {}).update(cutoff=cut, selection=check, criterion=round(criterion, 10))
    winner = min(models, key=lambda k: models[k]["criterion"])
    return dict(winner=winner, protocol_sha256=digest(LOCK.with_name("PROVA-12Z.md")),
                training=extension.counts(train, np.ones(len(wet), bool)), baseline=scores, **models)


def both_improve(delta):
    ci = delta["ci"]
    return bool(ci and ci["false_per_1000"][1] < 0 and ci["misses_per_1000"][1] < 0)


def calibration(y, risk):
    bins = [0, .01, .05, .1, .2, .3, .4, .5, .6, .8, 1.]
    idx = np.searchsorted(bins[1:-1], risk, side="right")
    rows = []
    for j in np.unique(idx):
        m = idx == j
        rows.append(dict(start=bins[j], end=bins[j+1], n=int(m.sum()),
                         forecast=float(risk[m].mean()), observed=float(y[m].mean())))
    return rows


def groups(p):
    yield "held", p["held"]
    yield "known_area", ~p["held"]
    yield "since_release", p["init"] >= extension.RELEASE
    yield "before_release", p["init"] < extension.RELEASE
    for r, name in enumerate(study.REGIONS):
        yield name, p["region"] == r
    for h in np.unique(p["lead"]):
        yield f"+{h}", p["lead"] == h
    for k in range(4):
        yield f"solar_{k*6:02}", p["hour"]//6 == k


def evaluate(p, models, probs):
    key = models["winner"]
    chosen = models[key]["cutoff"]
    all_rows = np.ones(len(p["y"]), bool)

    def compare(ref="old_gfs", base_cut=.3, target="rain"):
        return paired_alerts.evaluate(p["y"] >= EVENTS[target], probs[ref][target],
                                      probs[key][target], p["init"], p["lead"],
                                      p["site"], cutoff=base_cut,
                                      candidate_cutoff=chosen if target == "rain" else base_cut)

    def scores(sel):
        out = {}
        for k, pr in probs.items():
            cut = models[k]["cutoff"] if k in FEATURES or k == "pool" else (.42 if k == "old_joint" else .3)
            out[k] = {"cutoff": cut}
            for metric, event, threshold in (("fixed", "rain", .3), ("tuned", "rain", cut),
                                             ("storm05", "heavy", .05), ("storm30", "heavy", .3)):
                out[k][metric] = study.score(p["y"][sel] >= EVENTS[event], pr[event][sel], threshold)
        return out

    primary = compare()
    if not primary:
        raise ValueError("Sem observações pareadas")
    detail = {}
    for name, use in groups(p):
        if not use.any():
            continue
        row = scores(use)
        detail[name] = {k: {m: row[k][m] for m in ("tuned", "storm05")}
                        for k in ("old_gfs", "wn3", key)}
    return dict(pairs=extension.counts(p, all_rows), winner=key, cutoff=chosen, primary=primary,
                simultaneous=both_improve(primary["delta"]), scores=scores(all_rows),
                vs_joint42=compare("old_joint", .42), vs_wn3=compare("wn3", models["wn3"]["cutoff"]),
                heavy05=compare(base_cut=.05, target="heavy"), groups=detail,
                calibration={k: {t: calibration(p["y"] >= v, probs[k][t]) for t, v in EVENTS.items()}
                             for k in ("old_gfs", "wn3", key)})


def reproduced(a, b):
    """Ignore floating-point reduction noise in Brier scores, never in coefficients."""
    if isinstance(b, dict):
        return a.keys() == b.keys() and all(
            (abs(a[k]-v) < 1.e-12 if k == "brier" else reproduced(a[k], v)) for k, v in b.items())
    return a == b


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("step", choices=("freeze", "test"))
    ap.add_argument("root", type=Path)
    ap.add_argument("output", type=Path)
    args = ap.parse_args()
    if args.output.resolve() == LOCK.resolve():
        ap.error("Conserve a versão de referência. Escolha outro arquivo de saída.")
    train, dev = panel(args.root, False)
    model = freeze(train, dev)
    if args.step == "freeze":
        write(args.output, model)
        return
    frozen = json.loads(LOCK.read_text())
    if not reproduced(model, frozen):
        raise ValueError("A seleção reproduzida não coincide com a registrada")
    model = frozen
    p, possible = panel(args.root, True)
    probs = {**references(train, p), **probabilities(p, model)}
    report = evaluate(p, model, probs)
    report["exploratory"] = diagnostics.run(args.root, p, probs, model)
    paths = ["stations.csv", "gauges.npz", "x3/annual.npz", "x3/weather.npz", "bulk/expanded.npz",
             "new/gfs.npz", "new/wn.npz"]
    report.update(planned=possible, sha256={k: digest(args.root/k) for k in paths},
                  lock_sha256=digest(LOCK))
    write(args.output, report)


if __name__ == "__main__":
    main()
