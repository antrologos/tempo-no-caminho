"""Extrapolação experimental de três campos locais. Sem rede, relógio ou persistência em disco."""
from datetime import datetime, timedelta

import numpy as np

SIZE = 101
C = SIZE // 2
KM = 2.
MAX_KMH = 120.
AREA = np.s_[25:76, 25:76]
YX = np.indices((51, 51)) + 25


def _field(values):
    a = np.asarray(values)
    if a.shape != (SIZE, SIZE) or a.dtype.kind not in "iuf":
        return None
    if np.ma.isMaskedArray(values):
        a = values.astype(float).filled(np.nan)
    # Um valor inválido não pode produzir um zero de precipitação.
    return np.where(np.isfinite(a) & (a >= 0) & (a <= 500), a, np.nan).astype(float)


def _velocity(before, after, minutes, info):
    """Ajusta o deslocamento do quadro anterior para o posterior em pixels (linha, coluna)."""
    good = np.isfinite(after[AREA])
    info["coverage"] = float(good.mean())
    if info["coverage"] < .9:
        return None, "sparse_field"
    target = after[AREA][good]
    if np.count_nonzero(target >= .5) < 16 or np.std(np.log1p(target)) < .05:
        return None, "weak_signal"

    # Correlação na área central. A margem de 25 pixels supera todo deslocamento
    # avaliado. A convolução circular da FFT nunca traz dados da borda oposta.
    mask = np.zeros_like(after)
    mask[AREA] = good
    a = np.log1p(np.nan_to_num(before))
    b = np.log1p(np.nan_to_num(after)) * mask
    # 108 = 2² × 3³ evita a transformação de tamanho primo (101).
    shape = (108, 108)

    def fft(fields):
        return np.fft.rfft2(fields, s=shape, axes=(-2, -1))

    left = fft(np.stack((np.isfinite(before), a, a*a))).conj()
    right = fft(np.stack((mask, b, b*b)))
    r = int(np.ceil(MAX_KMH * minutes / (60*KM))) + 3
    axis = np.arange(-r, r+1)
    dy, dx = np.meshgrid(axis, axis, indexing="ij")
    products = left[[0, 2, 0, 1]] * right[[0, 0, 2, 1]]
    overlap, aa, bb, ab = np.fft.irfft2(products, s=shape, axes=(-2, -1))[:, dy, dx]
    valid = (overlap >= .9 * good.size) & (bb >= .9 * np.sum(b*b))
    if not valid.any():
        return None, "sparse_field"
    cost = np.where(valid, 1 - 2 * ab / np.maximum(aa+bb, 1e-10), np.inf)
    i, j = np.unravel_index(np.argmin(cost), cost.shape)
    best = float(max(0., cost[i, j]))
    info["mismatch"] = best
    if best > .25:
        return None, "poor_match"
    if np.any((cost <= best+.01) & ((dy-axis[i])**2 + (dx-axis[j])**2 >= 9)):
        return None, "ambiguous_motion"
    if i in (0, 2*r) or j in (0, 2*r):
        return None, "excess_speed"

    def refine(a, b, c):
        if b < 1e-9 or not np.isfinite(a+c) or a+c-2*b < 1e-9:
            return 0.
        return .5 * (a-c)/(a+c-2*b)

    offset = np.array([axis[i]+refine(*cost[i-1:i+2, j]),
                       axis[j]+refine(*cost[i, j-1:j+2])])
    speed = float(np.linalg.norm(offset) * KM * 60 / minutes)
    info.update(speed_kmh=speed, east_px=float(offset[1]), north_px=-float(offset[0]))
    if speed > MAX_KMH:
        return None, "excess_speed"
    if np.linalg.norm(offset) < .5:
        return None, "no_motion"
    return offset / minutes, None


def _sample(field, y, x):
    """Interpolação bilinear estrita. Todo vizinho de peso positivo precisa existir."""
    inside = (y >= 0) & (x >= 0) & (y <= SIZE-1) & (x <= SIZE-1)
    y, x = np.clip(y, 0, SIZE-1), np.clip(x, 0, SIZE-1)
    i, j = np.minimum(y.astype(int), SIZE-2), np.minimum(x.astype(int), SIZE-2)
    u, v = y-i, x-j
    out = np.zeros_like(y)
    for a, b, w in ((i, j, (1-u)*(1-v)), (i+1, j, u*(1-v)),
                    (i, j+1, (1-u)*v), (i+1, j+1, u*v)):
        out += np.where(w > 0, field[a, b]*w, 0.)
    return np.where(inside, out, np.nan)


def _amount(field, velocity, lead, minutes):
    # Extremos para garantir suporte. Integral de pontos médios de um minuto.
    times = lead + np.r_[0., np.arange(minutes)+.5, minutes]
    y, x = C - velocity[:, None] * times
    if np.max(np.abs(np.r_[y, x]-C)) > C:
        return None, "outside_grid"
    rates = _sample(field, y, x)
    if not np.isfinite(rates).all():
        return None, "missing_path"
    return float(rates[1:-1].mean() * (minutes/60)), None


def forecast(frames, start):
    """Acumulado em mm no intervalo UTC [start, start+1h). Velocidade em pixels/min."""
    return forecast_intervals(frames, [(start, 60)], hourly=True)[0]


def forecast_interval(frames, start, minutes):
    """Integral prospectiva a partir de um instante UTC, sem arredondar para hora cheia."""
    return forecast_intervals(frames, [(start, minutes)])[0]


def forecast_intervals(frames, intervals, *, hourly=False):
    """Ajuste único para janelas independentes. Uma trajetória longa pode sair da grade."""
    def utc(t):
        return isinstance(t, datetime) and t.utcoffset() == timedelta(0)

    times = [t for t, _ in frames] if frames else []
    fit = None
    results = []
    for start, minutes in intervals:
        if type(minutes) is not int or minutes not in (15, 30, 60, 120):
            raise ValueError("Duração de previsão inválida")
        result = dict(mm=None, persistence_mm=None, diagnostics={})
        if not times or len(times) > 3:
            results.append(dict(result, status="frame_count"))
            continue
        if (not utc(start) or (hourly and start.minute) or start.second or start.microsecond
                or not all(map(utc, times)) or any(a >= b for a, b in zip(times, times[1:]))):
            results.append(dict(result, status="invalid_time"))
            continue
        lead = (start-times[-1]).total_seconds()/60
        result["diagnostics"]["lead_minutes"] = lead
        if not 0 <= lead <= 90:
            results.append(dict(result, status="lead_out_of_range"))
            continue
        if fit is None:
            fit = _fit(frames, times)
        status, diag, rate, latest, velocity = fit
        result["diagnostics"].update(diag)
        if rate is not None:
            result["persistence_mm"] = rate * (minutes/60)
        if status == "ok":
            result = _integrate(result, latest, velocity, lead, minutes)
        else:
            result["status"] = status
        results.append(result)
    return results


def _fit(frames, times):
    rate, diag = None, {}

    def done(status):
        return status, diag, rate, None, None

    latest = _field(frames[-1][1])
    if latest is None:
        return done("invalid_grid")
    if (not np.isfinite(latest[C, C]) or
            np.count_nonzero(np.isfinite(latest[C-1:C+2, C-1:C+2])) < 8):
        return done("missing_center")
    rate = float(latest[C, C])
    if len(frames) < 3:
        return done("frame_count")
    a, b = (_field(values) for _, values in frames[:-1])
    if a is None or b is None:
        return done("invalid_grid")
    dt1, dt2 = [(t-s).total_seconds()/60 for s, t in zip(times, times[1:])]
    diag["cadence_minutes"] = [dt1, dt2]
    if min(dt1, dt2) < 5 or max(dt1, dt2) > 15 or max(dt1, dt2) > 1.2*min(dt1, dt2):
        return done("irregular_cadence")

    # O terceiro quadro fica reservado. Nenhum ajuste usa o terceiro para
    # selecionar a velocidade responsável pelo escore ou pelo acumulado central.
    diag["motion"] = {}
    velocity, error = _velocity(a, b, dt1, diag["motion"])
    if error:
        return done(error)
    prediction = _sample(b, *(YX - velocity[:, None, None]*dt2))
    observed, persistence = latest[AREA], b[AREA]
    good = np.isfinite(prediction) & np.isfinite(observed) & np.isfinite(persistence)
    diag["validation_coverage"] = float(good.mean())
    wet = (observed >= .5) | (persistence >= .5) | (prediction >= .5)
    if good.mean() < .9 or (good & wet).sum() < .9*wet.sum():
        return done("sparse_validation")
    error = float(np.mean(np.abs(observed[good]-prediction[good])))
    baseline = float(np.mean(np.abs(observed[good]-persistence[good])))
    diag.update(mae_mm_h=error, persistence_mae_mm_h=baseline)
    if baseline <= 0 or error >= .85*baseline:
        return done("failed_validation")
    # Uma célula distante pode dominar a área maior mesmo quando a chuva
    # perto do centro se move de outro modo. Não aceitar deterioração local.
    local = np.s_[20:31, 20:31]
    valid = good[local]
    if not good[25, 25] or valid.mean() < .9:
        return done("sparse_local_validation")
    local_error = float(np.mean(np.abs(observed[local][valid]-prediction[local][valid])))
    local_base = float(np.mean(np.abs(observed[local][valid]-persistence[local][valid])))
    diag.update(local_mae_mm_h=local_error, local_persistence_mae_mm_h=local_base)
    if local_error > local_base + 1e-9:
        return done("failed_local_validation")
    diag["check_motion"] = {}
    check, reason = _velocity(b, latest, dt2, diag["check_motion"])
    if reason:
        return done(reason)
    difference = float(np.linalg.norm((check-velocity)*dt2))
    diag["motion_change_px"] = difference
    if difference > max(1., .35*np.linalg.norm(velocity)*dt2) or check @ velocity <= 0:
        return done("unstable_motion")

    return "ok", diag, rate, latest, velocity


def _integrate(result, latest, velocity, lead, minutes):
    diag = result["diagnostics"]

    def done(status):
        return dict(result, status=status)

    amount, reason = _amount(latest, velocity, lead, minutes)
    if reason:
        return done(reason)
    result["mm"] = amount
    # Perturbar a velocidade para mostrar sensibilidade, sem atribuir probabilidade.
    radius = max(.5, diag["motion_change_px"])/diag["cadence_minutes"][1]
    cases = [amount]
    for shift in np.array([[1, 0], [-1, 0], [0, 1], [0, -1]]):
        v = velocity + radius*shift
        if np.linalg.norm(v)*60*KM <= MAX_KMH:
            value, _ = _amount(latest, v, lead, minutes)
            if value is not None:
                cases.append(value)
    diag.update(scenarios=len(cases), sensitivity_mm=[min(cases), max(cases)]
                if len(cases) == 5 else None)
    return done("ok")
