"""Extrato de visibilidade METAR/SPECI nos aeroportos brasileiros, via NOAA/AWC."""
from __future__ import annotations

import argparse
from collections import Counter
import csv
from datetime import datetime, timedelta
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
GROUP = re.compile(r'\b(?:\d{3}|VRB)\d{2,3}(?:G\d{2,3})?(?:KT|MPS)\s+'
                   r'(?:\d{3}V\d{3}\s+)?(CAVOK|\d{4}(?:NDV)?)\b')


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
        if (station.get('country') != 'BR' or 'METAR' not in (station.get('siteType') or [])
                or not isinstance(name, str) or not re.fullmatch('[A-Z]{4}', name)):
            continue
        lat, lon, alt = (station.get(k) for k in ('lat', 'lon', 'elev'))
        if (not all(type(x) in (int, float) and math.isfinite(x) for x in (lat, lon, alt))
                or not (-35 <= lat <= 6 and -75 <= lon <= -28 and -50 <= alt <= 3000)):
            continue
        if name in result:
            raise ValueError('Estação duplicada no cadastro')
        result[name] = (lat, lon, alt)
    if not result:
        raise ValueError('Cadastro sem estações elegíveis no Brasil')
    return result


def observed(row, stamp, site):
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
    match = GROUP.search(raw)
    if not match:
        return None
    vis = match[1].removesuffix('NDV')
    metres, bound = ((10000, 'min') if vis in ('9999', 'CAVOK') else
                     (0, 'max') if vis == '0000' else (int(vis), ''))
    # "VCFG" indica vizinhança. Não deduzir nevoeiro de chuva ou visibilidade ruim.
    wx = raw[match.end():] if not row['present_weather_sensor_off'] and vis != 'CAVOK' else ''
    fog = re.search(r'\b(?:MI|BC|PR|FZ)?FG\b', wx)
    mist = bool(re.search(r'\bBR\b', wx))
    return {'id': code, 'kind': kind, 'observed_at': s.iso(stamp),
            'lat': lat, 'lon': lon, 'alt': alt, 'metres': metres,
            'bound': bound, 'fog': bool(fog), 'fog_type': fog[0] if fog else '', 'mist': mist}


def parse(rows, stations, now):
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
        except (TypeError, AttributeError, ValueError):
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
            reading = observed(row, stamp, stations[key])
        except (TypeError, ValueError):
            reading = None
        if previous and rank == previous[0] and reading != previous[1]:
            # Política conservadora para boletins ambíguos, sem escolher pelo valor.
            reading = None
        # Uma revisão inválida ou sem valor retira a anterior.
        latest[key] = rank, reading
    selected = [r for _, (_, r) in sorted(latest.items()) if r]
    stats.update(catalogue=len(stations), invalid=len(latest)-len(selected), used=len(selected))
    return selected, stats


def snapshot(download=s.download):
    meta, meta_sha, _ = download(STATIONS)
    index = catalogue(meta)
    payload, sha, now = download(REPORTS)
    reader = csv.DictReader(io.StringIO(unpack(payload)))
    if not FIELDS.issubset(reader.fieldnames or ()):
        raise ValueError('Esquema de METAR mudou')
    rows, stats = parse(reader, index, now)
    return {'schema': 1, 'source': 'NOAA-AWC', 'generated_at': s.iso(now),
            'stations': rows, 'counts': stats, 'sha256': {'catalogue': meta_sha, 'metars': sha}}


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
    if not data['stations']:
        raise SystemExit('NOAA/AWC sem visibilidade recente no Brasil. ' + data.get('error', ''))
    print('NOAA/AWC', dict(data['counts']), data['generated_at'])


if __name__ == '__main__':
    main()
