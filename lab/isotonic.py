"""Dois calibradores exploratórios de pares já selecionados, sem publicação.

O chamador separa os eventos e as datas de treino e teste, remove duplicatas e
define a unidade amostral. Cada par pesa 1. O tamanho da amostra não representa
o número de tempestades independentes. Os mínimos fixos abaixo só impedem
ajustes degenerados ou muito pequenos. Não validam a qualidade da calibração.
"""
from bisect import bisect_right
from collections import defaultdict

from .science.models import calibrate, predict as sigmoid
from .shadow_models import SCALE, _logit

MIN_PAIRS = 30
MIN_PER_CLASS = 5
FLOOR = .005


def _valid(p):
    # Também exclui NaN, infinitos, booleanos e texto.
    return type(p) in (int, float) and 0 <= p <= 1


def _prepare(pairs, method):
    groups = defaultdict(lambda: [0, 0])
    n = events = 0
    for index, pair in enumerate(pairs):
        try:
            p, y = pair
        except (TypeError, ValueError) as err:
            raise ValueError(f"Par inválido no índice {index}") from err
        if not _valid(p) or type(y) not in (int, float, bool) or y not in (0, 1):
            raise ValueError(f"Probabilidade ou ocorrência inválida no índice {index}")
        n += 1
        events += int(y)
        group = groups[float(p)]
        group[0] += 1
        group[1] += int(y)
    blocked = [key for key, ok in (("n", n >= MIN_PAIRS), ("events", events >= MIN_PER_CLASS),
                                   ("non_events", n-events >= MIN_PER_CLASS),
                                   ("distinct", len(groups) >= 2)) if not ok]
    model = dict(method=method, n=n, events=events, distinct=len(groups),
                 status="insufficient_support" if blocked else "ok",
                 blocked_by=blocked, publish_allowed=False)
    return model, sorted(groups.items())


def fit(pairs):
    """PAVA com empates agrupados e pesos iguais por par, sob perda de Brier.

    O agrupamento de patamares contíguos considera as frequências originais.
    Recortar a solução isotônica ao intervalo fixo [0,005, 0,995] preserva a
    ordem e minimiza a mesma perda com esses limites, evitando certezas absolutas.
    """
    model, groups = _prepare(pairs, "isotonic")
    if model["blocked_by"]:
        return model
    blocks = []
    for p, (n, events) in groups:
        lo = p
        # Comparar frações por produtos inteiros. Um empate vira patamar único.
        while blocks:
            previous_lo, _, previous_n, previous_events = blocks[-1]
            if previous_events*n < events*previous_n:
                break
            blocks.pop()
            lo = previous_lo
            n += previous_n
            events += previous_events
        blocks.append((lo, p, n, events))
    model["blocks"] = [dict(lo=lo, hi=hi, n=n, events=events,
                            value=min(1-FLOOR, max(FLOOR, events/n)))
                       for lo, hi, n, events in blocks]
    return model


def fit_logistic(pairs):
    """Comparador com a parametrização do shadow e o mesmo peso por par do PAVA."""
    model, groups = _prepare(pairs, "logistic")
    if model["blocked_by"]:
        return model
    inputs = [(_logit(p)/SCALE, events/n, n) for p, (n, events) in groups]
    a, b = calibrate(inputs, penalty=2., center=(0., SCALE))
    if b < 0:
        # Restrição de monotonicidade. Reajustar o intercepto na fronteira b=0.
        a, b = calibrate(((0., rate, n) for _, rate, n in inputs))
    model["coefficients"] = [a, b/SCALE]
    return model


def predict(model, probability):
    """Interpolar apenas nos vãos entre patamares e estender as pontas por constantes."""
    if probability is None or model["status"] == "insufficient_support":
        return None
    if not _valid(probability):
        raise ValueError("Probabilidade fora do intervalo [0, 1]")
    if model["status"] != "ok" or model["method"] not in ("isotonic", "logistic"):
        raise ValueError("Ajuste incompatível")
    if model["method"] == "logistic":
        return sigmoid(model["coefficients"], _logit(probability))
    blocks = model["blocks"]
    i = bisect_right(blocks, probability, key=lambda block: block["lo"])
    if i == 0:
        return blocks[0]["value"]
    left = blocks[i-1]
    if i == len(blocks) or probability <= left["hi"]:
        return left["value"]
    right = blocks[i]
    t = (probability-left["hi"])/(right["lo"]-left["hi"])
    return min(right["value"], left["value"] + t*(right["value"]-left["value"]))
