"""Métricas puras, com denominadores explícitos. Só entram pares válidos."""

from math import isfinite


def ratio(num, denom):
    return num / denom if denom else None


def pinball(q, forecast, observed):
    """Perda para um quantil, na mesma unidade da observação."""
    if not 0 < q < 1:
        raise ValueError("Quantil fora do intervalo aberto (0,1)")
    return (q - (observed < forecast)) * (observed - forecast)


def crps(members, observed):
    """CRPS empírico para membros equiprováveis, sem alocar matriz quadrada."""
    x = sorted(members)
    n = len(x)
    if not n or not all(isfinite(v) for v in x):
        raise ValueError("Conjunto incompleto")
    correction = sum((2 * i + 1 - n) * v for i, v in enumerate(x))
    return sum(abs(v - observed) for v in x) / n - correction / (n * n)


class Scores:
    """Agregação incremental para evitar materializar toda a série de erros."""

    def __init__(self, threshold=None):
        self.threshold = threshold
        self.n = self.potential = self.forecasts = self.observed = 0
        self.tp = self.fp = self.fn = self.tn = 0
        self.se = self.ae = self.error = 0.0
        self.bins = [[0, 0.0, 0] for _ in range(10)] if threshold is not None else []

    def add(self, p, y):
        self.potential += 1
        self.forecasts += int(p is not None)
        self.observed += int(y is not None)
        if p is None or y is None:
            return
        if not isfinite(p) or not isfinite(y):
            raise ValueError("Par não finito")
        self.n += 1
        self.se += (p - y) ** 2
        self.ae += abs(p - y)
        self.error += p - y
        if self.threshold is None:
            return
        if not 0 <= p <= 1 or y not in (0, 1):
            raise ValueError("Probabilidade ou observação binária inválida")
        b = self.bins[min(int(p * 10), 9)]
        b[0] += 1
        b[1] += p
        b[2] += y
        if p >= self.threshold:
            self.tp += int(y)
            self.fp += int(not y)
        else:
            self.fn += int(y)
            self.tn += int(not y)

    def summary(self):
        out = dict(opportunities=self.potential, forecasts=self.forecasts,
                   observations=self.observed, n=self.n, coverage=ratio(self.n, self.potential),
                   forecast_coverage=ratio(self.forecasts, self.potential),
                   observation_coverage=ratio(self.observed, self.potential),
                   missing_both=self.potential-self.forecasts-self.observed+self.n)
        if self.threshold is None:
            return dict(out, mae=ratio(self.ae, self.n), bias=ratio(self.error, self.n))
        a, b, c, d = self.tp, self.fp, self.fn, self.tn
        resolution = reliability_error = gap = None
        if self.n:
            frequency = (a+c)/self.n
            resolution = sum(n*(sy/n-frequency)**2 for n, _, sy in self.bins if n)/self.n
            reliability_error = sum((sp-sy)**2/n for n, sp, sy in self.bins if n)/self.n
            gap = sum(abs(sp-sy) for n, sp, sy in self.bins if n)/self.n
        return dict(out, brier=ratio(self.se, self.n), threshold=self.threshold,
                    binned_resolution=resolution, binned_reliability_error=reliability_error,
                    mean_probability_bias=ratio(self.error, self.n), absolute_calibration_gap=gap,
                    hits=a, false_alarms=b, misses=c, correct_negatives=d, precision=ratio(a, a+b),
                    pod=ratio(a, a+c), far=ratio(b, a+b), csi=ratio(a, a+b+c),
                    reliability=[dict(lower=i/10, n=n, mean_prediction=sp/n, frequency=sy/n)
                                 for i, (n, sp, sy) in enumerate(self.bins) if n])


def evaluate(pairs, threshold=0.30):
    scores = Scores(threshold)
    for p, y in pairs:
        scores.add(p, y)
    return scores.summary()
