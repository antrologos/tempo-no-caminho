"""Comparação pré-especificada do WeatherNext 3 no Brasil. Apenas arquivos locais."""
import argparse
import json
from pathlib import Path

import numpy as np

from . import decision as d, diagnostics, extension, paired_alerts, study, wn_series


LOCK = Path(__file__).with_name("regional-frozen.json")
CANDIDATES = ("wn3", "mean")


def design(p, key):
    """National intercept and predictors plus partially pooled regional deviations."""
    region = p["region"]
    if region.dtype.kind not in "iu" or (region < 0).any() or (region >= len(study.REGIONS)).any():
        raise ValueError("Região inválida")
    group = np.eye(len(study.REGIONS))[region]*.5
    columns = d.FEATURES[key]
    x = d.matrix(p, columns)
    z = x[:, [1 + columns.index("wn3")]]
    return np.column_stack((x, group, z*group))


def predict(p, key, model):
    x = design(p, key)
    rain, heavy = [1/(1+np.exp(-x@model[k])) for k in ("rain", "conditional")]
    return dict(rain=rain, heavy=rain*heavy)


def fit(train, dev):
    baseline = json.loads(d.LOCK.read_text())
    if not d.reproduced(d.freeze(train, dev), baseline):
        raise ValueError("Os dados de treino não reproduzem a seleção anterior")
    national = d.probabilities(dev, baseline)
    out = dict(protocol_sha256=d.digest(LOCK.with_name("PROTOCOLO-06Z.md")),
               national_sha256=d.digest(d.LOCK), regions=list(study.REGIONS))
    wet = train["y"] >= .2
    for k in CANDIDATES:
        x = design(train, k)
        model = dict(rain=d.logistic(x, wet),
                     conditional=d.logistic(x[wet], train["y"][wet] >= 6))
        prob = predict(dev, k, model)
        ref = study.score(dev["y"] >= .2, national[k]["rain"], baseline[k]["cutoff"])
        cut = d.choose(dev["y"] >= .2, prob["rain"], ref)
        out[k] = dict(model, cutoff=cut, selection=study.score(dev["y"] >= .2, prob["rain"], cut))
    return out


def validate_schedule(plan, prior):
    ends = [int(t.astype(int))+h for t, h in plan]
    if (len(ends) != 44 or len(set(ends)) != len(ends) or len({t for t, _ in plan}) != 22
            or min(ends) < extension.JULY or max(ends) >= extension.END
            or set(ends).intersection(int(t.astype(int))+h for t, h in prior)):
        raise ValueError("Calendário de prova incompleto, repetido ou sobreposto")


def evaluate(root, train, locked):
    plan = list(wn_series.saturday_calendar())
    validate_schedule(plan, [*wn_series.calendar(), *wn_series.fresh_calendar()])
    p, n = d.panel(root, True, saturdays=True)
    national = json.loads(d.LOCK.read_text())
    old = d.probabilities(p, national)
    probs = {"old_gfs": d.references(train, p)["old_gfs"]}
    cuts = {"old_gfs": .3}
    for k in CANDIDATES:
        probs[k], cuts[k] = old[k], national[k]["cutoff"]
        probs[k+"_reg"], cuts[k+"_reg"] = predict(p, k, locked[k]), locked[k]["cutoff"]
    all_rows = np.ones(len(p["y"]), bool)
    if not all_rows.any():
        raise ValueError("Sem pares completos")

    def compare(a, b, common=None, event="rain"):
        return paired_alerts.evaluate(p["y"] >= d.EVENTS[event], probs[a][event], probs[b][event],
                                      p["init"], p["lead"], p["site"],
                                      cutoff=common or cuts[a], candidate_cutoff=common or cuts[b])

    def scores(mask, full=False):
        rows = {}
        for k, pr in probs.items():
            rows[k] = {"rain": study.score(p["y"][mask] >= .2, pr["rain"][mask], cuts[k])}
            if full:
                for label, event, cut in (("rain30", "rain", .30), ("heavy05", "heavy", .05),
                                          ("heavy30", "heavy", .30)):
                    rows[k][label] = study.score(p["y"][mask] >= d.EVENTS[event], pr[event][mask], cut)
        return rows

    _, origin, obs = study.load_gauges(root)
    # If a neighbouring hour lies outside the archive it remains missing.
    j = p["end"] - origin + 1
    pad = np.pad(obs, ((0, 0), (1, 1)), constant_values=np.nan)
    adjacent = np.column_stack([pad[p["site"], j-1], pad[p["site"], j+1]])
    errors = {k: diagnostics.breakdown(p["y"], v["rain"] >= cuts[k], adjacent)
              for k, v in probs.items()}
    primary = compare("wn3", "wn3_reg")
    return dict(cuts=cuts, planned=n, measured=extension.counts(p, all_rows),
                scores=scores(all_rows, True), primary=primary, both=d.both_improve(primary["delta"]),
                vs_combined=compare("mean", "wn3"), vs_combined_reg=compare("mean_reg", "wn3_reg"),
                combined_change=compare("mean", "mean_reg"), vs_gfs=compare("old_gfs", "wn3"),
                fixed=compare("wn3", "wn3_reg", .45), strong=compare("wn3", "wn3_reg", .05, "heavy"),
                groups={k: scores(m) for k, m in d.groups(p) if m.any()}, errors=errors,
                calibration={k: d.calibration(p["y"] >= .2, v["rain"]) for k,v in probs.items()},
                lock_sha256=d.digest(LOCK), sha256={name: d.digest(root/name) for name in
                    ("stations.csv", "gauges.npz", "bulk/expanded.npz", "x3/annual.npz",
                     "x3/weather.npz", "reserva/wn.npz", "reserva/gfs.npz")})


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("step", choices=("freeze", "test"))
    cli.add_argument("root", type=Path)
    cli.add_argument("output", type=Path)
    args = cli.parse_args()
    if args.output.resolve() in (LOCK.resolve(), d.LOCK.resolve()):
        cli.error("Preserve os arquivos de referência")
    train, dev = d.panel(args.root, False)
    model = fit(train, dev)
    if args.step == "freeze":
        d.write(args.output, model)
        return
    locked = json.loads(LOCK.read_text())
    if not d.reproduced(model, locked):
        raise ValueError("O ajuste é diferente do registrado antes da prova")
    d.write(args.output, evaluate(args.root, train, locked))


if __name__ == "__main__":
    main()
