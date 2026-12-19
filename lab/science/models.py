"""Experimento temporal fechado. Pesos nunca são lidos pelo aplicativo."""

from collections import defaultdict
from dataclasses import dataclass
from datetime import datetime, timedelta
from math import exp, log
from random import Random

from .metrics import Scores, evaluate, ratio


@dataclass(frozen=True)
class Example:
    decision: datetime
    valid: datetime
    known: datetime  # recebimento da observação, não a hora do fenômeno
    region: str
    corridor: str
    horizon: str
    x: tuple
    y: int
    point: str

    @property
    def context(self):
        return (self.region, self.horizon)


def mean(xs):
    return sum(xs) / len(xs)


def predict(coef, x):
    a, b = coef
    return 1 / (1 + exp(-max(-35, min(35, a + b * x))))


def calibrate(pairs, penalty=2.0):
    """Regressão logística univariada com penalização L2. Newton em 2 dimensões."""
    a = b = 0.0
    for _ in range(40):
        ga, gb = penalty * a, penalty * b
        aa = bb = penalty
        ab = 0.0
        for x, y in pairs:
            p = predict((a, b), x)
            v = p * (1-p)
            ga += p - y
            gb += (p - y) * x
            aa += v
            ab += v * x
            bb += v * x * x
        det = aa * bb - ab * ab
        da, db = (bb * ga - ab * gb) / det, (aa * gb - ab * ga) / det
        # Limita o passo em casos quase separáveis.
        scale = max(1.0, abs(da), abs(db))
        a -= da / scale
        b -= db / scale
        if max(abs(da), abs(db)) < 1e-8:
            return a, b
    raise ValueError("A calibração não convergiu")


def dot(weights, x):
    return sum(w*v for w, v in zip(weights, x, strict=True))


def normalize(log_weights):
    top = max(log_weights)
    weights = [exp(x - top) for x in log_weights]
    total = sum(weights)
    return [w/total for w in weights]


def hierarchical_stack(rows, features):
    """Posterior generalizada discreta. Evidência diária temperada por contexto."""
    n = len(features(rows[0]))
    uniform = (1/n,) * n
    grid = [uniform]
    for strength in (0.4, 0.8):
        for i in range(n):
            grid.append(tuple((1-strength)/n + strength*(j == i) for j in range(n)))
    # 50% a priori para pesos iguais. O grupo toma emprestado o padrão nacional.
    prior = [0.5] + [0.5/(2*n)] * (2*n)
    conditional = [[0.7*(i == j) + 0.3*p for j, p in enumerate(prior)]
                   for i in range(len(grid))]
    by_day = defaultdict(list)
    for row in rows:
        by_day[row.context, row.valid.date()].append((features(row), row.y))
    evidence = defaultdict(lambda: [0.0]*len(grid))
    for (context, _), pairs in by_day.items():
        for j, weights in enumerate(grid):
            evidence[context][j] += mean([
                log(dot(weights, x) if y else 1 - dot(weights, x)) for x, y in pairs
            ])

    # Marginalização dos pesos regionais em cada hipótese nacional.
    joint = [log(p) for p in prior]
    likelihoods = {}
    for key, ll in evidence.items():
        top = max(ll)
        likelihoods[key] = [exp(l - top) for l in ll]
        for i, cond in enumerate(conditional):
            joint[i] += log(dot(cond, likelihoods[key]))
    national = normalize(joint)

    def summarize(probs):
        mu = [dot(probs, v) for v in zip(*grid)]
        sd = [dot(probs, [(w - m)**2 for w in v])**0.5 for v, m in zip(zip(*grid), mu)]
        return {"mean": mu, "sd": sd}

    result = {"national": summarize(national), "contexts": {}}
    for (region, horizon), likelihood in likelihoods.items():
        marginal = [0.0]*len(grid)
        for mass, cond in zip(national, conditional):
            z = dot(cond, likelihood)
            for j, p in enumerate(cond):
                marginal[j] += mass*p*likelihood[j]/z
        result["contexts"][region + "/" + horizon] = summarize(marginal)
    return result


def paired_blocks(rows, reference, candidate, threshold, repetitions=1000):
    """Intervalo exploratório pareado. Um bloco contém todos os corredores de 7 dias."""
    blocks = defaultdict(lambda: [0.0]*8)
    for r, p, q in zip(rows, reference, candidate, strict=True):
        block = blocks[r.valid.date().toordinal() // 7]
        for k, v in ((0, p), (4, q)):
            block[k] += (r.y-v)**2
            block[k+1] += (v >= threshold and r.y)
            block[k+2] += (v >= threshold and not r.y)
            block[k+3] += (v < threshold and r.y)
    rng = Random(781)
    estimates = [[], [], []]
    values = list(blocks.values())
    for _ in range(repetitions):
        a, h, f, m, b, g, e, l = map(sum, zip(*rng.choices(values, k=len(values))))
        if a:
            estimates[0].append(1-b/a)
        if (h+m) and (g+l):
            estimates[1].append(g/(g+l)-h/(h+m))
        if (h+f) and (g+e):
            estimates[2].append(e/(g+e)-f/(h+f))

    def bounds(xs):
        if len(xs) < 0.95*repetitions or len(blocks) < 8:
            return None
        xs.sort()
        return [xs[int(len(xs)*q)] for q in (.025, .975)]

    return dict(blocks=len(blocks), draws=repetitions, brier_skill_95=bounds(estimates[0]),
                delta_pod_95=bounds(estimates[1]), delta_far_95=bounds(estimates[2]))


def support(rows):
    return dict(n=len(rows), unique_site_hours=len({(r.point, r.valid) for r in rows}),
                days=len({r.valid.date() for r in rows}),
                event_days=len({r.valid.date() for r in rows if r.y}),
                negative_days=len({r.valid.date() for r in rows if not r.y}))


def experiment(rows, names, cutoff, holdout=None, threshold=0.30):
    """Reservar o futuro, purgar janelas sobrepostas e bloquear corredores opcionais."""
    windows = {}
    meta = {}
    enough = True
    for name, days_back, span in (("fit", 240, 120), ("stack", 120, 60), ("test", 60, 60)):
        start = cutoff - timedelta(days=days_back)
        end = start + timedelta(days=span)
        test = name == "test"
        sample = [r for r in rows
                  if start <= r.decision < r.valid <= r.known < end
                  and r.valid < end - timedelta(days=2)
                  and (not holdout or (r.corridor == holdout) == test)]
        windows[name] = sample
        n = support(sample)
        meta[name] = dict(n, start=start.isoformat(), end_exclusive=end.isoformat())
        enough &= n["unique_site_hours"] >= 300 and n["days"] >= 42 and min(n["event_days"], n["negative_days"]) >= 12
    out = dict(status="insufficient_support", windows=meta, families=names, holdout=holdout)
    if not enough:
        return out
    fit, stack, test = (windows[k] for k in ("fit", "stack", "test"))
    coef = [calibrate([(r.x[j], r.y) for r in fit]) for j in range(len(names))]
    pooled = calibrate([(mean(r.x), r.y) for r in fit])

    def features(row):
        return tuple(predict(c, x) for c, x in zip(coef, row.x, strict=True))

    posterior = hierarchical_stack(stack, features)

    def bayes(row):
        w = posterior["contexts"].get("/".join(row.context), posterior["national"])
        return dot(w["mean"], features(row))

    base_rate = mean([r.y for r in fit])
    # Frequência por local e hora UTC com suavização para o padrão do ajuste.
    # Colapsar as várias emissões para uma só ocorrência por ponto e hora.
    site_hours = defaultdict(dict)
    for r in fit:
        site_hours[r.point, r.valid.hour][r.valid] = r.y
    climate = {key: (sum(hours.values()) + 30*base_rate)/(len(hours)+30)
               for key, hours in site_hours.items()}
    pred = {
        "R0_climatology": [base_rate]*len(test),
        "R0_site_hour": [climate.get((r.point, r.valid.hour), base_rate) for r in test],
        "R2_equal_calibrated": [mean(features(r)) for r in test],
        "R3_logistic": [predict(pooled, mean(r.x)) for r in test],
        "R4_hierarchical": [bayes(r) for r in test],
    }
    for j, name in enumerate(names):
        pred["R1_" + name] = [r.x[j] for r in test]
        pred["R2_without_" + name] = [
            (p*len(names) - predict(coef[j], r.x[j])) / (len(names)-1)
            for p, r in zip(pred["R2_equal_calibrated"], test, strict=True)
        ]
    y = [r.y for r in test]
    scores = {k: evaluate(zip(p, y), threshold) for k, p in pred.items()}
    ref = scores["R2_equal_calibrated"]["brier"]
    for v in scores.values():
        v["skill_vs_R2"] = ratio(ref-v["brier"], ref)
    ci = paired_blocks(test, pred["R2_equal_calibrated"], pred["R4_hierarchical"], threshold)
    regions = defaultdict(dict)
    for i, row in enumerate(test):
        context = "/".join(row.context)
        for name in ("R2_equal_calibrated", "R4_hierarchical"):
            regions[context].setdefault(name, Scores(threshold)).add(pred[name][i], row.y)
    paired = {k: {m: z.summary() for m, z in group.items()} for k, group in regions.items()}
    return dict(out, status="exploratory_only", scores=scores, posterior=posterior,
                paired_by_region_horizon=paired,
                paired_R4_vs_R2=ci, calibration=coef, pooled=pooled)
