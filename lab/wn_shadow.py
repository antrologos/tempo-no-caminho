"""Aplicar o ajuste congelado apenas a previsões com recibo antecipado confirmado."""
from collections import Counter, defaultdict
import json
from math import exp, log1p
from pathlib import Path

from . import live_replay, sources as s, wn_commit, wn_skill_scores as scores
from .collect import HOUR, encode
from .science.archive import numeric, utc
from .science.metrics import evaluate, ratio

START = utc("2026-12-20T20:00:00Z")
DIRECT_START = utc("2026-12-21T00:00:00Z")
FROZEN = Path(__file__).parent / "retrospective" / "frozen.json"
HEAVY_CUTS = (.05, .30)
REFERENCE_CUT = .30


def frozen(source="wn3"):
    raw = json.loads(FROZEN.read_text(encoding="utf-8"))[source]
    size = {"wn3": 3, "mean": 4, "gfs": 3}[source]
    model = {k: raw[k] for k in ("rain", "conditional", "cutoff")}
    for name in ("rain", "conditional"):
        coef = model[name]
        if not isinstance(coef, list) or len(coef) != size or any(numeric(v) is None for v in coef):
            raise ValueError("Coeficientes inválidos no ajuste WeatherNext 3")
    if numeric(model["cutoff"]) is None or not 0 < model["cutoff"] < 1:
        raise ValueError("Corte inválido no ajuste WeatherNext 3")
    return model


def predict(model, *mm):
    if any(numeric(v, 0) is None for v in mm):
        raise ValueError("Volume de previsão ausente ou inválido")
    features = [1, *(log1p(5 * v) for v in mm)]

    def probability(coef):
        z = sum(b*x for b, x in zip(coef, features, strict=True))
        e = exp(-abs(z))
        return (1 if z >= 0 else e) / (1 + e)

    rain = probability(model["rain"])
    return rain, rain * probability(model["conditional"])


def _window(gfs, point, end):
    values = [gfs.get((point, end + i*HOUR)) for i in range(-2, 3)]
    if all(numeric(v, 0) is not None for v in values):
        return values[2], max(values)
    return None


def _replay(keys, apps, batches, sites, since, cut):
    """Reconstituir os dois sinais com os mesmos dados da fotografia, sem observações."""
    groups = defaultdict(set)
    for key in keys:
        app = apps[key]
        groups[app["decision"], app["batch"]].add(key)
    frames, order, windows, predictions = [], [], {}, {}

    def flush():
        # A janela mensal pode chegar a 64.800 pares. Limitar o JSON enviado
        # ao Node sem dividir o contexto de nenhuma estação ou lote.
        values = live_replay.simulate(frames, [])["frames"]
        for key, value in zip(order, values, strict=True):
            if key in predictions:
                raise ValueError("Repetição de previsão no replay do WeatherNext 3")
            predictions[key] = dict(value, window=windows[key])
        frames.clear()
        order.clear()
        windows.clear()

    for batch in batches:
        selected = groups.get((batch[0], batch[2]["sha256"]))
        if not selected:
            continue
        network = sites[next(iter(selected))[0]]["network"]
        # Somente previsões deste lote. A margem fornece contexto já conhecido
        # para o pico de ±2 h, inclusive se o fim da última hora ainda é futuro.
        gfs = {}
        for (point, at), frame in live_replay.inputs(batch, sites, network, since-2*HOUR, cut+2*HOUR, Counter()):
            key = point, at + HOUR
            gfs[key] = frame["core"]["gfs_seamless"].get("mm")
            if key in selected:
                order.append(key)
                frames.append(frame)
        windows.update({k: _window(gfs, *k) for k in selected})
        if len(frames) >= 2000:
            flush()
    if frames:
        flush()
    return predictions


def _contrast(pairs, cutoff):
    c = scores.contrast(pairs)
    return dict(**c, cutoff=cutoff, delta_false=c["extra_false"] - c["avoided_false"],
                delta_misses=c["lost"] - c["rescued"])


def _comparisons(rows, cutoff):
    def compare(base, target, threshold):
        pairs = [(r[base], r[target] >= threshold, r["mm"] >= scores.LIMITS[target])
                 for r in rows if r[base] is not None]
        return _contrast(pairs, threshold)

    results = {"rain_vs_path30": compare("path30", "rain", cutoff)}
    for threshold in HEAVY_CUTS:
        for base in ("path6", "path", "point"):
            results[f"heavy{round(100*threshold)}_vs_{base}"] = compare(base, "heavy", threshold)
    return results


def _transfer(rows, single_cut, combo_cut):
    """Transporte exploratório para GFS Seamless. Interseção tripla por evento."""
    usable = [r for r in rows if r["combo"] is not None]

    def compare(target, cutoff, reference):
        common = [r for r in usable if r["app"][target] is not None]
        y = [r["mm"] >= scores.LIMITS[target] for r in common]
        probabilities = dict(path=[r["app"][target] for r in common],
                             wn3=[r[target] for r in common],
                             combined=[r["combo"][target] for r in common])
        brier = {name: ratio(sum((p-v)**2 for p, v in zip(ps, y, strict=True)), len(y))
                 for name, ps in probabilities.items()}

        def versus(base, limit):
            pairs = [(a >= limit, b >= cutoff, v) for a, b, v in
                     zip(probabilities[base], probabilities["combined"], y, strict=True)]
            result = _contrast(pairs, cutoff)
            result["reference_cutoff"] = limit
            result["combined"] = result.pop("wn3")
            return result

        return dict(n=len(y), events=sum(y), brier=brier, vs_wn3=versus("wn3", reference),
                    vs_path=versus("path", REFERENCE_CUT))

    return dict(complete_windows=scores.support([r["mm"] for r in usable]),
                missing_windows=len(rows)-len(usable), rain=compare("rain", combo_cut, single_cut),
                **{f"heavy{round(100*t)}": compare("heavy", t, t) for t in HEAVY_CUTS})


def _direct(ready, confirmed, apps, gauges, sites, replay, model, combined):
    """Uma interseção para cinco previsões. O alvo original do Ponto fica separado."""
    gfs = frozen("gfs")
    cuts = dict(path=REFERENCE_CUT, point=REFERENCE_CUT, gfs=gfs["cutoff"],
                wn3=model["cutoff"], combined=combined["cutoff"])
    opportunities = wn_commit.N * sum(when >= DIRECT_START and signature is not None
                                      for when, signature in ready.values())
    excluded = Counter()
    rows = []
    for key in sorted(confirmed):
        site, end = key
        if ready[sites[site]["block"], end][0] < DIRECT_START:
            continue
        app = apps.get(key)
        window = replay.get(key, {}).get("window")
        if app is None:
            excluded["no_snapshot"] += 1
        elif min(app["decision"], app["generated"]) < DIRECT_START:
            excluded["before_start"] += 1
        elif numeric(gauges.get(key), 0) is None:
            excluded["no_gauge"] += 1
        elif app["rain"] is None:
            excluded["no_path_probability"] += 1
        elif app.get("point_rain") is None:
            excluded["no_point_probability"] += 1
        elif window is None:
            excluded["no_gfs_window"] += 1
        else:
            qs, mean = confirmed[key]
            rows.append(dict(site=site, end=end, mm=gauges[key], path=app["rain"], point=app["point_rain"],
                             gfs=predict(gfs, *window)[0], wn3=predict(model, mean, qs[-1])[0],
                             combined=predict(combined, *window, mean)[0]))
    excluded["not_confirmed"] = opportunities - len(rows) - sum(excluded.values())
    if excluded["not_confirmed"] < 0:
        raise ValueError("Mais previsões confirmadas do que posições com recibo")
    rain = [row["mm"] >= scores.LIMITS["rain"] for row in rows]
    native = [row["mm"] > .1 for row in rows]

    def score(source, labels):
        cutoff = cuts[source]
        result = evaluate(((row[source], y) for row, y in zip(rows, labels, strict=True)), cutoff)
        return dict(cutoff=cutoff, events=sum(labels), **{k: result[k] for k in
                    ("n", "hits", "false_alarms", "misses", "correct_negatives", "brier")})

    results = {source: score(source, rain) for source in cuts}

    def versus(candidate, reference):
        pairs = ((r[reference] >= cuts[reference], r[candidate] >= cuts[candidate], y)
                 for r, y in zip(rows, rain, strict=True))
        changes = _contrast(pairs, cuts[candidate])
        delta = results[candidate]["brier"] - results[reference]["brier"] if rows else None
        return dict(delta_brier=delta, **{k: changes[k] for k in
                    ("rescued", "lost", "extra_false", "avoided_false", "delta_false", "delta_misses")})

    comparisons = {candidate: {base: versus(candidate, base) for base in ("path", "point", "gfs", "wn3")
                               if candidate != base} for candidate in ("wn3", "combined")}
    return dict(start=s.iso(DIRECT_START), opportunities=opportunities, excluded=dict(excluded),
                n=len(rows), events=sum(rain), stations=len({r["site"] for r in rows}),
                hours=len({r["end"] for r in rows}), gfs_model_sha256=s.digest(encode(gfs)),
                target="ge_0.2mm", scores=results, comparisons=comparisons,
                point_native=dict(target="gt_0.1mm", different_labels=sum(native)-sum(rain),
                                  **score("point", native)))


def report(ready, confirmed, apps, gauges, sites, batches, since, cut):
    model, combined = frozen(), frozen("mean")
    keys = sorted(confirmed.keys() & apps.keys())
    replay = _replay(keys, apps, batches, sites, since, cut)
    groups = {"forward": [], "pilot": []}
    regional = []
    for key in keys:
        point, end = key
        app = apps[key]
        receipt = ready[sites[point]["block"], end][0]
        # O início marca a decisão de usar esta regra. Uma previsão capturada
        # antes dele continua sendo do piloto mesmo quando o alvo é posterior.
        phase = "forward" if min(receipt, app["decision"]) >= START else "pilot"
        lead = (end - HOUR - max(receipt, app["generated"])) / HOUR
        if not 0 < lead <= 6:
            raise ValueError("Antecedência incompatível com o recibo WeatherNext 3")
        qs, mean = confirmed[key]
        rain, heavy = predict(model, mean, qs[-1])
        risk = replay.get(key, {})
        level = risk.get("level")
        combo = None
        if risk.get("window") is not None:
            wet, strong = predict(combined, *risk["window"], mean)
            combo = dict(rain=wet, heavy=strong)
        if key not in gauges:
            continue
        if min(receipt, app["decision"], app["generated"]) >= REGIONAL_START:
            regional.append(dict(region=sites[point]["region"], mean=mean, p90=qs[-1], rain=rain,
                                 combo=combo, window=risk.get("window"), mm=gauges[key]))
        groups[phase].append(dict(
            site=point, end=end, mm=gauges[key], rain=rain, heavy=heavy,
            app=app, combo=combo,
            path30=None if app["rain"] is None else app["rain"] >= REFERENCE_CUT,
            path6=None if app["heavy"] is None else app["heavy"] >= REFERENCE_CUT,
            path=None if level is None else level >= 3, point=risk.get("heavy"),
            lead="0-1h" if lead < 1 else "1-3h" if lead < 3 else "3-6h"))

    def summarize(rows):
        by_lead, by_hour = defaultdict(list), defaultdict(list)
        for row in rows:
            by_lead[row["lead"]].append(row)
            start = (row["end"] - HOUR).hour // 6 * 6
            by_hour[f"{start:02d}-{start+6:02d}"].append(row)

        def transfer(group):
            return _transfer(group, model["cutoff"], combined["cutoff"])

        return dict(**scores.support([r["mm"] for r in rows]),
                    stations=len({r["site"] for r in rows}), hours=len({r["end"] for r in rows}),
                    comparisons=_comparisons(rows, model["cutoff"]),
                    transfer=transfer(rows),
                    by_lead={k: _comparisons(v, model["cutoff"]) for k, v in sorted(by_lead.items())},
                    transfer_by_lead={k: transfer(v) for k, v in sorted(by_lead.items())},
                    transfer_by_hour_utc={k: transfer(v) for k, v in sorted(by_hour.items())})

    return dict(status="descriptive_only", publish_allowed=False, start=s.iso(START),
                source="wn3", model_sha256=s.digest(encode(model)), cutoff=model["cutoff"],
                transfer=dict(source="gfs_seamless", model="mean", cutoff=combined["cutoff"],
                              model_sha256=s.digest(encode(combined))),
                regional=regional_report(regional),
                direct=_direct(ready, confirmed, apps, gauges, sites, replay, model, combined),
                confirmed=len(confirmed), without_snapshot=len(confirmed)-len(keys),
                without_gauge=sum(key not in gauges for key in keys),
                **{phase: summarize(rows) for phase, rows in groups.items()})


REGIONAL_START = utc("2026-12-20T23:00:00Z")
REGIONS = {"Norte": "N", "Nordeste": "NE", "Centro-Oeste": "CO", "Sudeste": "SE", "Sul": "S"}


def regional_model(lock, key, region):
    """Fold the regional intercept and mean effects into the frozen national design."""
    width, column = {"wn3": (3, 1), "mean": (4, 3)}[key]
    regions = lock["regions"]
    i = regions.index(REGIONS[region])
    model = {"cutoff": lock[key]["cutoff"]}
    for target in ("rain", "conditional"):
        b = lock[key][target]
        if len(b) != width+2*len(regions):
            raise ValueError("Coeficientes regionais incompatíveis")
        coef = b[:width]
        coef[0] += b[width+i]/2
        coef[column] += b[width+len(regions)+i]/2
        model[target] = coef
    return model


def regional_report(rows):
    lock = json.loads(FROZEN.with_name("regional-frozen.json").read_text(encoding="utf-8"))
    models = {(region, k): regional_model(lock, k, region)
              for region in REGIONS for k in ("wn3", "mean")}
    by_region = defaultdict(list)
    for r in rows:
        by_region[r["region"]].append(r)

    def compare(sample):
        out = {}
        for key, national in (("wn3", "rain"), ("mean", "combo")):
            pairs, changes = [], []
            limit = frozen(key)["cutoff"]
            for row in sample:
                if row[national] is None:
                    continue
                reference = row["rain"] if key == "wn3" else row["combo"]["rain"]
                values = (row["mean"], row["p90"]) if key == "wn3" else (*row["window"], row["mean"])
                prob = predict(models[row["region"], key], *values)[0]
                y = row["mm"] >= .2
                pairs.append((reference >= limit, prob >= lock[key]["cutoff"], y))
                changes.append((prob-y)**2 - (reference-y)**2)
            score = _contrast(pairs, lock[key]["cutoff"])
            score["regional"] = score.pop("wn3")
            out[key] = dict(score, reference_cutoff=limit, delta_brier=ratio(sum(changes), len(changes)))
        return out

    return dict(start=s.iso(REGIONAL_START), model_sha256=s.digest(encode(lock)), all=compare(rows),
                by_region={k: compare(v) for k, v in sorted(by_region.items())})
