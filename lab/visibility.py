"""Extrato de visibilidade METAR/SPECI nos aeródromos com boletim recente, via NOAA/AWC."""
from __future__ import annotations

import argparse
from collections import Counter
import csv
from datetime import datetime, timedelta
from fractions import Fraction
import gzip
import io
import json
import math
from pathlib import Path
import re
import zlib

from . import sources as s
from .collect import atomic, encode

BASE = 'https://aviationweather.gov/data/cache/'
STATIONS = BASE + 'stations.cache.json.gz'
REPORTS = BASE + 'metars.cache.csv.gz'
MAX_AGE = timedelta(minutes=60)
MAX_SIZE = 20_000_000
FIELDS = {'raw_text', 'station_id', 'observation_time', 'latitude', 'longitude',
          'elevation_m', 'metar_type', 'no_signal', 'maintenance_indicator_on',
          'corrected', 'present_weather_sensor_off'}
VIS_TOKEN = (r'(CAVOK|\d{4}(?:NDV)?|[MP]?(?:\d{1,2} )?\d{1,2}(?:/\d{1,2})?SM)(?=\s|$|=)')
GROUP = re.compile(r'\b(?:\d{3}|VRB)\d{2,3}(?:G\d{2,3})?(?:KT|MPS)\s+'
                   r'(?:\d{3}V\d{3}\s+)?' + VIS_TOKEN)


def unpack(payload):
    with gzip.GzipFile(fileobj=io.BytesIO(payload)) as stream:
        raw = stream.read(MAX_SIZE + 1)
    if not raw or len(raw) > MAX_SIZE:
        raise ValueError('Arquivo NOAA vazio ou grande demais')
    return raw.decode('utf-8-sig')


def catalogue(payload):
    rows = json.loads(unpack(payload))
    result = {}
    if not isinstance(rows, list):
        raise ValueError('Formato desconhecido do cadastro')
    for station in rows:
        name = station.get('icaoId')
        country = station.get('country')
        if (not isinstance(country, str) or not re.fullmatch('[A-Z]{2}', country)
                or 'METAR' not in (station.get('siteType') or [])
                or not isinstance(name, str) or not re.fullmatch('[A-Z][A-Z0-9]{3}', name)):
            continue
        lat, lon, alt = (station.get(k) for k in ('lat', 'lon', 'elev'))
        if (not all(type(x) in (int, float) and math.isfinite(x) for x in (lat, lon, alt))
                or not (-90 <= lat <= 90 and -180 <= lon <= 180 and -500 <= alt <= 6000)
                or (country == 'BR' and not (-35 <= lat <= 6 and -75 <= lon <= -28))):
            continue
        if name in result:
            raise ValueError('Estação duplicada no cadastro')
        result[name] = (lat, lon, alt, country)
    if not result:
        raise ValueError('Cadastro sem estações elegíveis')
    return result


def visibility(token, raw):
    """Medida em metros e sinal de censura. Uma milha terrestre tem 1.609,344 m."""
    if not token.endswith('SM'):
        return ((10000, 'min') if token in ('9999', 'CAVOK') else
                (0, 'max') if token == '0000' else (int(token), ''))
    prefix = token[0] if token[0] in 'MP' else ''
    parts = token[len(prefix):-2].split()
    if len(parts) == 2 and (prefix or '/' not in parts[-1]):
        raise ValueError('grupo de milhas inválido')
    if '/' in parts[-1]:
        n, d = map(int, parts[-1].split('/'))
        if not 0 < n < d:
            raise ValueError('fração inválida')
    miles = sum(map(Fraction, parts))
    if not 0 < miles <= 60:
        raise ValueError('visibilidade em milhas fora da faixa')
    metres = miles * Fraction(1609344, 1000)
    if prefix == 'M':
        return math.ceil(metres), 'below'
    if prefix == 'P':
        return math.floor(metres), 'above'
    if miles == 10 and 'AUTO' in raw.split():
        return math.floor(metres), 'atleast'
    return round(metres), ''


def verified_report(row, stamp, site):
    """Valida o boletim antes de examinar qualquer variável individual."""
    if (row['no_signal'] or row['maintenance_indicator_on']):
        return None
    lat, lon, alt = (float(row[k]) for k in ('latitude', 'longitude', 'elevation_m'))
    # Conferir os metadados em duas publicações da NOAA. Recusar deslocamentos.
    if (not all(math.isfinite(v) for v in (lat, lon, alt))
            or abs(lat-site[0]) > .001 or abs(lon-site[1]) > .001 or abs(alt-site[2]) > 3):
        return None
    code, kind = row['station_id'], row['metar_type']
    # Ignorar tendências e comentários. "9999" e "0000" são limites.
    raw = re.split(r'\b(?:RMK|TEMPO|BECMG|NOSIG|PROB\d{2})\b', row['raw_text'])[0]
    if (kind not in ('METAR', 'SPECI') or 'NIL' in raw.split()
            or not re.match(rf'^{kind}\s+(?:COR\s+)?{code}\s+{stamp:%d%H%M}Z\b', raw)):
        return None
    return raw, lat, lon, alt


def visibility_group(raw, pattern=GROUP):
    match = pattern.search(raw)
    if not match:
        return None
    vis = match[1].removesuffix('NDV')
    metres, bound = visibility(vis, raw)
    return match, vis, metres, bound


def observed(row, stamp, site):
    report = verified_report(row, stamp, site)
    if report is None:
        return None
    raw, lat, lon, alt = report
    group = visibility_group(raw)
    if group is None:
        return None
    match, vis, metres, bound = group
    # "VCFG" indica vizinhança. Não deduzir nevoeiro de chuva ou visibilidade ruim.
    wx = raw[match.end():] if not row['present_weather_sensor_off'] and vis != 'CAVOK' else ''
    fog = re.search(r'\b(?:MI|BC|PR|FZ)?FG\b', wx)
    mist = bool(re.search(r'\bBR\b', wx))
    return {'id': row['station_id'], 'kind': row['metar_type'], 'observed_at': s.iso(stamp),
            'lat': lat, 'lon': lon, 'alt': alt, 'metres': metres,
            'bound': bound, 'fog': bool(fog), 'fog_type': fog[0] if fog else '', 'mist': mist}


def latest_reports(rows, stations, now, decode):
    """Uma revisão por estação, sem combinar campos de boletins diferentes."""
    stats = Counter()
    latest = {}
    for row in rows:
        key = row['station_id']
        if key not in stations:
            continue
        try:
            stamp = datetime.fromisoformat(row['observation_time'].replace('Z', '+00:00'))
            if stamp.tzinfo is None:
                raise ValueError('Instante sem fuso')
            stamp = stamp.astimezone(s.UTC)
        except (TypeError, AttributeError, ValueError, OverflowError):
            stats['invalid_time'] += 1
            continue
        if not timedelta(0) <= now - stamp <= MAX_AGE:
            stats['outside_window'] += 1
            continue
        rank = stamp, row['corrected'] == 'TRUE'
        previous = latest.get(key)
        if previous and rank < previous[0]:
            continue
        try:
            reading = decode(row, stamp, stations[key])
        except (TypeError, ValueError):
            reading = None
        if previous and rank == previous[0] and reading != previous[1]:
            # Política conservadora para boletins ambíguos, sem escolher pelo valor.
            reading = None
        # Uma revisão inválida ou sem valor retira a anterior.
        latest[key] = rank, reading
    selected = {key: r for key, (_, r) in sorted(latest.items()) if r}
    stats.update(catalogue=len(stations), invalid=len(latest)-len(selected), used=len(selected))
    return selected, stats


def parse(rows, stations, now):
    selected, stats = latest_reports(rows, stations, now, observed)
    return list(selected.values()), stats


def load_reports(download, *, extra_fields=()):
    meta, meta_sha, _ = download(STATIONS)
    index = catalogue(meta)
    payload, sha, now = download(REPORTS)
    reader = csv.DictReader(io.StringIO(unpack(payload)))
    if not FIELDS.union(extra_fields).issubset(reader.fieldnames or ()):
        raise ValueError('Esquema de METAR mudou')
    return index, reader, now, {'catalogue': meta_sha, 'metars': sha}


def snapshot(download=s.download):
    index, reader, now, hashes = load_reports(download)
    rows, stats = parse(reader, index, now)
    # O cliente 5.3 continua recebendo sua lista brasileira em metros. Fora do
    # Brasil, empacotar só campos necessários sem republicar o boletim bruto.
    brazil, international = [], []
    for row in rows:
        country = index[row['id']][3]
        if country == 'BR':
            brazil.append(row)
        else:
            epoch = int(datetime.fromisoformat(row['observed_at'].replace('Z', '+00:00')).timestamp())
            international.append([row['id'], country, row['lat'], row['lon'], row['alt'],
                                  epoch, row['kind'], row['metres'], row['bound'],
                                  row['fog_type'], row['mist']])
    stats.update(brazil=len(brazil), international=len(international),
                 countries=len({index[row['id']][3] for row in rows}))
    return {'schema': 1, 'source': 'NOAA-AWC', 'generated_at': s.iso(now),
            'stations': brazil, 'international': international,
            'counts': stats, 'sha256': hashes}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--output', type=Path, required=True)
    path = cli.parse_args().output
    try:
        data = snapshot()
    except (OSError, ValueError, EOFError, csv.Error, zlib.error, AttributeError, TypeError) as e:
        data = {'schema': 1, 'source': 'NOAA-AWC', 'generated_at': s.iso(s.now()),
                'stations': [], 'error': type(e).__name__}
    atomic(path, encode(data))
    if not data['stations'] and not data.get('international'):
        raise SystemExit('NOAA/AWC sem visibilidade recente. ' + data.get('error', ''))
    print('NOAA/AWC', dict(data['counts']), data['generated_at'])


if __name__ == '__main__':
    main()
