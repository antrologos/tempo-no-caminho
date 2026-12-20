"""Comparação opcional em memória, de blocos de 12 h da Weather API diária."""
import getpass
import json
import sys
import time
from collections import Counter
from datetime import timedelta
from urllib.parse import urlencode
from urllib.request import Request, build_opener, HTTPRedirectHandler
from zoneinfo import ZoneInfo

from . import comparison, coverage, prospective, sources
from .collect import HOUR
from .science.archive import numeric, utc

DURATION = 12 * HOUR
# Margem de pelo menos uma hora antes do limite de cache diário do Google.
MAX_LIFETIME = 23 * HOUR
OBS_DELAY = 3 * HOUR
URL = "https://weather.googleapis.com/v1/forecast/days:lookup"


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def fetch(site, secret):
    params = {"location.latitude": site["latitude"], "location.longitude": site["longitude"],
              "unitsSystem": "METRIC", "days": 2, "pageSize": 2}
    req = Request(URL + "?" + urlencode(params), headers={"X-Goog-Api-Key": secret})
    with build_opener(NoRedirect()).open(req, timeout=10) as response:
        return json.loads(response.read(500_000))


def targets(sites, pairs, now):
    """Primeiro bloco local integral por estação. Os pontos brasileiros usam horas cheias."""
    plan = {}
    for pid, end in sorted(pairs):
        start = end-HOUR
        local = start.astimezone(ZoneInfo(sites[pid]["timezone"]))
        if (pid in plan or local.hour not in (7, 19) or local.minute or local.second or local.microsecond
                or start <= now or start + DURATION + OBS_DELAY >= now + MAX_LIFETIME):
            continue
        keys = [(pid, end + i*HOUR) for i in range(12)]
        if all(k in pairs for k in keys):
            plan[pid] = (start, "daytimeForecast" if local.hour == 7 else "nighttimeForecast", keys)
    return plan


def google_mm(payload, start, field):
    matches = []
    for day in payload["forecastDays"]:
        if field not in day:
            continue
        part = day[field]
        span = part["interval"]
        if utc(span["startTime"]) != start or utc(span["endTime"]) != start + DURATION:
            continue
        qpf = part.get("precipitation", {}).get("qpf", {})
        mm = numeric(qpf.get("quantity"), 0)
        if qpf.get("unit") == "MILLIMETERS" and mm is not None:
            matches.append(mm)
    return matches[0] if len(matches) == 1 else None


def secret_key():
    if not sys.stdin.isatty():
        raise PermissionError("use terminal local interativo")
    import warnings
    with warnings.catch_warnings():
        warnings.simplefilter("error", getpass.GetPassWarning)
        try:
            return getpass.getpass("Chave local da Weather API para até cinco pedidos com cobrança possível: ")
        except getpass.GetPassWarning:
            raise PermissionError("terminal sem entrada privada") from None


def evaluate(root, *, live=False, day=None):
    now = sources.now()
    pairs, first, summary = comparison.matched(root, now, day)
    sites = coverage.panel()
    plan = targets(sites, pairs, now) if now < first + comparison.SKEW else {}
    summary.update(interval_hours=12, planned_requests=len(plan), requests=0, verified=0)
    if not live or len(plan) < 2:
        return dict(summary, mode="offline_plan", ready=len(plan) >= 2)
    # Não enviar a chave, sequer a um servidor de redirecionamento, por engano.
    summary["notice"] = "Includes weather data from Google. " + prospective.NOTICE
    key = secret_key()
    if not key:
        raise ValueError("chave ausente")
    captured = {}
    begin = sources.now()
    t0 = time.monotonic()
    try:
        for pid, (start, field, keys) in plan.items():
            latest = min(start, first+comparison.SKEW)
            if not now <= begin <= sources.now() < latest:
                continue
            summary["requests"] += 1
            mm = google_mm(fetch(sites[pid], key), start, field)
            if mm is None or not begin <= sources.now() < latest:
                continue
            # A soma de medianas horárias é uma referência de volume acumulado,
            # não a mediana probabilística do total de doze horas.
            captured[pid] = dict(google_qpf=mm,
                                 sum_app_hourly_medians=sum(pairs[k]["app_median"] for k in keys),
                                 sum_wn3_hourly_means=sum(pairs[k]["wn3_mean"] for k in keys),
                                 sum_best_match=sum(pairs[k]["best_match"] for k in keys))
    finally:
        del key
    summary.update(mode="private_daily", captured=len(captured))
    if len(captured) < 2:
        return summary
    last = max(plan[pid][0] + DURATION for pid in captured)
    wait_until = last + OBS_DELAY
    print("Comparação privada em memória. Atualize a cópia das medições locais antes de "
          + sources.iso(wait_until) + ".", file=sys.stderr, flush=True)
    delay = (wait_until - sources.now()).total_seconds()
    if not 0 < delay < MAX_LIFETIME.total_seconds():
        return dict(summary, expired=True)
    time.sleep(delay)
    cutoff = sources.now()
    if (not wait_until <= cutoff < begin+MAX_LIFETIME
            or time.monotonic()-t0 >= MAX_LIFETIME.total_seconds()):
        return dict(summary, expired=True)
    actual = coverage.readings(root, sites, last, cutoff, Counter())
    sample = []
    for pid, values in captured.items():
        obs = [prospective.rain(actual.get(pid, {}).get(t, {})) for _, t in plan[pid][2]]
        if None not in obs:
            sample.append((values, sum(obs)))
    if sources.now() >= begin+MAX_LIFETIME or time.monotonic()-t0 >= MAX_LIFETIME.total_seconds():
        return dict(summary, expired=True)
    summary.update(verified=len(sample), missing_inmet=len(captured)-len(sample),
                   volumes=comparison.errors(sample, False))
    return summary
