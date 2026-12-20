"""Experimento temporal fechado. Pesos nunca são lidos pelo aplicativo."""

from collections import defaultdict, Counter
from dataclasses import dataclass
from datetime import datetime, timedelta
from math import exp, log
from random import Random

from .metrics import Scores, evaluate, ratio


@dataclass(frozen=True, slots=True)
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
    station: str = ""
    best_match: float | None = None

    @property
    def site(self):
        return self.station or self.point

    @property
    def context(self):
        return (self.region, self.horizon)


def mean(xs):
    return sum(xs) / len(xs)


def predict(coef, x):
    a, b = coef
    return 1 / (1 + exp(-max(-35, min(35, a + b * x))))


def calibrate(pairs, penalty=2.0, center=(0.0, 0.0)):
    """Logística ponderada L2, agrupada por valor (membros têm grade discreta)."""
    grouped = defaultdict(lambda: [0.0, 0.0])
    for x, y, weight in pairs:
        grouped[x][0] += weight
        grouped[x][1] += weight*y
    a, b = center
    for _ in range(40):
        ga, gb = penalty * (a-center[0]), penalty * (b-center[1])
        aa = bb = penalty
        ab = 0.0
        for x, (mass, events) in grouped.items():
            p = predict((a, b), x)
            v = mass * p * (1-p)
            ga += mass*p - events
            gb += (mass*p - events) * x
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
    by_day = defaultdict(lambda: defaultdict(list))
    for row in rows:
        by_day[row.context, row.valid.date()][row.site].append((features(row), row.y))
    # Para cada região e dia, uma unidade de evidência repartida entre
    # horizontes. Dentro de cada horizonte, as estações têm a mesma massa.
    repeats = Counter((context[0], day) for context, day in by_day)
    evidence = defaultdict(lambda: [0.0]*len(grid))
    for (context, day), sites in by_day.items():
        for j, weights in enumerate(grid):
            evidence[context][j] += mean([mean([
                log(max(1e-15, dot(weights, x) if y else 1 - dot(weights, x))) for x, y in pairs
            ]) for pairs in sites.values()]) / repeats[context[0], day]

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


def paired_blocks(rows, reference, candidate, threshold, repetitions=1000, weights=None):
    """Intervalo exploratório pareado. Um bloco contém todos os corredores de 7 dias."""
    blocks = defaultdict(lambda: [0.0]*8)
    for i, (r, p, q) in enumerate(zip(rows, reference, candidate, strict=True)):
        weight = weights[i] if weights is not None else 1.
        block = blocks[r.valid.date().toordinal() // 7]
        for k, v in ((0, p), (4, q)):
            block[k] += weight*(r.y-v)**2
            block[k+1] += weight*(v >= threshold and r.y)
            block[k+2] += weight*(v >= threshold and not r.y)
            block[k+3] += weight*(v < threshold and r.y)
    if not blocks:
        raise ValueError("Comparação sem datas")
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
    """A unidade mínima de suporte é uma estação-hora, mesmo em várias antecedências."""
    sites, regions, positives, event_regions = Counter(), Counter(), Counter(), Counter()
    region_sites = defaultdict(set)
    days, positive_days, negative_days, seen = set(), set(), set(), set()
    for r in rows:
        key = (r.site, r.valid)
        if key in seen:
            continue
        seen.add(key)
        sites[r.site] += 1
        regions[r.region] += 1
        region_sites[r.region].add(r.site)
        d = r.valid.date()
        days.add(d)
        if r.y:
            positives[r.site] += 1
            event_regions[r.region] += 1
            positive_days.add(d)
        else:
            negative_days.add(d)
    events = sum(positives.values())
    return dict(n=len(rows), unique_site_hours=len(seen), stations=len(sites),
                hours_by_region=dict(regions), stations_with_events=len(positives),
                stations_by_region={k:len(v) for k,v in region_sites.items()},
                event_hours=events, event_hours_by_region=dict(event_regions),
                largest_station_share=ratio(max(sites.values(), default=0), len(seen)),
                largest_event_station_share=ratio(max(positives.values(), default=0), events),
                largest_region_share=ratio(max(regions.values(), default=0), len(seen)),
                largest_event_region_share=ratio(max(event_regions.values(), default=0), events),
                days=len(days), event_days=len(positive_days), negative_days=len(negative_days))


def supported_context(n):
    return (n["unique_site_hours"] >= 100 and n["stations"] >= 2 and n["days"] >= 20
            and n["stations_with_events"] >= 2 and n["largest_event_station_share"] <= .80
            and n["largest_station_share"] <= .70 and min(n["event_days"], n["negative_days"]) >= 4)


def regional_support(rows):
    return supported_context(support(rows))


def window_support(rows, start, span, reserved_test=False):
    """Limites pré-fixados de distribuição no calendário, no território e nos eventos."""
    n = support(rows)
    quarters = [set() for _ in range(4)]
    for r in rows:
        i = (r.valid-start)*4 // timedelta(days=span)
        quarters[i].add(r.valid.date())
    occupancy = [len(x) for x in quarters]
    requirements = {
        "site_hours": n["unique_site_hours"] >= 300,
        "calendar_days": n["days"] >= (80 if span == 120 else 42),
        "calendar_quarters": min(occupancy) >= (14 if span == 120 else 7),
        "event_days": n["event_days"] >= 12,
        "negative_days": n["negative_days"] >= 12,
        "event_hours": n["event_hours"] >= 30,
        "negative_hours": n["unique_site_hours"] - n["event_hours"] >= 30,
    }
    temporal = all(requirements.values())
    regions = sorted(k for k,v in n["hours_by_region"].items() if v >= 60
                     and n["stations_by_region"][k] >= 2 and n["event_hours_by_region"].get(k, 0) >= 12)
    diverse = (supported_context(n) and len(regions) >= 2
               and n["largest_region_share"] <= .80 and n["largest_event_region_share"] <= .80
               and n["largest_station_share"] <= .60 and n["largest_event_station_share"] <= .60)
    requirements["reserved_context" if reserved_test else "geography"] = (
        supported_context(n) if reserved_test else diverse)
    blocked = [k for k, ok in requirements.items() if not ok]
    return dict(n, start=start.isoformat(), end_exclusive=(start+timedelta(days=span)).isoformat(),
                days_by_quarter=occupancy, supported_regions=regions, reserved_test=reserved_test,
                temporal_support=temporal, geographical_support=diverse, eligible=not blocked, blocked_by=blocked)


def balance(rows):
    """Massa dividida por região, estação, hora e horizontes repetidos.

    Uma estação com menos de 60 horas recebe massa proporcional às horas.
    A soma é o tamanho efetivo dos pesos por estação-hora, antes de considerar
    correlação meteorológica. Ele apenas escala a penalização da regressão.
    """
    repeats = Counter((r.site, r.valid) for r in rows)
    hours = Counter(station for station, _ in repeats)
    region = {r.site: r.region for r in rows}
    mass = Counter()
    for station, n in hours.items():
        mass[region[station]] += min(1, n/60)
    weights = {s: 1 / (max(60, n)*max(1.0, mass[region[s]])) for s, n in hours.items()}
    total = sum(hours[s]*w for s, w in weights.items())
    scale = total / sum(hours[s]*w*w for s, w in weights.items())
    return [scale*weights[r.site]/repeats[r.site, r.valid] for r in rows]


def split_context(rows):
    result = defaultdict(list)
    for row in rows:
        result["/".join(row.context)].append(row)
    return result


def convex_stack(rows, features, penalty=0.01):
    """Minimizar Brier balanceado com penalização fixa para pesos iguais.

    Resume as equações antes de projetar cada passo sobre o simplex.
    Nenhum dado da janela de teste entra no ajuste.
    """
    n = len(rows[0].x)
    gram = [[0.] * n for _ in range(n)]
    xy = [0.] * n
    mass = balance(rows)
    total = sum(mass)
    for r, w in zip(rows, mass, strict=True):
        x = features(r)
        for j, v in enumerate(x):
            a = w * v / total
            xy[j] += a * r.y
            for k, u in enumerate(x):
                gram[j][k] += a * u
    for i in range(n):
        gram[i][i] += penalty
        xy[i] += penalty/n
    step = 1 / max(map(sum, gram))
    weights = [1/n] * n
    for _ in range(5000):
        z = [w - step*(dot(g, weights) - b)
             for w, g, b in zip(weights, gram, xy, strict=True)]
        ordered = sorted(z, reverse=True)
        shift = max((sum(ordered[:i])-1)/i for i in range(1, n+1))
        updated = [max(0., v-shift) for v in z]
        if max(abs(a-b) for a,b in zip(updated, weights)) < 1e-10:
            return updated
        weights = updated
    raise ValueError("O ajuste dos pesos não convergiu")


def experiment(rows, names, cutoff, holdout=None, threshold=0.30, *, region=None):
    """Reservar o futuro, purgar janelas sobrepostas e bloquear corredores opcionais."""
    windows = {}
    meta = {}
    enough = True
    if holdout and region:
        raise ValueError("Escolha uma região ou um corredor para reservar")
    def withheld(row):
        return row.region == region if region else row.corridor == holdout
    blocked = bool(holdout or region)
    reserved = {r.site for r in rows if withheld(r)} if blocked else set()
    for name, days_back, span in (("fit", 240, 120), ("stack", 120, 60), ("test", 60, 60)):
        start = cutoff - timedelta(days=days_back)
        end = start + timedelta(days=span)
        test = name == "test"
        sample, embargoed = [], set()
        last = end - timedelta(days=2)
        for r in rows:
            if not start <= r.decision < r.valid <= r.known < end:
                continue
            if blocked and (not withheld(r) if test else r.site in reserved):
                continue
            # Aguardar dois dias no teste corrente. Nas janelas de ajuste
            # e combinação o mesmo intervalo separa as etapas.
            if r.valid >= last:
                embargoed.add((r.site, r.valid))
            else:
                sample.append(r)
        windows[name] = sample
        meta[name] = window_support(sample, start, span, blocked and test)
        meta[name].update(valid_until_exclusive=last.isoformat(), embargoed_site_hours=len(embargoed))
        enough &= meta[name]["eligible"]
    out = dict(status="insufficient_support", windows=meta, families=names, holdout=holdout, reserved_region=region)
    if not enough:
        return out

    # Remover contextos frágeis depois do empilhamento ainda deixaria a
    # distribuição nacional influenciada por eles. Filtrar nas duas etapas
    # antes de estimar qualquer parâmetro, sem usar os resultados do teste.
    accepted = None
    subsets = {}
    for name, days_back, span in (("fit", 240, 120), ("stack", 120, 60)):
        groups = split_context(windows[name])
        subsets[name] = {k:v for k,v in groups.items()
                         if (accepted is None or k in accepted) and regional_support(v)}
        accepted = set(subsets[name])
        windows[name] = [r for subset in subsets[name].values() for r in subset]
        after = window_support(windows[name], cutoff - timedelta(days=days_back), span)
        after["excluded_contexts"] = sorted(set(groups)-accepted)
        meta[name]["after_context_filter"] = after
        if not after["eligible"]:
            return out
    fit, stack, test = (windows[k] for k in ("fit", "stack", "test"))
    weights = balance(fit)
    coef = [calibrate((r.x[j], r.y, w) for r, w in zip(fit, weights)) for j in range(len(names))]
    pooled = calibrate((mean(r.x), r.y, w) for r, w in zip(fit, weights))
    local = {}
    for group, subset in subsets["fit"].items():
        adjusted = balance(subset)
        local[group] = [calibrate(((r.x[j], r.y, w) for r, w in zip(subset, adjusted)),
                                  penalty=20.0, center=c) for j, c in enumerate(coef)]

    def features(row):
        params = local.get("/".join(row.context), coef)
        return tuple(predict(c, x) for c, x in zip(params, row.x, strict=True))

    posterior = hierarchical_stack(stack, features)
    convex = convex_stack(stack, features)

    def bayes(row):
        w = posterior["contexts"].get("/".join(row.context), posterior["national"])
        return dot(w["mean"], features(row))

    base_rate = sum(w*r.y for r, w in zip(fit, weights))/sum(weights)
    site_hours = defaultdict(dict)
    for r in fit:
        site_hours[r.site, r.valid.hour][r.valid] = r.y
    climate = {key: (sum(hours.values()) + 30*base_rate)/(len(hours)+30)
               for key, hours in site_hours.items()}
    pred = {
        "R0_climatology": [base_rate]*len(test),
        "R0_site_hour": [climate.get((r.site, r.valid.hour), base_rate) for r in test],
        "R1_equal_raw": [mean(r.x) for r in test],
        "R2_equal_calibrated": [mean(features(r)) for r in test],
        "R3_weighted": [dot(convex, features(r)) for r in test],
        "R3_logistic": [predict(pooled, mean(r.x)) for r in test],
        "R4_hierarchical": [bayes(r) for r in test],
    }
    for j, name in enumerate(names):
        pred["R1_" + name] = [r.x[j] for r in test]
        pred["R2_without_" + name] = [
            mean([x for i, x in enumerate(features(r)) if i != j]) for r in test
        ]
    y = [r.y for r in test]
    scores = {k: evaluate(zip(p, y), threshold) for k, p in pred.items()}
    ref = scores["R2_equal_calibrated"]["brier"]
    test_weights = balance(test)
    mass = sum(test_weights)
    for k, v in scores.items():
        v["skill_vs_R2"] = ratio(ref-v["brier"], ref)
        v["balanced_brier"] = sum(w*(p-z)**2 for p, z, w in zip(pred[k], y, test_weights))/mass
    ci = paired_blocks(test, pred["R2_equal_calibrated"], pred["R4_hierarchical"], threshold)
    balanced_ci = paired_blocks(test, pred["R2_equal_calibrated"], pred["R4_hierarchical"],
                                threshold, weights=test_weights)
    # best_match pode faltar. Exigir suporte novamente na interseção efetiva.
    selection = [i for i, r in enumerate(test) if r.best_match is not None]
    paired_rows = [test[i] for i in selection]
    auto = window_support(paired_rows, cutoff - timedelta(days=60), 60, blocked)
    if auto["eligible"]:
        ref_values = [r.best_match for r in paired_rows]
        predictions = [pred["R4_hierarchical"][i] for i in selection]
        auto["best_match"] = evaluate(zip(ref_values, (r.y for r in paired_rows)), threshold)
        auto["hierarchical"] = evaluate(zip(predictions, (r.y for r in paired_rows)), threshold)
        auto["paired"] = paired_blocks(paired_rows, ref_values, predictions, threshold)
    regions = defaultdict(dict)
    for i, row in enumerate(test):
        context = "/".join(row.context)
        for name in ("R1_equal_raw", "R2_equal_calibrated", "R3_weighted", "R3_logistic", "R4_hierarchical"):
            group = regions[context]
            if name not in group:
                group[name] = Scores(threshold)
            group[name].add(pred[name][i], row.y)
    paired = {k: {m: z.summary() for m, z in group.items()} for k, group in regions.items()}
    flags = {k: dict(support(subset), eligible=regional_support(subset),
                     local_calibration=k in local, local_weights=k in posterior["contexts"])
             for k, subset in split_context(test).items()}
    return dict(out, status="exploratory_only", scores=scores, posterior=posterior,
                paired_by_region_horizon=paired, regional_test_support=flags,
                convex_weights=dict(zip(names,convex,strict=True)),
                paired_R4_vs_raw=paired_blocks(test, pred["R1_equal_raw"], pred["R4_hierarchical"], threshold),
                paired_R4_vs_weighted=paired_blocks(test, pred["R3_weighted"], pred["R4_hierarchical"], threshold),
                paired_R4_vs_R2=ci, paired_balanced_R4_vs_R2=balanced_ci,
                paired_R4_vs_best_match=auto, calibration=coef, pooled=pooled, local_calibration=local)
