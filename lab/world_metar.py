"""Boletim METAR/SPECI mais recente por aeródromo para verificação global.

A temperatura vem em °C e o vento sustentado em nós na tabela NOAA/AWC,
mesmo quando o boletim original usa m/s. A média local do vento pode cobrir
2 ou 10 minutos, conforme a rede. Sua comparação com o vento do modelo
a 10 m é aproximada. Não usar rajada, direção ou ausência como velocidade.
"""
from __future__ import annotations

import math
import re

from . import sources as s
from . import visibility as v

# O grupo de vento inteiro pode estar explicitamente indisponível.
NO_WIND = re.compile(r'\b\d{6}Z\s+(?:(?:AUTO|COR)\s+)*/////(?:KT|MPS)\s+' + v.VIS_TOKEN)


def _number(text, low, high):
    try:
        value = float(text)
    except (TypeError, ValueError, OverflowError):
        return None
    return value if math.isfinite(value) and low <= value <= high else None


def _low_visibility(raw):
    """Apenas limites que resolvem o evento estrito de menos de 1 km."""
    try:
        group = v.visibility_group(raw) or v.visibility_group(raw, NO_WIND)
    except ValueError:
        return None
    if group is None:
        return None
    _, _, metres, bound = group
    if bound in ('above', 'atleast', 'min'):
        return False if metres >= 1000 else None
    if bound == 'below':
        return True if metres <= 1000 else None
    if bound == 'max':  # código 0000, menos de 50 m
        return True if metres < 1000 else None
    return metres < 1000 if not bound else None


def observed(row, stamp, site):
    report = v.verified_report(row, stamp, site)
    if report is None or stamp.second or stamp.microsecond:
        return None
    # O filtro global inclui aeródromos antárticos. Cada campo tem seu
    # próprio controle de plausibilidade. Uma lacuna não invalida os demais.
    temperature = _number(row['temp_c'], -95, 60)
    wind = s.knots(_number(row['wind_speed_kt'], 0, 450 / 1.852))
    low = _low_visibility(report[0])
    if temperature is None and wind is None and low is None:
        return None
    return [int(stamp.timestamp()), temperature, wind, low]


def snapshot(download=s.download):
    """Catálogo integral, leituras por ICAO e procedência dos dois arquivos."""
    stations, reader, now, hashes = v.load_reports(download, extra_fields=('temp_c', 'wind_speed_kt'))
    readings, _ = v.latest_reports(reader, stations, now, observed)
    return stations, readings, {'generated_at': s.iso(now), 'sha256': hashes}
