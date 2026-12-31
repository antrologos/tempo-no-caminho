"""Ensaio prospectivo de dois produtos de chuva. Sem treinamento ou combinação."""
from __future__ import annotations

import argparse
import json
import math
import os
from datetime import datetime, timedelta
from pathlib import Path

from . import google_minutes, product_rain as rain, sources as s
from .collect import HOUR, atomic, encode
from .science.archive import utc

FIRST = datetime(2026, 12, 21, 10, tzinfo=s.UTC)
SHIFTS = tuple(FIRST + i*12*HOUR for i in range(60))
TTL = 23*HOUR
LAG = 14*HOUR
MAX_GAP = timedelta(minutes=3)
MARGIN = timedelta(minutes=20)
RAIN = .2
DECIMALS = 6
PRODUCTS = ('google', 'wn3')


def now():
    return datetime.now(s.UTC)


def name(start):
    return start.strftime('%Y%m%d-%H')


def plan(folder, at, run):
    """Uma reserva imutável por turno. A publicação em Git precede qualquer chamada."""
    folder.mkdir(exist_ok=True, parents=True)
    smoke = FIRST-24*HOUR <= at < FIRST-7*HOUR
    start = FIRST if smoke else next(
        (t for t in SHIFTS if t-7*HOUR <= at < t-MARGIN), None)
    if not start:
        return None
    path = folder / ('conexao.json' if smoke else name(start)+'.json')
    if path.exists():
        return None
    entry = dict(start=s.iso(start), created=s.iso(at), state='reserved', smoke=smoke,
                 run=str(run), requests=0, google=0, wn3=0, common=0, n=0, measured=0)
    with path.open('xb') as f:
        f.write(encode(entry))
    return path


def _cache(secret, start):
    # Uso separado da credencial por domínio e turno. Só o processo autorizado
    # recupera o pacote temporário. Nenhum token ou valor de previsão vai ao Git.
    from base64 import urlsafe_b64encode
    from cryptography.fernet import Fernet
    from cryptography.hazmat.primitives.hashes import SHA256
    from cryptography.hazmat.primitives.kdf.hkdf import HKDF
    kdf = HKDF(algorithm=SHA256(), length=32, salt=name(start).encode(),
               info=b'tempo-no-caminho/weather-product-cache/v1')
    return Fernet(urlsafe_b64encode(kdf.derive(secret.encode())))


def issue(entry, secret, clock=now):
    """Consultar as duas fontes praticamente juntas, antes de qualquer observação."""
    start, began = utc(entry['start']), clock()
    if (entry['state'] != 'reserved' or not secret or start not in SHIFTS
            or not utc(entry['created']) <= began < start-MARGIN
            or (not entry['smoke'] and began < start-7*HOUR)):
        return dict(entry, state='failed'), None
    sites = rain.panel()
    wn = rain.fetch_wn(sites, start)
    row = dict(entry, began=s.iso(began), wn3=len(wn), failures={})
    google = {}
    # O dia meteorológico da API começa às 07h locais. Antes disso,
    # o turno da manhã pode estar no segundo registro da mesma página.
    days = 2 if start.hour == FIRST.hour else 1
    for p in sites:
        if not began <= clock() < min(began+MAX_GAP, start-MARGIN):
            break
        row['requests'] += 1
        raw = google_minutes.daily(p, secret, days=days, failures=row['failures'])
        if raw is None:
            continue
        mm = rain.google_amount(raw, start, failures=row['failures'])
        del raw
        if mm is not None:
            google[p['point_id']] = mm
    end = clock()
    common = google.keys() & wn.keys()
    row.update(frozen=s.iso(end), google=len(google), common=len(common))
    if not began <= end < min(began+MAX_GAP, start-MARGIN) or len(common) < 2:
        return dict(row, state='failed'), None
    if entry['smoke']:
        return dict(row, state='readiness'), None
    data = dict(start=entry['start'], run=entry['run'], frozen=row['frozen'],
                google=google, wn3=wn)
    return dict(row, state='waiting'), _cache(secret, start).encrypt(encode(data))


def score(google, wn3, obs):
    """Pares completos. A única referência de cada produto é o pluviômetro."""
    matched = sorted(google.keys() & wn3.keys() & obs.keys())
    n = len(matched)
    if n < 2:
        return dict(n=n, state='insufficient')
    scores = {k:dict(absolute=0., bias=0., hit=0, false=0, miss=0, dry=0) for k in PRODUCTS}
    wins = dict(google=0, wn3=0, ties=0)
    for pid in matched:
        raw = google[pid], wn3[pid], obs[pid]
        if not all(map(rain._millimeters, raw)):
            raise ValueError('Acumulado inválido')
        a, b, y = (round(x, DECIMALS) for x in raw)
        for product, x in zip(PRODUCTS, (a, b)):
            out = scores[product]
            out['absolute'] += abs(x-y)
            out['bias'] += x-y
            mode = ('hit' if y >= RAIN else 'false') if x >= RAIN else ('miss' if y >= RAIN else 'dry')
            out[mode] += 1
        diff = round(abs(a-y)-abs(b-y), DECIMALS)
        wins['google' if diff < 0 else 'wn3' if diff > 0 else 'ties'] += 1
    # Referência prevista no protocolo. Apenas o total medido dos mesmos pares.
    observed = math.fsum(round(obs[pid], DECIMALS) for pid in matched)
    return dict(state='scored', n=n, scores=scores, wins=wins, observed_total_mm=observed)


def valid_capture(start, began, frozen):
    """Os carimbos perdem frações de segundo. A coleta real exige menos de MAX_GAP."""
    return (start in SHIFTS and start-7*HOUR <= began <= frozen < start-MARGIN
            and frozen-began <= MAX_GAP)


def close(entry, token, secret, clock=now, *, batch=None):
    """Só aceitar o pacote do próprio turno. Nunca recuperar valores vencidos."""
    from cryptography.fernet import InvalidToken
    at, start = clock(), utc(entry['start'])
    if entry['state'] != 'waiting' or at < start+LAG:
        return entry
    began, frozen = utc(entry['began']), utc(entry['frozen'])
    if not valid_capture(start, began, frozen):
        return dict(entry, state='missing', checked=s.iso(at))
    if at >= began+TTL:
        return dict(entry, state='expired', checked=s.iso(at))
    if not token or not secret:
        return dict(entry, state='missing')
    try:
        data = json.loads(_cache(secret,start).decrypt(token))
    except (ValueError, InvalidToken):
        return dict(entry, state='missing')
    if (any(data[k] != entry[k] for k in ('start', 'run', 'frozen'))
            or len(data['google'].keys() & data['wn3'].keys()) != entry['common']):
        return dict(entry, state='missing')
    if batch is None:
        obs = rain.observations(rain.panel(), start, at)
    else:
        readings = rain.from_batch(batch, start, at)
        if readings is None or len(data['google'].keys() & data['wn3'].keys() & readings[0].keys()) < 2:
            return entry
        obs, digest = readings
        entry = dict(entry, cemaden_sha256=digest)
    checked = clock()
    if checked < at:
        return dict(entry, state='missing', checked=s.iso(at))
    if checked >= began+TTL:
        return dict(entry, state='expired', checked=s.iso(checked))
    return dict(entry, checked=s.iso(checked), measured=len(obs),
                **score(data['google'], data['wn3'], obs))


def expires(entry):
    """O prazo de uso começa na primeira consulta, antes da gravação do turno."""
    return utc(entry['began']) + TTL


def check_expiry(entry, cutoff):
    """O primeiro turno expirado não guardava a hora de constatação."""
    if entry['state'] != 'expired':
        return
    if not all(entry.get(k) for k in ('created', 'began', 'frozen')):
        raise ValueError('Expiração sem horário de coleta')
    began = utc(entry['began'])
    limit = expires(entry)
    if 'checked' in entry:
        recorded = utc(entry['checked'])
    elif entry['start'] == '2026-12-24T10:00:00Z' and entry.get('run') == '51521883330':
        # Publicação em lab-google, fe5dc2b. O registro original não é editado.
        recorded = utc('2026-12-25T05:50:07Z')
    else:
        raise ValueError('Expiração sem horário de constatação')
    counts = ('common', 'google', 'wn3')
    if (utc(entry['created']) > began
            or not valid_capture(utc(entry['start']), began, utc(entry['frozen']))
            or not limit <= recorded <= cutoff or entry.get('n') != 0
            or 'scores' in entry
            or not all(type(entry.get(k)) is int and 2 <= entry[k] <= len(rain.IDS) for k in counts)
            or entry['common'] < entry['google'] + entry['wn3'] - len(rain.IDS)
            or entry['common'] > min(entry['google'], entry['wn3'])):
        raise ValueError('Expiração incompatível com a coleta ou o corte')


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('step', choices=['plan','issue','due','close','report'])
    parser.add_argument('directory', type=Path)
    args = parser.parse_args()
    root, at = args.directory, now()
    folder = root/'turnos'
    records = sorted(folder.glob('*.json'))
    key = os.environ.pop('LAB_GOOGLE_WEATHER_KEY', '').strip()
    # O workflow reutilizado herda o evento schedule da rotina de medições.
    batch = os.environ.get('LAB_CEMADEN_BATCH')
    workflow = os.environ.get('GITHUB_WORKFLOW_REF')
    if args.step in ('plan', 'issue') and (
            batch or (workflow and not workflow.endswith('/.github/workflows/produtos.yml@refs/heads/main'))
            or os.environ.get('GITHUB_EVENT_NAME') != 'schedule'
            or os.environ.get('GITHUB_RUN_ATTEMPT') != '1'):
        if args.step == 'plan':
            return
        raise ValueError('Só o agendamento original pode consultar os produtos')
    if args.step == 'plan':
        path = plan(folder, at, os.environ['GITHUB_RUN_ID'])
        if path:
            print(path.name)
    elif args.step == 'issue':
        path = folder/os.environ['RESERVATION']
        item = json.loads(path.read_bytes())
        if item['run'] != os.environ['GITHUB_RUN_ID']:
            raise ValueError('Reserva externa')
        row, token = issue(item, key, clock=now)
        if token:
            atomic(Path(os.environ['RUNNER_TEMP'])/'turno.bin', token)
        atomic(path, encode(row))
        print(f"Conexão Google {row['google']}/5, WeatherNext 3 {row['wn3']}/5, em comum {row['common']}/5")
    elif args.step == 'due':
        for path in records:
            entry = json.loads(path.read_bytes())
            if entry['state']=='waiting' and at >= utc(entry['start'])+LAG:
                if batch:
                    if at >= expires(entry):
                        continue
                    readings = rain.from_batch(Path(batch), utc(entry['start']), at)
                    if readings is None or len(readings[0]) < 2:
                        continue
                print(path.name, int(entry['run']), int(expires(entry).timestamp()))
    elif args.step == 'close':
        path = folder/os.environ['DUE']
        cache = Path(os.environ['RUNNER_TEMP'])/'verificar'/'turno.bin'
        entry = json.loads(path.read_bytes())
        token = None
        if (entry['state'] == 'waiting' and utc(entry['start'])+LAG <= at < expires(entry)
                and cache.is_file()):
            token = cache.read_bytes()
        row = close(entry, token, key, clock=now, batch=Path(batch) if batch else None)
        atomic(path, encode(row))
    else:
        from .product_report import markdown
        rows = [json.loads(path.read_bytes()) for path in records]
        atomic(root/'README.md', markdown(rows, at).encode())


if __name__ == '__main__':
    main()
