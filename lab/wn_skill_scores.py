"""Contrastes descritivos em pares fixos. Nenhum modelo é estimado aqui."""
from collections import Counter, defaultdict
from math import lcm

from . import extremes, paired_sources as paired, sources as s
from .science.archive import CORE, ENSEMBLES
from .science.metrics import pinball, ratio

LEVELS = (10, 25, 50, 75, 90)
LIMITS = {name: threshold for name, (_, threshold) in extremes.EVENTS.items()}


def quantiles(*families):
    """Inversa da CDF empírica. Peso igual por família e dentro de cada família."""
    if not families or any(not xs or None in xs for xs in families):
        return None
    # Massas inteiras evitam saltar um degrau exatamente em P10, P25 etc.
    unit = lcm(*(len(xs) for xs in families))
    ordered = sorted((x, unit // len(xs)) for xs in families for x in xs)
    cumulative, out = 0, []
    for value, weight in ordered:
        cumulative += weight
        while len(out) < len(LEVELS) and 100*cumulative >= LEVELS[len(out)]*unit*len(families):
            out.append(value)
    return tuple(out)


def bounds(qs, limit):
    """Limites nominais em %, sob quantis exatos. Q(p) = limite conta como sinal."""
    below = sum(q < limit for q in qs)
    return (100 - LEVELS[below] if below < len(LEVELS) else 0,
            100 - LEVELS[below-1] if below else 100)


def brackets(rows, limit):
    groups = defaultdict(Counter)
    for r in rows:
        key = bounds(r["wn"], limit)
        groups[key]["n"] += 1
        groups[key]["events"] += r["mm"] >= limit
    return [dict(low_pct=lo, high_pct=hi, n=g["n"], events=g["events"],
                 frequency=g["events"]/g["n"]) for (lo, hi), g in sorted(groups.items())]


def support(values):
    return dict(n=len(values), **{k: sum(v >= t for v in values) for k, t in LIMITS.items()})


def distribution(pairs):
    n = len(pairs)
    losses = {f"p{p}": ratio(sum(pinball(p/100, qs[i], y) for qs, y in pairs), n)
              for i, p in enumerate(LEVELS)}
    result = dict(n=n, pinball_mm=losses)
    for i in (0, 1):
        j = -i-1
        below = sum(y < q[i] for q, y in pairs)
        above = sum(y > q[j] for q, y in pairs)
        severe = [q[i] <= y <= q[j] for q, y in pairs if y >= LIMITS["heavy"]]
        result[f"p{LEVELS[i]}_p{LEVELS[j]}"] = dict(
            below=below, above=above, coverage=ratio(n-below-above, n),
            heavy_inside=sum(severe), heavy_n=len(severe), heavy_coverage=ratio(sum(severe), len(severe)),
            width_mm=ratio(sum(q[j]-q[i] for q, _ in pairs), n))
    return result


def intensity(rows):
    """Escores condicionais ajudam a ver subestimação que a massa de zeros esconde."""
    result = {}
    for name in ("path", "point", *CORE, "wn3_p50", "wn3_mean"):
        pairs = [(r[name], r["mm"]) for r in rows]
        score = paired.amounts(pairs)
        for event, t in LIMITS.items():
            errors = [v-y for v, y in pairs if y >= t]
            score[event].update(mae=ratio(sum(map(abs, errors)), len(errors)),
                                bias=ratio(sum(errors), len(errors)))
        result[name] = score
    return result


def gain(rows, base, source):
    """Valor negativo da diferença de erro absoluto favorece o WeatherNext."""
    differences = [abs(r[source]-r["mm"]) - abs(r[base]-r["mm"]) for r in rows]
    # Ignorar ruído de ponto flutuante quando dois volumes equidistam da medição.
    better = sum(d < -1e-10 for d in differences)
    worse = sum(d > 1e-10 for d in differences)
    return dict(n=len(rows), delta_mae_mm=ratio(sum(differences), len(rows)),
                better=better, worse=worse, tied=len(rows)-better-worse)


def contrast(pairs):
    """Pares (sinal de referência, sinal WN3, ocorrência) sem valores ausentes."""
    counts = Counter(pairs)
    n = sum(counts.values())
    rescued, lost = counts[False, True, True], counts[True, False, True]
    extra, avoided = counts[False, True, False], counts[True, False, False]
    both, neither = counts[True, True, True], counts[False, False, True]
    events = both + neither + rescued + lost
    common_false = counts[True, True, False]
    return dict(n=n, events=events, rescued=rescued, lost=lost, both=both, neither=neither,
                extra_false=extra, avoided_false=avoided, common_false=common_false,
                reference=paired.confusion(both+lost, common_false+avoided, events, n),
                wn3=paired.confusion(both+rescued, common_false+extra, events, n))


def comparisons(rows, event):
    """Cada contraste usa sua própria interseção. Ausência não é um sinal negativo."""
    limit = LIMITS[event]
    groups = defaultdict(Counter)
    for r in rows:
        y = r["mm"] >= limit
        for source, index in (("wn3_p50", 2), ("wn3_p75", 3), ("wn3_p90", 4)):
            signal = r["wn"][index] >= limit
            for base in ("path", "point"):
                groups[source, base][r[base] >= limit, signal, y] += 1
            if r[event] is not None:
                alert = r[event] >= extremes.ALERT
                groups[source, "app30"][alert, signal, y] += 1
                groups[source, "either_app"][alert or r["point"] >= limit, signal, y] += 1
            if r["equal"] is not None:
                groups[source, "equal"][r["equal"][index] >= limit, signal, y] += 1
                groups[source, "any_member"][r["maximum"] >= limit, signal, y] += 1
        if r["wn3_mean"] is not None:
            for base in ("path", "point"):
                groups["wn3_mean", base][r[base] >= limit, r["wn3_mean"] >= limit, y] += 1
    out = defaultdict(dict)
    for (source, base), pairs in groups.items():
        out[source][base] = contrast(pairs)
    return dict(out)


def breakdown(rows):
    groups = defaultdict(list)
    for r in rows:
        for dim in ("network", "region", "lead", "release"):
            groups[dim, r[dim]].append(r)
    result = defaultdict(dict)
    for (dim, key), group in sorted(groups.items()):
        scores = {}
        for event, limit in LIMITS.items():
            scores[event] = contrast((r[event] >= extremes.ALERT, r["wn"][-1] >= limit, r["mm"] >= limit)
                                     for r in group if r[event] is not None)
        result[dim][key] = dict(**support([r["mm"] for r in group]), p90_vs_app30=scores)
    return dict(result)


def severe_case(r):
    limit = LIMITS["heavy"]
    return dict(site=r["site"], end=s.iso(r["end"]), observed_mm=r["mm"],
                app30=r["heavy"] >= extremes.ALERT if r["heavy"] is not None else None,
                point=r["point"] >= limit, wn3_p90=r["wn"][-1] >= limit,
                any_member=r["maximum"] >= limit if r["maximum"] is not None else None)


def summary(rows, measured):
    """Suporte geral, interseção dos volumes e interseção dos conjuntos diferem."""
    common = [r for r in rows if r["equal"] is not None]
    volumes = [r for r in rows if r["wn3_mean"] is not None and all(r[m] is not None for m in CORE)]
    events = support([r["mm"] for r in rows])
    joint = support([r["mm"] for r in common])
    subsets = {"all": volumes, **{k: [r for r in volumes if r["mm"] >= t] for k, t in LIMITS.items()}}
    return dict(
        measured=measured, common=events, common_n=events["n"],
        coverage={k: ratio(events[k], measured[k]) for k in events},
        outside={k: measured[k]-events[k] for k in events},
        sites=len({r["site"] for r in rows}), hours=len({r["end"] for r in rows}),
        intensity_support=support([r["mm"] for r in volumes]), intensity=intensity(volumes),
        gains={name: {source: {base: gain(group, base, source) for base in ("path", "point", *CORE)}
                       for source in ("wn3_p50", "wn3_mean")} for name, group in subsets.items()},
        wn3=distribution([(r["wn"], r["mm"]) for r in rows]),
        ensemble_support=joint,
        distributions={name: distribution([(r[name], r["mm"]) for r in common])
                       for name in ("wn", "equal", *ENSEMBLES)},
        events={k: dict(bounds=brackets(rows, t), contrasts=comparisons(rows, k))
                for k, t in LIMITS.items()},
        heavy_cases=sorted((severe_case(r) for r in rows if r["mm"] >= LIMITS["heavy"]),
                           key=lambda c: (c["end"], c["site"])),
        breakdown=breakdown(rows))
