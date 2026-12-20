"""EMOS de média e variância com censura física. Núcleo sem dependência de SciPy."""
from math import erfc, pi, sqrt

import numpy as np


def bounds(field):
    if field == "relative_humidity_pct":
        return 0., 100.
    if field in ("wind_speed_kmh", "gust_kmh"):
        return 0., None
    return None, None


def cdf(x):
    return np.fromiter((.5 * erfc(t) for t in x / -sqrt(2)), dtype=float, count=len(x))


def gaussian(y, mu, sd, limits):
    """CRPS e derivadas em mu e sigma. Y está dentro do suporte físico.

    A CDF censurada coincide com a original no interior do intervalo.
    Removemos das caudas a integral de Phi² e suas derivadas, inclusive
    no caso de uma observação exatamente no ponto de massa.
    """
    z = (y - mu) / sd
    g = 1 - 2 * cdf(z)
    h = sqrt(2/pi) * np.exp(-.5*z*z) - 1/sqrt(pi)
    score = sd * (h - z*g)
    for sign, limit in zip((1, -1), limits):
        if limit is None:
            continue
        x = sign*(limit - mu)/sd
        p = cdf(x)
        a = sqrt(2/pi) * np.exp(-.5*x*x) * p - cdf(sqrt(2)*x)/sqrt(pi)
        score -= sd*(x*p*p + a)
        g += sign*p*p
        h -= a
    return score, g, h


def optimize(objective, theta, lower):
    """BFGS projetado em quatro dimensões, com busca de Armijo e teste KKT."""
    inv = np.eye(len(theta))
    loss, grad = objective(theta)
    for _ in range(150):
        fixed = (theta <= lower) & (grad >= 0)
        projected = np.where(fixed, 0., grad)
        if np.max(np.abs(projected)) < 1e-6:
            return theta
        direction = -inv @ projected
        direction[((theta <= lower) & (direction < 0)) | fixed] = 0.
        if grad @ direction >= -1e-12:
            direction = -projected
            inv = np.eye(len(theta))
        for _ in range(40):
            new = np.maximum(theta + direction, lower)
            step = new - theta
            cost, newgrad = objective(new)
            if grad @ step < 0 and cost <= loss + 1e-4*(grad @ step):
                break
            direction *= .5
        else:
            return None
        diff = newgrad - grad
        dot = diff @ step
        if dot > 1e-14:
            update = np.eye(len(theta)) - np.outer(step, diff)/dot
            inv = update @ inv @ update.T + np.outer(step, step)/dot
        theta, loss, grad = new, cost, newgrad
    return None


def fit(field, x, y):
    """Um ajuste nacional por variável e corte. A quinta coluna é sempre excluída."""
    members = x[:, :4]
    m = members.mean(axis=1)
    v = members.var(axis=1, ddof=1)
    center = float(m.mean())
    scale = max(1., float(m.std()))
    # Variância em unidades da variável e dispersão normalizada melhoram
    # o condicionamento quando a unidade muda de °C para km/h ou p.p.
    ref = max(.1, float(np.mean((y-m)**2))**.5)
    vm = max(.01, float(v.mean()))
    if np.ptp(m) < 1e-6 or np.ptp(v) < 1e-6 or np.ptp(y) < 1e-6:
        return None
    means = (m - center)/scale
    variance = v/vm
    limits = bounds(field)

    def objective(theta):
        a, b, c, d = theta
        mu = center + ref*(a + b*means)
        sd = ref*np.sqrt(c + d*variance)
        score, dm, ds = gaussian(y, mu, sd, limits)
        dv = ds*ref/(2*sd)
        grad = np.array([dm.mean(), (dm*means).mean(), dv.mean(), (dv*variance).mean()])
        return score.mean()/ref, grad

    floor = .01/(ref*ref)  # sigma >= 0,1 na unidade original
    init = np.array([0., scale/ref, max(.5, floor), .5])
    result = optimize(objective, init, np.array([-np.inf, 0., floor, 0.]))
    if result is None:
        return None
    a, b, c, d = result
    slope = b*ref/scale
    return dict(a=float(center*(1-slope) + ref*a), b=float(slope),
                c=float(c*ref*ref), d=float(d*ref*ref/vm))


def predict(x, params):
    members = x[:, :4]
    m = members.mean(axis=1)
    v = members.var(axis=1, ddof=1)
    return params["a"] + params["b"]*m, np.sqrt(params["c"] + params["d"]*v)
