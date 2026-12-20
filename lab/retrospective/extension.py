"""Teste retrospectivo pareado do WeatherNext 3 com o GFS. Sem rede."""
from __future__ import annotations

import argparse
import hashlib
from pathlib import Path

import numpy as np

from ..collect import atomic, encode
from . import paired_alerts, study, wn3, wn_annual, wn_series
from .sensitivity import exclude_suspect
from .gauges import ZERO_HOURS

JULY = int(np.datetime64("2026-07-01T00", "h").astype(int))
RELEASE = int(np.datetime64("2026-09-01T00", "h").astype(int))
END = int(wn_series.CUTOFF.astype(int))
CUTS = {.2: (.1, .2, .3, .4, .5), 6.: (.01, .02, .05, .1, .3)}


def series(path, sites, archive, *, fresh=False, saturdays=False):
    """Accept repeated initialisations only for distinct, scheduled lead times."""
    source = wn_annual.ARCHIVE if archive else wn_series.SNAPSHOT
    plan = set(wn_annual.calendar() if archive else wn_series.calendar())
    if fresh:
        plan = set(wn_series.saturday_calendar() if saturdays else wn_series.fresh_calendar())
    with np.load(path, allow_pickle=False) as f:
        times, leads = f["init_time"], f["lead_hour"]
        y, x = wn3.grid(*(np.array([float(s[k]) for s in sites]) for k in ("lat", "lon")))
        if (str(f["model"]) != "WeatherNext 3" or str(f["snapshot_id"]) != source
                or f["station"].tolist() != [s["station"] for s in sites]
                or times.ndim != 1 or not len(times) or leads.shape != times.shape
                or leads.dtype.kind not in "iu" or times.dtype != np.dtype("datetime64[h]")
                or int(f["duration_h"]) != 1 or not np.array_equal(f["grid_lat"], (y-900)/10)
                or not np.array_equal(f["grid_lon"], ((x+1800) % 3600-1800)/10)):
            raise ValueError("Painel, versão ou eixo do WeatherNext 3 divergente")
        keys = list(zip(times, leads))
        if len(set(keys)) != len(keys) or not set(keys) <= plan:
            raise ValueError("Ciclo e prazo duplicados ou fora do calendário")
        means, upper = f["rain_mm"], f["p90_mm"]
        if means.shape != (len(keys), len(sites)) or upper.shape != means.shape:
            raise ValueError("Forma incompatível dos mapas")
        return {(int(t.astype(int)), int(h)): (wn_series.checked(m, len(sites)),
                                              wn_series.checked(u, len(sites)))
                for (t, h), m, u in zip(keys, means, upper)}


def pairs(p, records):
    """Match exact UTC init, lead, site, ending hour. No imputation."""
    code = (p["end"].astype(np.int64) - p["lead"]) * 128 + p["lead"]
    keys = sorted(records)
    codes = np.array([t * 128 + h for t, h in keys], dtype=np.int64)
    mask = np.isin(code, codes)
    out = study.select(p, mask)
    rows = np.searchsorted(codes, code[mask])
    arr = np.stack([records[k] for k in keys])
    for i, field in enumerate(("wn3", "q90")):
        out[field] = arr[rows, i, out["site"]]
    out["init"] = out["end"] - out["lead"]
    valid = np.isfinite(out["wn3"]) & np.isfinite(out["q90"]) & np.isfinite(out["near"])
    return study.select(out, valid)


def masks(p):
    train = (~p["held"]) & (p["end"] < study.FIT_END)
    test = (p["init"] >= study.TEST_START) & (p["end"] < END)
    return train, test


def predictions(p, train, test, level):
    if not train.any() or not test.any() or np.max(p["end"][train]) >= np.min(p["init"][test]):
        raise ValueError("O treino precisa encerrar antes da primeira rodada de prova")
    if np.isin(p["site"][train], p["site"][p["held"]]).any():
        raise ValueError("Estação reservada no treino")
    out = {}
    for key, features, mode in (
            ("gfs", p, False),
            ("combo", p, "wn3"),
            ("wn3", dict(p, rain=p["wn3"], near=p["q90"]), False)):
        model = study.fit(features, train, level, mode)
        out[key] = study.predict(study.select(features, test), model, mode)
    return out


def matched_cutoff(base, combo):
    """Choose a single threshold using only early scores, never the measured weather."""
    if not len(base) or len(base) != len(combo):
        raise ValueError("Faltam previsões anteriores para ajustar a frequência")
    target = int((base >= study.ALARM).sum())
    # Search in whole percentage points. Ties favour the original rule, then the higher cutoff.
    options = np.arange(1, 101) / 100
    volume = len(combo) - np.searchsorted(np.sort(combo), options, side="left")
    order = np.lexsort((-options, np.abs(np.arange(1, 101)-30), np.abs(volume-target)))
    best = int(order[0])
    return dict(cutoff=float(options[best]), n=len(base), base_alerts=target,
                combo_alerts=int(volume[best]))


def statistics(p, level, pred, mask, reference="gfs", cutoff=study.ALARM, intervals=True,
               candidate_cutoff=None):
    report = paired_alerts.evaluate(p["y"][mask] >= level, pred[reference][mask],
                                    pred["combo"][mask], p["init"][mask], p["lead"][mask],
                                    p["site"][mask], cutoff=cutoff, intervals=intervals,
                                    candidate_cutoff=candidate_cutoff)
    if report:
        report["cycles"] = int(np.unique(p["init"][mask]).size)
        report["sites"] = int(np.unique(p["site"][mask]).size)
    return report


def counts(p, mask):
    return dict(n=int(mask.sum()), sites=int(np.unique(p["site"][mask]).size),
                cycles=int(np.unique(p["run"][mask]).size),
                rain=int((p["y"][mask] >= .2).sum()), heavy=int((p["y"][mask] >= 6.).sum()))


def early_screen(obs, origin):
    # Recheck zero-only gauges as of the cut. A first positive reading in July
    # must not make a previously suspect station eligible for the recent fit.
    early = obs[:, study.FIT_END-origin:JULY-origin]
    return (np.isfinite(early).sum(axis=1) < ZERO_HOURS) | (early > 0).any(axis=1)


def summary(p, long_gfs, filtered, eligible):
    train, test = masks(p)
    rows = study.select(p, test)
    primary = rows["init"] >= JULY
    if not primary.any():
        raise ValueError("Sem prova após o corte de treinamento da versão de produção")
    scope = {"primary": primary, "all": np.ones(len(primary), dtype=bool),
             "first_half": ~primary, "after_release": rows["init"] >= RELEASE,
             "reserved": primary & rows["held"], "outside_reserve": primary & ~rows["held"]}
    coverage = {name: counts(rows, mask) for name, mask in scope.items()}
    coverage["train"] = counts(p, train)
    result = dict(coverage=coverage, events={})
    clean = np.isfinite(filtered)
    # Sensitivity test with no forecast from the annually archived product.
    recent = (test & (p["end"] < JULY) & ~p["held"] & eligible[p["site"]])
    second = test & (p["init"] >= JULY)
    first_probs = None
    for level in study.LEVELS:
        pred = predictions(p, train, test, level)
        pred["long_gfs"] = study.predict(rows, long_gfs[str(level)])
        if first_probs is not None and any((pred[k] > first_probs[k]+1e-12).any() for k in pred):
            raise ValueError("Probabilidades de chuva incompatíveis")
        first_probs = pred
        measures = {k: statistics(rows, level, pred, m) for k, m in scope.items()}
        early = recent[test]
        if early.any():
            setting = matched_cutoff(pred["gfs"][early], pred["combo"][early])
            measures["match_history"] = setting
            for suffix in ("primary", "reserved", "after_release"):
                measures["frozen_"+suffix] = statistics(rows, level, pred, scope[suffix],
                                                        candidate_cutoff=setting["cutoff"])
        for ref in ("wn3", "long_gfs"):
            measures["vs_"+ref] = statistics(rows, level, pred, primary, ref)
        measures["cutoffs"] = {str(c): statistics(rows, level, pred, primary, cutoff=c)
                               for c in CUTS[level]}
        for name, variable in (("region", rows["region"]), ("lead", rows["lead"]),
                               ("solar", rows["hour"]//6), ("month", rows["month"])):
            # Subgroups restrict the fixed-alert calculation to that same subset.
            measures[name] = {}
            for value in np.unique(variable):
                key = (study.REGIONS[value] if name == "region" else
                       str(np.datetime64(int(value), "M")) if name == "month" else str(int(value)))
                measures[name][key] = {
                    group: statistics(rows, level, pred, scope[group] & (variable == value),
                                      intervals=False) for group in ("primary", "all")}
        for name, tr, te in [("screen", train & clean, second & clean),
                             ("recent", recent, second)]:
            if tr.any() and te.any():
                check = predictions(p, tr, te, level)
                subset = study.select(p, te)
                measures[name] = statistics(subset, level, check, np.ones(te.sum(), dtype=bool))
                coverage["train_"+name] = counts(p, tr)
        result["events"][str(level)] = measures
    return result


def field_hash(q):
    return hashlib.sha256(np.asarray(q, dtype="<f4").tobytes()).hexdigest()


def run(data, gfs_file, annual, weather, output, pilot=None):
    sites, origin, obs = study.load_gauges(data)
    gfs = study.forecast(gfs_file, sites, "GFS")
    records = series(annual, sites, True)
    records.update(series(weather, sites, False))
    full = study.aligned(sites, origin, obs, gfs)
    p = pairs(full, records)
    if not len(p["y"]):
        raise ValueError("Sem pares de previsão e medição")
    tr = (full["end"] >= study.LONG_START) & (full["end"] < study.FIT_END) & ~full["held"]
    trained = {str(level): study.fit(full, tr, level) for level in study.LEVELS}
    long_train = counts(full, tr)
    # Standalone replay of the original rolling protocol. These cases never
    # enter the expanded sample, its threshold choice, or the annual fits.
    if pilot:
        old = study.forecast(pilot, sites, "WeatherNext 3")
        repeat = dict(rolling=study.rolling_wn3(full, old),
                      amounts=study.compare_wn3(origin, obs, old, gfs))
    del full
    clean, audit = exclude_suspect(origin, obs)
    study_result = summary(p, trained, clean[p["site"], p["end"]-origin], early_screen(obs, origin))
    runs = set(gfs["init_time"].astype(int))
    dates = []
    for (t, h), rec in sorted(records.items()):
        match = (p["init"] == t) & (p["lead"] == h)
        dates.append(dict(init=str(np.datetime64(t, "h")), lead=h, gfs=t in runs,
                          valid=int(match.sum()), sha256=field_hash(rec)))
    study_result.update(protocol=1, deployed=False, alarm=study.ALARM, long_train=long_train,
                        screen_excluded=audit["excluded_hours"], calendar=dates,
                        gfs=dict(snapshot=str(gfs["snapshot_id"]), runs=len(runs),
                                 dates=gfs["init_time"].astype(str).tolist(),
                                 attribution=str(gfs["attribution"])),
                        wn3=dict(snapshot=wn_series.SNAPSHOT, annual=wn_annual.ARCHIVE,
                                 attribution=wn3.CREDIT, terms=wn3.TERMS),
                        planned=len(list(wn_annual.calendar())) + len(list(wn_series.calendar())))
    if pilot:
        study_result["pilot24"] = repeat
    atomic(output, encode(study_result))
    print(study_result["coverage"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ("data", "gfs", "annual", "weather", "output"):
        parser.add_argument(f"--{arg}", type=Path, required=True)
    parser.add_argument("--pilot", type=Path, help="Repetir o piloto de +24 h separadamente")
    args = parser.parse_args()
    run(args.data, args.gfs, args.annual, args.weather, args.output, args.pilot)
