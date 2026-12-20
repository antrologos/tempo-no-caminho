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


def fetch(site, secret):
    """Uma página em memória. Falhas não propagam corpo, cabeçalho nem exceção."""
    if not isinstance(secret, str) or not re.fullmatch(r"[!-~]+", secret):
        return None
    try:
        lat, lon = site["latitude"], site["longitude"]
        if not (_number(lat) and -90 <= lat <= 90 and _number(lon) and -180 <= lon <= 180):
            return None
        query = urlencode({"location.latitude": lat, "location.longitude": lon})
        req = Request(URL + "?" + query, headers={"Cache-Control": "no-store"})
        req.add_unredirected_header("X-Goog-Api-Key", secret)
        with build_opener(_NoRedirect()).open(req, timeout=10) as response:
            if response.status != 200:
                return None
            raw = response.read(MAX_BYTES+1)
        if len(raw) > MAX_BYTES:
            return None
        obj = json.loads(raw, object_pairs_hook=_distinct)
        return obj if isinstance(obj, dict) else None
    except HTTPError as error:
        error.close()
        return None
    except (HTTPException, OSError, ValueError, KeyError, TypeError, OverflowError, RecursionError):
        return None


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
    """Precipitação no HH:00 UTC do METAR. None indica que a comparação é inviável.

    O intervalo inclui o início e exclui o fim. Não extrapolar uma página
    incompleta, aproximar pelo horário mais próximo ou escolher entre sobreposições.
    """
    if (not isinstance(target, datetime) or target.utcoffset() != timedelta(0)
            or target.minute or target.second or target.microsecond):
        return None
    if not isinstance(payload, dict) or not isinstance(payload.get("segments"), list):
        return None
    instant = target, 0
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
