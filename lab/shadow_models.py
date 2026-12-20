"""Calibradores experimentais para um único evento. Sem relógio, rede ou publicação."""
from bisect import bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import date, datetime, time
from math import exp, fsum, log, log1p

from .science.models import calibrate, dot, hierarchical_stack, predict as sigmoid

LEADS = ("0-6h", "6-18h", "18-48h", "48-72h")
CUTS = (.05, .15, .30, .60)
SCALE = 4.0
SHIFTS = (-6, -4, -3, -2, -1, 0, 1, 2, 3, 4, 6)
PRIOR = (.0001, .0019, .01, .05, .24, .396, .24, .05, .01, .0019, .0001)
POOL = .75
# P(deslocamento do filho | deslocamento do pai).
TRANSITION = tuple(tuple(POOL*(i == j) + (1-POOL)*p for j, p in enumerate(PRIOR))
                   for i in range(len(PRIOR)))


def _prob(value):
    return type(value) in (float, int) and 0 <= value <= 1


def _smooth(p):
    return .005 + .99*p


def _logit(p):
    q = _smooth(p)
    return log(q) - log1p(-q)


def _members(x):
    values = x.get("members")
    if isinstance(values, (list, tuple)) and len(values) == 3 and all(map(_prob, values)):
        return tuple(map(float, values))
    return ()


def _path(x):
    if not (_prob(x.get("p")) and isinstance(x.get("region"), str) and x["region"]
            and x.get("lead") in LEADS):
        raise ValueError("Probabilidade, região ou antecedência inválida")
    return x["region"], x["lead"], str(bisect_right(CUTS, x["p"]))


@dataclass(frozen=True, slots=True, order=True)
class _Sample:
    valid: datetime
    context: tuple
    site: str
    p: float
    y: int
    members: tuple


def _sample(row):
    region, lead, _ = _path(row)
    day = date.fromisoformat(row["day"])
    if day.isoformat() != row["day"] or not isinstance(row.get("point"), str) or not row["point"]:
        raise ValueError("Data ou estação inválida")
    if row.get("y") not in (0, 1):
        raise ValueError("O evento observado deve ser binário")
    return _Sample(datetime.combine(day, time.min), (region, lead), row["point"],
                   float(row["p"]), int(row["y"]), _members(row))


def _support(samples):
    days = {r.valid for r in samples}
    wet = {r.valid for r in samples if r.y}
    dry = {r.valid for r in samples if not r.y}
    limited = len(days) < 30 or min(len(wet), len(dry)) < 5
    return dict(status="empty" if not samples else "limited" if limited else "experimental",
                rows=len(samples), days=len(days), event_days=len(wet), non_event_days=len(dry),
                points=len({r.site for r in samples}), regions=len({r.context[0] for r in samples}),
                region_days=len({(r.valid, r.context[0]) for r in samples}))


def _weighted(samples):
    """Uma unidade por região-dia, repartida por horizonte, estação e registro."""
    leads, sites, counts = defaultdict(set), defaultdict(set), Counter()
    for r in samples:
        leads[r.valid, r.context[0]].add(r.context[1])
        sites[r.valid, r.context].add(r.site)
        counts[r.valid, r.context, r.site] += 1
    for r in samples:
        yield r, 1 / (len(leads[r.valid, r.context[0]]) * len(sites[r.valid, r.context])
                      * counts[r.valid, r.context, r.site])


def _likelihood(node):
    """Passagem ascendente. Cada observação entra somente em uma folha."""
    ll = node.pop("loglik", [0.0]*len(SHIFTS))
    for child in node["children"].values():
        _likelihood(child)
        for i, prior in enumerate(TRANSITION):
            ll[i] += log(dot(prior, child["likelihood"]))
    top = max(ll)
    node["likelihood"] = [exp(v-top) for v in ll]


def _posterior(node, parent=None):
    """Marginalização descendente exata na grade, incluindo a incerteza do pai."""
    likelihood = node.pop("likelihood")
    if parent is None:
        mass = [p*v for p, v in zip(PRIOR, likelihood)]
    else:
        mass = [0.0]*len(SHIFTS)
        for weight, prior in zip(parent, TRANSITION):
            z = dot(prior, likelihood)
            for j, p in enumerate(prior):
                mass[j] += weight*p*likelihood[j]/z
    total = sum(mass)
    node["mass"] = [m/total for m in mass]
    for child in node["children"].values():
        _posterior(child, node["mass"])


def _tree(grouped):
    root = {"children": {}}
    for (region, lead, p), (weight, positive) in grouped.items():
        node = root
        for key in (region, lead, str(bisect_right(CUTS, p))):
            node = node["children"].setdefault(key, {"children": {}})
        ll = node.setdefault("loglik", [0.0]*len(SHIFTS))
        x = _logit(p)
        for i, shift in enumerate(SHIFTS):
            q = sigmoid((shift, 1), x)
            ll[i] += positive*log(q) + (weight-positive)*log1p(-q)
    _likelihood(root)
    _posterior(root)
    return root


def fit(rows):
    """Somente pares passados elegíveis do mesmo evento, selecionados pelo chamador."""
    samples = sorted(map(_sample, rows))
    ensemble = [r for r in samples if r.members]
    metadata = _support(samples)
    metadata["stack"] = _support(ensemble)
    model = dict(schema=1, metadata=metadata, publish_allowed=False)
    if not samples:
        return model

    grouped = defaultdict(lambda: [0., 0.])
    for r, w in _weighted(samples):
        totals = grouped[(*r.context, r.p)]
        totals[0] += w
        totals[1] += w*r.y
    positives = fsum(events for _, events in grouped.values())
    model["base_rate"] = (.5+positives)/(1+metadata["region_days"])
    model["bayes"] = _tree(grouped)
    # Limitar a alavancagem de um único erro quando o aplicativo informou 0% ou 100%.
    pairs = [(_logit(p)/SCALE, events/mass, mass) for (_, _, p), (mass, events) in grouped.items()]
    a, b = calibrate(pairs, penalty=2., center=(0., SCALE))
    if b < 0:  # ótimo restrito na fronteira, sem inverter a escala de risco
        a, b = calibrate(((0., y, w) for _, y, w in pairs))
    model["logistic"] = [a, b/SCALE]
    if ensemble:
        model["stack"] = hierarchical_stack(ensemble, lambda r: r.members)
    return model


def uncertainty(fitted, x):
    """Distribuição do parâmetro de chance calibrada, não do volume de chuva."""
    if "bayes" not in fitted:
        return {}
    node = fitted["bayes"]
    mass = node["mass"]
    for key in _path(x):
        node = node["children"].get(key) if node else None
        # Um contexto novo herda o padrão do pai com incerteza adicional.
        mass = node["mass"] if node else [POOL*m + (1-POOL)*p for m, p in zip(mass, PRIOR)]
    z = _logit(x["p"])
    values = [sigmoid((d, 1.), z) for d in SHIFTS]
    mean = dot(mass, values)

    def quantile(target):
        cumulative = 0.
        for value, weight in zip(values, mass):
            cumulative += weight
            if cumulative >= target:
                return value
        return values[-1]

    return dict(mean=mean, sd=dot(mass, [(v-mean)**2 for v in values])**.5,
                q05=quantile(.05), q95=quantile(.95))


def predict(fitted, x):
    """Estimar candidatos sem acessar o rótulo nem o horário da verificação."""
    if "bayes" not in fitted:
        return {}
    result = dict(base_rate=fitted["base_rate"], bayes=uncertainty(fitted, x)["mean"],
                  logistic=sigmoid(fitted["logistic"], _logit(x["p"])))
    members = _members(x)
    if members and "stack" in fitted:
        stack = fitted["stack"]
        group = stack["contexts"].get(x["region"] + "/" + x["lead"])
        weights = group["mean"] if group else [.7*w+.3/3 for w in stack["national"]["mean"]]
        # Preservar 0% e 100% unânimes e manter a mesma escala da média simples.
        result["stack"] = dot(weights, members) / sum(weights)
    return result
