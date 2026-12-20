"""Uma consulta efêmera à Weather API por local. Sem cache, arquivos ou repetições.

Contrato do Google para PrecipitationSegment
https://developers.google.com/maps/documentation/weather/reference/rest/v1/forecast.minutes/lookup
"""
from datetime import datetime, timedelta, timezone
from http.client import HTTPException
import json
import math
import re
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import HTTPRedirectHandler, Request, build_opener

from . import sources


URL = "https://weather.googleapis.com/v1/forecast/minutes:lookup"
MAX_BYTES = 500_000
# Painel fixo, sem escolher estações pela chuva prevista ou observada.
PANEL = (("Norte", "SBEG"), ("Nordeste", "SBRF"), ("Centro-Oeste", "SBBR"),
         ("Sudeste", "SBGL"), ("Sul", "SBCT"))
WET = ("RAIN", "SNOW", "HAIL")
INTENSITIES = ("MID_LIGHT", "LIGHT", "MID_MODERATE", "MODERATE", "MID_HEAVY", "HEAVY")
HORIZONS = (15, 30, 60, 120)
FAILURE_LABELS = {
    "http_400": "HTTP 400", "http_401": "HTTP 401", "http_403": "HTTP 403",
    "http_404": "HTTP 404", "http_429": "HTTP 429", "http_4xx": "Outros HTTP 4xx",
    "http_5xx": "HTTP 5xx", "http_other": "Outros códigos HTTP",
    "network": "Rede ou interrupção da leitura", "invalid": "Resposta inválida",
    "config": "Configuração inválida", "late": "Resposta fora da janela",
}


def sites():
    """Um aeroporto de cada macrorregião, nas coordenadas do painel do laboratório."""
    points = sources.points()
    result = []
    for region, code in PANEL:
        matches = [p for p in points if p["station_id"] == code]
        if len(matches) != 1 or matches[0]["region"] != region or matches[0]["role"] != "station":
            raise ValueError("Painel de aeroportos incompatível")
        result.append({k: matches[0][k] for k in ("station_id", "latitude", "longitude", "altitude_m")})
    return result


class _NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def _distinct(items):
    obj = dict(items)
    if len(obj) != len(items):
        raise ValueError("Campos duplicados")
    return obj


def _number(value):
    return type(value) is int or (type(value) is float and math.isfinite(value))


def _http_failure(code):
    if not isinstance(code, int):
        return "http_other"
    if code in (400, 401, 403, 404, 429):
        return f"http_{int(code)}"
    if 400 <= code < 500:
        return "http_4xx"
    if 500 <= code < 600:
        return "http_5xx"
    return "http_other"


def fetch(site, secret, *, failures=None):
    """Uma página em memória. Falhas não propagam corpo, cabeçalho nem exceção."""
    return _request(site, secret, URL, {}, failures)


def daily(site, secret, *, days=1, failures=None):
    if days not in (1, 2):
        raise ValueError("Até dois dias por página")
    return _request(site, secret, "https://weather.googleapis.com/v1/forecast/days:lookup",
                    {"days": days, "pageSize": days, "unitsSystem": "METRIC"}, failures)


def _request(site, secret, endpoint, params, failures):
    def fail(reason):
        if failures is not None:
            failures[reason] = failures.get(reason, 0) + 1
        return None

    if (not isinstance(secret, str) or not re.fullmatch(r"[!-~]+", secret)
            or not isinstance(site, dict)):
        return fail("config")
    lat, lon = site.get("latitude"), site.get("longitude")
    if not (_number(lat) and -90 <= lat <= 90 and _number(lon) and -180 <= lon <= 180):
        return fail("config")
    try:
        query = urlencode({"location.latitude": lat, "location.longitude": lon, **params})
        req = Request(endpoint + "?" + query, headers={"Cache-Control": "no-store"})
        req.add_unredirected_header("X-Goog-Api-Key", secret)
        with build_opener(_NoRedirect()).open(req, timeout=10) as response:
            if response.status != 200:
                return fail(_http_failure(response.status))
            raw = response.read(MAX_BYTES+1)
        if len(raw) > MAX_BYTES:
            return fail("invalid")
        obj = json.loads(raw, object_pairs_hook=_distinct)
        return obj if isinstance(obj, dict) else fail("invalid")
    except HTTPError as error:
        error.close()
        return fail(_http_failure(error.code))
    except (HTTPException, OSError):
        return fail("network")
    except (ValueError, KeyError, TypeError, OverflowError, RecursionError):
        return fail("invalid")


def _instant(text):
    """RFC 3339 com fuso explícito, sem arredondar nanossegundos na fronteira."""
    if not isinstance(text, str):
        raise ValueError("Instante ausente")
    match = re.fullmatch(
        r"(\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d)(?:\.(\d{1,9}))?(Z|[+-](?:[01]\d|2[0-3]):[0-5]\d)", text)
    if not match:
        raise ValueError("Instante inválido")
    stamp, fraction, offset = match.groups()
    value = datetime.fromisoformat(stamp + offset.replace("Z", "+00:00"))
    return value.astimezone(timezone.utc), int((fraction or "").ljust(9, "0"))


def _span(frame):
    begin, end = _instant(frame["startTime"]), _instant(frame["endTime"])
    if begin >= end:
        raise ValueError("Intervalo inválido")
    return begin, end


def _category(segment):
    # Somente o tipo explícito determina o evento. Os campos opcionais servem
    # para rejeitar incoerências, nunca para preencher um tipo ausente.
    kind = segment.get("type")
    if kind not in (*WET, "NONE"):
        return None
    wet = kind in WET
    strength = segment.get("intensity")
    if strength not in (None, "PRECIPITATION_INTENSITY_UNSPECIFIED"):
        if strength not in (*INTENSITIES, "NO_INTENSITY") or (strength in INTENSITIES) != wet:
            return None
    prob = segment.get("probability")
    if prob is not None:
        if type(prob) is not int or not 0 <= prob <= 100 or (prob > 0) != wet:
            return None
    for field in ("qpf", "snowfallAmount"):
        amount = segment.get(field)
        if amount is None:
            continue
        if not isinstance(amount, dict):
            return None
        value = amount.get("quantity")
        # Zero arredondado pode coexistir com precipitação de baixa intensidade.
        if not _number(value) or value < 0 or (value > 0 and not wet):
            return None
    return wet


def predict(payload, target):
    """Precipitação no HH:00 UTC do METAR. None indica que a comparação é inviável."""
    if (not isinstance(target, datetime) or target.utcoffset() != timedelta(0)
            or target.minute or target.second or target.microsecond):
        return None
    return _classify(payload, target)


def available(payload, received):
    """Horizontes com categoria inequívoca, sem devolver o sinal de chuva."""
    if not isinstance(received, datetime) or received.utcoffset() != timedelta(0):
        return ()
    return tuple(m for m in HORIZONS
                 if _classify(payload, received + timedelta(minutes=m)) is not None)


def _classify(payload, target):
    """Início incluso e fim exclusivo, sem extrapolar nem escolher entre sobreposições."""
    if not isinstance(payload, dict) or not isinstance(payload.get("segments"), list):
        return None
    instant = target.replace(microsecond=0), target.microsecond * 1000
    selected = None
    try:
        bounds = _span(payload["overallPredictionTimeframe"]) if "overallPredictionTimeframe" in payload else None
        if bounds and not bounds[0] <= instant < bounds[1]:
            return None
        for segment in payload["segments"]:
            begin, end = _span(segment["timeFrame"])
            if begin <= instant < end:
                if selected is not None or (bounds and not bounds[0] <= begin < end <= bounds[1]):
                    return None
                selected = segment
        return _category(selected) if selected is not None else None
    except (KeyError, TypeError, ValueError, OverflowError):
        return None
