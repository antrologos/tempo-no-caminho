"""Observações de precipitação presente no aeroporto para o teste de minuto.

O alvo é a hora NOMINAL UTC do METAR, não o segundo exato do sensor, nem o
acumulado de uma hora. A NOAA pode receber o boletim antes da hora nominal.
Só usar com previsões congeladas até 20 min antes do alvo. A janela de
recepção começa a -15 min, deixando pelo menos 5 min entre os dois registros.
Uma ausência é inconclusiva e nunca se transforma em observação de tempo seco.
"""
from __future__ import annotations

from datetime import datetime, timedelta
import json
import math
import re
from urllib.request import Request, urlopen

from . import sources as s
from .visibility import GROUP

MIN_LEAD = timedelta(minutes=20)
EARLY_RECEIPT = timedelta(minutes=15)
MAX_BYTES = 500_000
# Partículas caindo no lugar. UP identifica precipitação de tipo desconhecido.
PRECIP = re.compile(r'[+-]?(?:SH|TS|FZ)?(?:RA|DZ|SN|SG|IC|PL|GR|GS|UP){1,3}')
OTHER = re.compile(r'(?:MI|BC|PR|FZ)?FG|BR|HZ|FU|VA|DU|SA|PY|TS|SQ|\+?FC|PO|[+-]?SS|[+-]?DS')
SKY = re.compile(r'(?:(?:FEW|SCT|BKN|OVC)\d{3}(?:CB|TCU)?|NSC|NCD|SKC|CLR|VV\d{3})')
TAIL = re.compile(r' M?\d\d/M?\d\d Q\d{4}(?= |$)')
HEADER = re.compile(r'METAR (?:COR )?([A-Z]{4}) (\d{6}Z) (?:(?:AUTO|COR) )?')


def _panel(sites):
    if not 1 <= len(sites) <= 5:
        raise ValueError('Informe de um a cinco aeroportos')
    panel = {}
    for site in sites:
        code = site['station_id']
        if not isinstance(code, str) or not re.fullmatch(r'SB[A-Z]{2}', code) or code in panel:
            raise ValueError('Estação repetida ou inválida')
        panel[code] = dict(site, **{k: float(site[k]) for k in ('latitude', 'longitude', 'altitude_m')})
        pt = panel[code]
        if not (-35 <= pt['latitude'] <= 6 and -75 <= pt['longitude'] <= -28
                and -500 <= pt['altitude_m'] <= 6000):
            raise ValueError('Localização inválida')
    return panel


def _batch(payload):
    if not isinstance(payload, list) or len(payload) >= 400 or any(not isinstance(x, dict) for x in payload):
        raise ValueError('Lote de METAR inválido ou truncado')
    return payload


def _unique(fields):
    obj = dict(fields)
    if len(obj) != len(fields):
        raise ValueError("Campos duplicados no JSON METAR")
    return obj


def fetch(sites):
    """Uma única consulta pública à NOAA/AWC, sem receber previsões ou credenciais."""
    panel = _panel(sites)
    url = s.url_for('awc', list(panel.values()), 2)
    req = Request(url, headers={'User-Agent': 'TempoNoCaminho/1.0 (https://github.com/antrologos/tempo-no-caminho)'})
    with urlopen(req, timeout=12) as r:
        if r.geturl() != url or r.status not in (200, 204):
            raise ValueError('Origem ou resposta inesperada da NOAA')
        if r.status == 204:
            return []
        raw = r.read(MAX_BYTES+1)
    if len(raw) > MAX_BYTES:
        raise ValueError('Resposta METAR grande demais')
    return _batch(json.loads(raw, object_pairs_hook=_unique))


def _clock(value):
    if isinstance(value, str):
        value = datetime.fromisoformat(value.replace('Z', '+00:00'))
    if not isinstance(value, datetime) or value.utcoffset() is None:
        raise ValueError('Data sem fuso horário')
    return value.astimezone(s.UTC)


def _weather(raw, wx):
    # Não usar tendências ou comentários como se fossem condições em curso.
    body = re.split(r'\b(?:RMK|TEMPO|BECMG|NOSIG|PROB\d\d)\b', raw)[0].strip()
    if ('//' in body or '$' in raw or re.search(r'\b(?:PWINO|NIL)\b',raw)):
        return None
    header = HEADER.match(body)
    wind = GROUP.match(body, header.end()) if header else None
    tail = TAIL.search(body, wind.end()) if wind else None
    if not tail or not 850 <= int(tail[0][-4:]) <= 1100:
        return None
    mid = body[wind.end():tail.start()].split()
    # Antes do tempo presente podem aparecer visibilidade mínima e alcance da pista.
    if mid and re.fullmatch(r'\d{4}[NSEW]{1,2}',mid[0]):
        mid.pop(0)
    while mid and re.fullmatch(r'R\d{2}[LCR]?/[MP]?\d{4}(?:V[MP]?\d{4})?[UDN]?', mid[0]):
        mid.pop(0)
    skies = 0
    while mid and SKY.fullmatch(mid[-1]):
        mid.pop()
        skies += 1
    cavok = wind[1] == 'CAVOK'
    if (cavok and (mid or skies)) or (not cavok and not skies):
        return None
    if wx is not None and not isinstance(wx, str):
        return None
    if (wx or '').split() != mid:
        return None
    local = [w for w in mid if not w.startswith('VC')]
    if any(not (PRECIP.fullmatch(w) or OTHER.fullmatch(w)) for w in local):
        return None
    if any(PRECIP.fullmatch(w) for w in local):
        return True
    # Não inferir tempo seco de fenômeno próximo, recente ou de sensor incerto.
    if (len(local) != len(mid) or re.search(r'\bRE[A-Z]+\b',body[tail.end():])
            or ('AUTO' in body.split() and not cavok)):
        return None
    return False


def _report(row, site, target, now):
    if ('error' in row or row.get('source', 'NOAA-AWC') != 'NOAA-AWC' or row.get('metarType') != 'METAR'
            or type(row.get('qcField')) is not int or row['qcField'] != 0
            or type(row.get('obsTime')) is not int or row['obsTime'] != target.timestamp()
            or _clock(row['reportTime']) != target
            or not target-EARLY_RECEIPT <= _clock(row['receiptTime']) <= now):
        return None
    lat, lon, alt = row['lat'],row['lon'],row['elev']
    if (not all(type(x) in (int,float) and math.isfinite(x) for x in (lat,lon,alt))
            or abs(lat) > 90 or abs(lon) > 180 or s.distance(site, lat, lon) > 2
            or abs(alt-site['altitude_m']) > 100):
        return None
    raw = ' '.join(row['rawOb'].strip().removesuffix('=').split())
    header = HEADER.match(raw)
    if not header or header.groups() != (site['station_id'],target.strftime('%d%H%MZ')):
        return None
    return _weather(raw, row.get('wxString'))


def observations(payload, sites, target, now):
    """Devolve {ICAO: precipitação local} apenas para boletins inequívocos na hora exata."""
    if any(not isinstance(t, datetime) or t.utcoffset() != timedelta(0) for t in (target, now)):
        raise ValueError('Esperadas datas em UTC')
    if target.minute or target.second or target.microsecond:
        raise ValueError('Esperada uma hora cheia UTC')
    if target > now:
        return {}
    panel = _panel(sites)
    result, seen = {}, set()
    for row in _batch(payload):
        code = row.get('icaoId')
        if not isinstance(code,str) or code not in panel or row.get('obsTime') != target.timestamp():
            continue
        # Não selecionar a versão mais conveniente entre duplicatas, correções ou conflitos.
        if code in seen:
            result.pop(code,None)
            continue
        seen.add(code)
        try:
            event = _report(row,panel[code],target,now)
        except (AttributeError,KeyError,TypeError,ValueError,OverflowError):
            continue
        if event is not None:
            result[code] = event
    return result
