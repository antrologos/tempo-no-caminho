"""Ensaio prospectivo de um alvo por vez. Não modifica o motor nem publica pesos."""
from __future__ import annotations

from collections import Counter, defaultdict
from datetime import date, datetime, timezone
from functools import lru_cache
from math import isfinite
from random import Random

from .science.metrics import ratio

PROTOCOL = "br-rain-v1"
EXPLORE = date(2026, 12, 21)
START = date(2027, 3, 29)
END = date(2027, 9, 27)
REVIEW_AT = datetime(2027, 10, 4, tzinfo=timezone.utc)
CANDIDATES = ("bayes", "logistic", "stack")
REFERENCES = ("app", "base_rate", "equal")
REGIONS = frozenset(("Norte", "Nordeste", "Centro-Oeste", "Sudeste", "Sul"))
# Três alvos fixos. Não reduzir o número de testes após observar ausências.
CONTRASTS = 3 * len(CANDIDATES) * len(REFERENCES)
ALERT = .30


@lru_cache(maxsize=1024)
def _date(value):
    day = date.fromisoformat(value)
    if day.isoformat() != value:
        raise ValueError("dia alvo deve usar AAAA-MM-DD")
    return day


def _valid(p):
    return type(p) in (int, float) and 0 <= p <= 1 and isfinite(p)


@lru_cache(maxsize=4)
def _draws(n, confirm):
    # Reaproveitar os mesmos sorteios nos contrastes com a mesma quantidade
    # de semanas. Bytes são suficientes para as 14 ou 26 semanas do protocolo.
    rng = Random(20261221)
    return tuple(bytes(rng.choices(range(n), k=n)) for _ in range(40000 if confirm else 2000))


def _intervals(weeks, confirm):
    """Razão de somas em blocos semanais fixos. Todos os locais viajam juntos."""
    if len(weeks) < 8:
        return None, None
    sizes, differences = zip(*(weeks[k] for k in sorted(weeks)))
    estimates = []
    for sample in _draws(len(weeks), confirm):
        n = diff = 0
        for i in sample:
            n += sizes[i]
            diff += differences[i]
        estimates.append(diff/n)
    estimates.sort()

    def interval(alpha):
        k = int(len(estimates)*alpha/2)
        return [estimates[k], estimates[-1-k]]

    return interval(.05), interval(.05/CONTRASTS) if confirm else None


class _Pair:
    def __init__(self):
        self.n = self.events = self.misses = self.false = self.misses_ref = self.false_ref = 0
        self.loss = self.ref = 0.
        self.weeks = defaultdict(lambda: [0, 0.])

    def add(self, week, p, q, y):
        self.n += 1
        self.events += y
        if y:
            self.misses += p < ALERT
            self.misses_ref += q < ALERT
        else:
            self.false += p >= ALERT
            self.false_ref += q >= ALERT
        a, b = (p-y)**2, (q-y)**2
        self.loss += a
        self.ref += b
        block = self.weeks[week]
        block[0] += 1
        block[1] += a-b

    def describe(self, confirm=False, *, intervals=True):
        ci, adjusted = _intervals(self.weeks, confirm) if intervals else (None, None)
        return dict(n=self.n, events=self.events, blocks=len(self.weeks),
                    brier=ratio(self.loss, self.n), brier_ref=ratio(self.ref, self.n),
                    delta_brier=ratio(self.loss-self.ref, self.n), ci95=ci, ci_adjusted=adjusted,
                    hits=self.events-self.misses, hits_ref=self.events-self.misses_ref,
                    false_alarms=self.false, false_alarms_ref=self.false_ref,
                    misses=self.misses, misses_ref=self.misses_ref,
                    miss_rate=ratio(self.misses, self.events),
                    false_alarm_ratio=ratio(self.false, self.events-self.misses+self.false))


class _Sample:
    """Mantém os pontos e os dias de evento distintos em cada recorte."""

    def __init__(self, national=False):
        self.n = self.events = 0
        self.sites, self.wet_sites = Counter(), Counter()
        self.weeks, self.wet_days, self.dry_days = defaultdict(set), set(), set()
        self.regions = set()
        refs = (*REFERENCES, "dry") if national else ("app",)
        self.pairs = {key: {ref: _Pair() for ref in refs} for key in CANDIDATES}

    def add(self, day, point, region, y, predictions):
        week = (day.toordinal()-1)//7  # segunda-feira UTC
        self.n += 1
        self.events += y
        self.regions.add(region)
        self.sites[point] += 1
        self.weeks[week].add(day)
        if y:
            self.wet_sites[point] += 1
            self.wet_days.add(day)
        else:
            self.dry_days.add(day)
        for name, comparisons in self.pairs.items():
            candidate = predictions.get(name)
            if candidate is None:
                continue
            for key, pair in comparisons.items():
                ref = predictions.get(key)
                if ref is not None:
                    pair.add(week, candidate, ref, y)

    def support(self, confirm, *, national=False):
        days = len(self.wet_days | self.dry_days)
        top = ratio(max(self.sites.values(), default=0), self.n)
        wet_top = ratio(max(self.wet_sites.values(), default=0), self.events)
        checks = dict(
            few_pairs=self.n < (1000 if national else 100),
            few_days=days < (56 if national else 20),
            few_blocks=len(self.weeks) < (8 if national else 4),
            few_points=len(self.sites) < (10 if national else 2),
            few_event_points=len(self.wet_sites) < (5 if national else 2),
            few_cases=min(self.events, self.n-self.events) < (50 if national else 10),
            few_days_per_class=min(len(self.wet_days), len(self.dry_days)) < (12 if national else 4),
            concentrated=(top is None or top > (.25 if national else .65)
                          or wet_top is None or wet_top > (.35 if national else .80)),
        )
        if national:
            checks["missing_region"] = self.regions != REGIONS
            if confirm:
                checks["incomplete_window"] = (len(self.weeks) != 26
                                                or any(len(days) < 5 for days in self.weeks.values()))
        return dict(n=self.n, events=self.events, days=days, blocks=len(self.weeks),
                    event_days=len(self.wet_days), dry_days=len(self.dry_days),
                    points=len(self.sites), event_points=len(self.wet_sites), regions=len(self.regions),
                    max_point_share=top, max_event_share=wet_top,
                    blocked_by=[name for name, bad in checks.items() if bad])

    def counts(self, key):
        pair = self.pairs[key]["app"]
        # A diferença de perdas é zero nos pares em que se usaria o aplicativo.
        return dict(n=pair.n, opportunities=self.n, coverage=ratio(pair.n, self.n),
                    abstentions=self.n-pair.n, abstained_events=self.events-pair.events,
                    delta_brier_with_app_fallback=ratio(pair.loss-pair.ref, self.n))

    def slice(self, key, confirm):
        return dict(**self.counts(key), support=self.support(confirm),
                    **{k: v for k, v in self.pairs[key]["app"].describe(intervals=False).items()
                       if k not in ("n", "ci95", "ci_adjusted")})


def _adverse(c):
    return (c["misses"] > c["misses_ref"] or c["false_alarms"] > c["false_alarms_ref"]
            or (c["delta_brier"] is not None and c["delta_brier"] > 0))


def _describe(total, regions, leads, confirm):
    support = total.support(confirm, national=True)
    candidates = {}
    for key in CANDIDATES:
        comps = {ref: pair.describe(confirm and ref in REFERENCES)
                 for ref, pair in total.pairs[key].items()}
        by_region = {r: s.slice(key, confirm) for r, s in sorted(regions.items())}
        by_lead = {h: s.slice(key, confirm) for h, s in sorted(leads.items())}
        blockers = list(support["blocked_by"])
        if comps["app"]["n"] != total.n:
            blockers.append("abstentions")
        if _adverse(comps["app"]):
            blockers.append("worse_than_app")
        for dim, slices in (("region", by_region), ("lead", by_lead)):
            if any(s["support"]["blocked_by"] for s in slices.values()):
                blockers.append("insufficient_"+dim)
            if any(_adverse(s) for s in slices.values()):
                blockers.append("worse_by_"+dim)
        for ref in REFERENCES:
            c = comps[ref]
            if not total.n or c["n"] < .95*total.n:
                blockers.append("coverage_"+ref)
            if confirm and (not c["ci_adjusted"] or c["ci_adjusted"][1] >= 0):
                blockers.append("uncertain_"+ref)
        candidates[key] = dict(**total.counts(key), comparisons=comps,
                               by_region=by_region, by_lead=by_lead, blocked_by=blockers,
                               request_scientific_review=confirm and not blockers)
    requested = any(c["request_scientific_review"] for c in candidates.values())
    status = ("insufficient_support" if support["blocked_by"] else "descriptive_only" if not confirm
              else "scientific_review" if requested else "inconclusive")
    return dict(status=status, support=support, candidates=candidates,
                request_scientific_review=requested, publish_allowed=False)


class Review:
    """Acumula as medidas de um alvo sem guardar as linhas individuais."""

    def __init__(self, *, as_of=None, protocol=PROTOCOL):
        if protocol != PROTOCOL:
            raise ValueError("protocolo incompatível")
        if as_of is not None:
            if as_of.utcoffset() is None:
                raise ValueError("corte sem fuso horário")
            as_of = as_of.astimezone(timezone.utc)
        self.as_of = as_of
        self.unlock = as_of == REVIEW_AT
        self.sets = [(_Sample(True), defaultdict(_Sample), defaultdict(_Sample)) for _ in range(2)]
        self.identities = {}

    def add(self, row):
        day = _date(row["day"])
        if day < EXPLORE or day >= END or (day >= START and not self.unlock):
            return
        if self.as_of and (day > self.as_of.date() or
                           (day == self.as_of.date() and self.as_of.time() == datetime.min.time())):
            return
        if row.get("protocol", PROTOCOL) != PROTOCOL:
            raise ValueError("lote de outro protocolo")
        point, region, lead = row["point"], row["region"], row["lead"]
        if (not all(isinstance(x, str) and x.strip() for x in (point, region, lead))
                or self.identities.setdefault(point, region) != region):
            raise ValueError("identidade de estação, região ou antecedência inválida")
        y, p = row["y"], row["p"]
        if not _valid(p) or y not in (0, 1):
            raise ValueError("probabilidade do aplicativo ou evento inválido")
        values = dict(row["preds"])
        if any(v is not None and not _valid(v) for v in values.values()):
            raise ValueError("probabilidade experimental inválida")
        if values.get("dry") not in (0, None) or "app" in values:
            raise ValueError("referência inválida")
        values.update(app=p, dry=0.)
        total, regions, leads = self.sets[int(day >= START)]
        for sample in (total, regions[region], leads[lead]):
            sample.add(day, point, region, int(y), values)

    def finish(self):
        late = self.as_of and self.as_of > REVIEW_AT
        confirmation = dict(start=START.isoformat(), end_exclusive=END.isoformat(),
                            review_at=REVIEW_AT.isoformat(), contrasts=CONTRASTS, alpha=.05,
                            publish_allowed=False, request_scientific_review=False,
                            status="requires_frozen_cut" if late else "locked")
        if self.unlock:
            confirmation.update(_describe(*self.sets[1], True))
        result = _describe(*self.sets[0], False)
        result.update(protocol=PROTOCOL, start=EXPLORE.isoformat(), end_exclusive=START.isoformat(),
                      threshold=ALERT, confirmation=confirmation,
                      request_scientific_review=confirmation["request_scientific_review"])
        return result


def review(rows, *, as_of=None, protocol=PROTOCOL):
    """Avalia um alvo. O chamador congela decisões, observações e versões no corte.

    Uma linha por estação e hora com probabilidade do aplicativo e evento observado.
    Sem o corte UTC exato, nem sequer calcular os resultados da confirmação.
    """
    evaluation = Review(as_of=as_of, protocol=protocol)
    for row in rows:
        evaluation.add(row)
    return evaluation.finish()
