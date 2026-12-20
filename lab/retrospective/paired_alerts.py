"""Comparação pareada de probabilidades e de avisos nas mesmas estações e horas."""
import hashlib

import numpy as np

from .study import score


ANCHOR = int(np.datetime64("2026-01-05T00", "h").astype(np.int64))
BLOCK_HOURS = 14 * 24
REPLICATES = 4000
SEED = 20261220


def _equal_alerts(original, combo, init, lead, site):
    """Repete a quantidade de avisos de cada rodada e prazo sem receber observações."""
    order = np.lexsort((site, lead, init))
    left, right = order[:-1], order[1:]
    same = (init[left] == init[right]) & (lead[left] == lead[right])
    if np.any(same & (site[left] == site[right])):
        raise ValueError("Estação repetida na mesma rodada e prazo")
    selected = np.zeros(len(order), dtype=bool)
    boundary_ties = 0
    for group in np.split(order, np.flatnonzero(~same) + 1):
        k = np.count_nonzero(original[group])
        if k == 0:
            continue
        if k == len(group):
            selected[group] = True
            continue
        risk = combo[group]
        boundary = np.partition(risk, -k)[-k]
        above = group[risk > boundary]
        selected[above] = True
        tied = group[risk == boundary]
        slots = k - len(above)
        if len(tied) > slots:
            boundary_ties += 1

            def tie_key(row):
                key = f"{init[row]}/{lead[row]}/{site[row]}".encode("ascii")
                return hashlib.sha256(key).digest()

            tied = sorted(tied, key=tie_key)[:slots]
        selected[tied] = True
    return selected, boundary_ties


def _bootstrap(block, size, draw, changes, errors):
    """Reamostra blocos inteiros. Cada réplica mantém o pareamento das decisões."""
    totals = np.column_stack([size] + [np.bincount(block, weights=v) for v in (*changes, errors)])
    sample = totals[draw].sum(axis=1)
    rates = sample[:, 1:] / sample[:, :1]
    # Bonferroni para dois desfechos primários. O Brier é secundário.
    false, misses = np.quantile(rates[:, :2] * 1000, [.0125, .9875], axis=0).T
    return dict(false_per_1000=false.tolist(), misses_per_1000=misses.tolist(),
                brier=np.quantile(rates[:, 2], [.025, .975]).tolist())


def evaluate(y, base, combo, init, lead, site, cutoff=.30, intervals=True, candidate_cutoff=None):
    """Recebe vetores do mesmo subgrupo, com inicializações em horas Unix UTC.

    As diferenças são candidato menos referência. A ordenação por risco muda
    apenas os avisos. O Brier sempre usa as probabilidades originais.
    """
    arrays = [np.asarray(v) for v in (y, base, combo, init, lead, site)]
    y, base, combo, init, lead, site = arrays
    if y.ndim != 1 or any(v.shape != y.shape for v in arrays):
        raise ValueError("Vetores unidimensionais de mesmo tamanho esperados")
    if not len(y):
        return None
    if (y.dtype.kind != "b" or any(v.dtype.kind not in "iu" for v in (init, lead, site))
            or (lead <= 0).any() or (site < 0).any() or not 0 <= cutoff <= 1):
        raise ValueError("Desfecho, rodada, prazo, estação ou corte inválido")
    base = base.astype(float, copy=False)
    combo = combo.astype(float, copy=False)
    ref = score(y, base, cutoff)
    if candidate_cutoff is None:
        candidate_cutoff = cutoff
    if not 0 <= candidate_cutoff <= 1:
        raise ValueError("Corte da combinação fora da faixa de probabilidade")
    candidate = score(y, combo, candidate_cutoff)
    original = base >= cutoff
    proposed = combo >= candidate_cutoff
    ref["alerts"] = int(original.sum())
    candidate["alerts"] = int(proposed.sum())
    selected, ties = _equal_alerts(original, combo, init, lead, site)
    equal = dict(candidate, alerts=ref["alerts"], boundary_ties=ties,
                 hits=int((y & selected).sum()), false=int((~y & selected).sum()),
                 misses=int((y & ~selected).sum()), correct_dry=int((~y & ~selected).sum()))

    # A origem não muda quando o subgrupo perde a primeira semana.
    _, block = np.unique((init.astype(np.int64) - ANCHOR) // BLOCK_HOURS, return_inverse=True)
    size = np.bincount(block)
    draw = None
    if intervals and len(size) >= 6:
        draw = np.random.default_rng(SEED).integers(0, len(size), (REPLICATES, len(size)))
        errors = (combo - y)**2 - (base - y)**2

    def delta(alerts, metrics):
        removed = original & ~alerts
        added = ~original & alerts
        ci = None
        if draw is not None:
            difference = alerts.astype(np.int8) - original
            ci = _bootstrap(block, size, draw, (difference * ~y, -difference * y), errors)
        return dict(false=metrics["false"] - ref["false"], misses=metrics["misses"] - ref["misses"],
                    brier=metrics["brier"] - ref["brier"], rescued=int((added & y).sum()),
                    lost=int((removed & y).sum()), avoided_false=int((removed & ~y).sum()),
                    added_false=int((added & ~y).sum()), blocks=len(size), ci=ci)

    return dict(n=len(y), wet=ref["wet"], base=ref, combo=candidate, equal=equal,
                delta=delta(proposed, candidate), delta_equal=delta(selected, equal))
