"""Ensaio de minutos independente. Nunca guardar respostas ou previsões por aeroporto."""
from __future__ import annotations

import argparse
from collections import Counter
from http.client import HTTPException
from datetime import datetime, timedelta
import json
import os
from pathlib import Path
import time

from . import google_minutes as google, metar_now as metar, sources as s
from .collect import HOUR, atomic, encode
from .science.archive import utc

NAME = 'google-minutes-v1'
MIN = timedelta(minutes=1)
# Reservar antes da chamada. Uma tentativa por faixa de seis horas do alvo UTC.
TTL = 55 * MIN
RESULTS = ('hits', 'false_alarms', 'misses', 'correct_negatives')
STATUS = {
    'no_key': 'Sem chave disponível no GitHub Actions. Nenhuma consulta nesta rodada.',
    'disabled': 'Consultas suspensas na configuração do laboratório.',
    'reserved': 'Janela reservada. Aguardando a verificação.',
    'interrupted': 'Janela reservada sem resultado confirmado.',
    'expired': 'Prazo de verificação vencido. Amostra descartada.',
    'no_response': 'Nenhuma resposta válida da API. Confira chave, acesso e cota.',
    'no_prediction': 'Nenhuma previsão inequívoca para o horário.',
    'no_metar': 'Sem boletins correspondentes na janela de verificação.',
    'insufficient': 'Menos de dois pares válidos. Resultado suprimido.',
    'verified': 'Comparação com boletins de aeroportos concluída.',
    'not_run': 'Nenhuma tentativa registrada.',
}


def filename(target):
    return f'{target:%Y-%m-%d}-{target.hour//6:02}.json'


def reserve(folder, now, run):
    # Reservar 3 min para publicação, início do processo e cinco respostas.
    target = (now + 23*MIN).replace(minute=0, second=0, microsecond=0) + HOUR
    folder.mkdir(parents=True, exist_ok=True)
    path = folder/filename(target)
    if path.exists():
        return None
    record = dict(schema=1, status='reserved', target=s.iso(target),
                  reserved=s.iso(now), run=run, requests=0, predicted=0, paired=0)
    with path.open('xb') as f:
        f.write(encode(record))
    return path


def _now():
    # Preservar as frações de segundo na fronteira de um segmento.
    return datetime.now(s.UTC)


def _availability():
    return dict(valid={str(m): 0 for m in google.HORIZONS}, failures={})


def compare(entry, key, *, clock=_now, monotonic=time.monotonic, sleep=time.sleep):
    """Nunca escrever a classificação por local, nem quando a consulta falha."""
    target = utc(entry['target'])
    ref = utc(entry['reserved'])
    start = target-32*MIN
    limit = target-metar.MIN_LEAD
    result = dict(entry, status='expired')
    if not key or not key.strip():
        return dict(result, status='no_key')
    now = clock()
    if not ref <= now <= limit or target-ref > 83*MIN:
        return result
    if now < start:
        sleep((start-now).total_seconds())
    sites = google.sites()
    began = clock()
    if not max(ref,start) <= began <= limit:
        return result
    tick = monotonic()
    result['began'] = s.iso(began)
    coverage = result['availability'] = _availability()
    failures = coverage['failures']
    estimates = {}
    responses = 0
    for site in sites:
        sent = clock()
        if not began <= sent <= limit or not 0 <= monotonic()-tick < TTL.total_seconds():
            break
        result['requests'] += 1
        payload = google.fetch(site, key, failures=failures)
        received = clock()
        if not sent <= received <= limit or not 0 <= monotonic()-tick < TTL.total_seconds():
            if payload is not None:
                failures['late'] = failures.get('late', 0) + 1
            return result
        if payload is None:
            continue
        responses += 1
        for minutes in google.available(payload, received):
            coverage['valid'][str(minutes)] += 1
        wet = google.predict(payload, target)
        del payload
        if type(wet) is bool:
            estimates[site['station_id']] = wet
    del key
    closed = clock()
    if not began <= closed <= limit:
        return result
    result.update(frozen=s.iso(closed), predicted=len(estimates))
    if not responses:
        return dict(result, status='no_response')
    if not estimates:
        return dict(result, status='no_prediction')
    if len(estimates) < 2:
        return dict(result, status='insufficient')

    def valid():
        return closed <= clock() < began+TTL and 0 <= monotonic()-tick < TTL.total_seconds()

    if not valid():
        return result
    sleep(max(0, (target+12*MIN-clock()).total_seconds()))
    if not valid() or clock() < target:
        return result
    try:
        payload = metar.fetch(sites)
        observed = metar.observations(payload, sites, target, clock())
    except (OSError, ValueError, HTTPException):
        observed = {}
    if not valid():
        return result
    tally = Counter({k:0 for k in RESULTS})
    for code in estimates.keys() & observed.keys():
        prediction, measured = estimates[code], observed[code]
        if type(measured) is bool:
            tally[('hits' if measured else 'false_alarms') if prediction else
                  ('misses' if measured else 'correct_negatives')] += 1
    result.update(checked=s.iso(clock()), paired=sum(tally.values()))
    if result['paired'] < 2:
        return dict(result, status='insufficient' if result['paired'] else 'no_metar')
    return dict(result, status='verified', counts=dict(tally))


def _add_availability(total, item):
    # Registros anteriores ao início da medição não entram no denominador.
    if 'availability' not in item:
        return
    block = item['availability']
    if not isinstance(block, dict) or set(block) != {'valid', 'failures'}:
        raise ValueError('Disponibilidade Google incompatível')
    valid, failures = block['valid'], block['failures']
    if (not isinstance(valid, dict) or valid.keys() != total['valid'].keys()
            or not isinstance(failures, dict) or not failures.keys() <= google.FAILURE_LABELS.keys()
            or any(type(n) is not int or n <= 0 for n in failures.values())):
        raise ValueError('Categorias de disponibilidade Google inválidas')
    responses = item['requests'] - sum(failures.values())
    if (item['predicted'] > responses
            or any(type(n) is not int or not 0 <= n <= responses for n in valid.values())):
        raise ValueError('Contagem de disponibilidade Google inválida')
    total['requests'] += item['requests']
    for field in ('valid', 'failures'):
        for key, n in block[field].items():
            total[field][key] = total[field].get(key, 0) + n


def summary(folder, now, mode):
    total = Counter({k:0 for k in RESULTS})
    availability = dict(_availability(), requests=0)
    rows = []
    for path in sorted(folder.glob('????-??-??-??.json')):
        item = json.loads(path.read_bytes())
        target = utc(item['target'])
        if not now-30*24*HOUR < target <= now+83*MIN:
            continue
        if (path.name != filename(target) or item['schema'] != 1 or item['status'] not in STATUS
                or target.minute or target.second or target.microsecond
                or not target-83*MIN <= utc(item['reserved']) <= min(now, target-23*MIN)
                or any(type(item[k]) is not int for k in ('requests','predicted','paired'))
                or not 0 <= item['paired'] <= item['predicted'] <= item['requests'] <= 5):
            raise ValueError('Reserva Google incompatível')
        _add_availability(availability, item)
        if item['status']=='verified':
            cnt = item['counts']
            if (set(cnt)!=set(RESULTS) or any(type(v) is not int or v<0 for v in cnt.values())
                    or not 2 <= sum(cnt.values()) == item['paired']
                    or not max(utc(item['reserved']),target-32*MIN) <= utc(item['began']) <= utc(item['frozen']) <= target-metar.MIN_LEAD
                    or not target <= utc(item['checked']) < utc(item['began'])+TTL
                    or utc(item['checked'])>now):
                raise ValueError('Resultado Google inconsistente')
            total.update(cnt)
        rows.append(item)
    last = rows[-1] if rows else {}
    state = last.get('status','not_run')
    if state=='reserved' and now > utc(last['target'])+TTL:
        state = 'interrupted'
    return dict(mode=mode, status=state if mode=='enabled' else mode,
                last_attempt=state, target=last.get('target'), windows=len(rows),
                requests=sum(r['requests'] for r in rows), predicted=sum(r['predicted'] for r in rows),
                usable=sum(r['paired'] for r in rows), verified=sum(total.values()), counts=dict(total),
                availability=availability)


def markdown(d):
    lines = ['## Google Weather · precipitação no horário do boletim', '', STATUS[d['status']], '',
             'Este teste usa a Weather API por minuto em cinco aeroportos. O METAR indica se havia '
             'precipitação no local na hora nominal. A observação pode ser anterior em até 15 minutos. '
             'A previsão fecha pelo menos 20 minutos antes da hora nominal.', '',
             f"Em até 30 dias, {d['windows']} janelas reservadas, {d['requests']} consultas registradas, "
             f"{d['predicted']} previsões classificáveis e {d['verified']} comparações pontuadas. "
             'Só pontuamos rodadas com pelo menos dois pares. Falta de dados fica fora da conta.', '']
    if d['verified']:
        c = d['counts']
        lines += [f"Detecções {c['hits']} · falsos {c['false_alarms']} · perdas {c['misses']} · "
                  f"secos corretos {c['correct_negatives']}.", '']
    else:
        lines += ['**Ainda sem taxa de acerto do Google Weather.**', '']
    lines += ['Este resultado não mede o volume acumulado na hora ou a previsão que aparece na tela '
              'do celular. Não há classificação conjunta com o ensaio horário.', '']
    lines += ['### Disponibilidade da previsão por minuto', '']
    coverage = d.get('availability', {})
    n = coverage.get('requests', 0)
    if n:
        lines += ['Cada horizonte começa no recebimento da resposta de cada aeroporto. '
                  'Um segmento válido pode indicar chuva ou tempo seco. Esta tabela mede cobertura, '
                  'independentemente dos boletins METAR. As tentativas sem resposta contam no total. '
                  'Rodadas anteriores ao início da medição ficam de fora.', '',
                  '| Horizonte | Segmentos válidos / tentativas | Disponibilidade |', '|---|---:|---:|']
        for m in google.HORIZONS:
            valid = coverage['valid'][str(m)]
            pct = f'{valid / n:.1%}'.replace('.', ',')
            lines.append(f'| +{m} min | {valid} / {n} | {pct} |')
        lines.append('')
        if coverage['failures']:
            lines += ['| Falhas de consulta | Tentativas |', '|---|---:|']
            for key, label in google.FAILURE_LABELS.items():
                if key in coverage['failures']:
                    lines.append(f"| {label} | {coverage['failures'][key]} |")
            lines.append('')
    else:
        lines += ['Ainda sem consultas com medição de disponibilidade.', '']
    if n or d['verified']:
        lines += ['Includes data from Google Maps. NOAA/AWC, METAR.', '']
    return '\n'.join(lines)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('action', choices=('plan','check'))
    cli.add_argument('--folder', type=Path, required=True)
    args = cli.parse_args()
    run = os.environ['GITHUB_RUN_ID']+'-'+os.environ['GITHUB_RUN_ATTEMPT']
    if args.action == 'plan':
        state = ('disabled' if os.getenv('DISABLED')=='true' else
                 'enabled' if os.getenv('HAS_KEY')=='true' else 'no_key')
        path = reserve(args.folder,s.now(),run) if state=='enabled' else None
        with open(os.environ['GITHUB_OUTPUT'],'a') as f:
            print('mode='+state, file=f)
            print('reservation='+(path.name if path else ''), file=f)
        return
    path = args.folder/os.environ['RESERVATION']
    entry = json.loads(path.read_bytes())
    target = utc(entry['target'])
    if (set(entry) != {'schema','status','target','reserved','run','requests','predicted','paired'}
            or entry['schema'] != 1 or target.minute or target.second or target.microsecond
            or not target-83*MIN <= utc(entry['reserved']) <= target-23*MIN
            or entry['paired'] != 0 or entry['predicted'] != 0
            or path.name != filename(target) or entry['run'] != run
            or entry['status'] != 'reserved' or entry['requests'] != 0):
        raise ValueError('Reserva expirada ou já utilizada')
    result = compare(entry,os.environ.pop('LAB_GOOGLE_WEATHER_KEY',''))
    atomic(path,encode(result))
    print(('' if result['status']=='verified' else '::warning::')+STATUS[result['status']])


if __name__=='__main__':
    main()
