"""Ensaio imediato do laboratório. Resultados sem efeito nos aplicativos."""
from __future__ import annotations

import argparse
from collections import Counter
from datetime import datetime, timedelta
from http.client import HTTPException
import json
from math import atan2, degrees
from pathlib import Path
import re
import ssl
from time import sleep
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen
from zoneinfo import ZoneInfo

from . import agora, goes_rain, lightning, radar_br, shadow, short_storm, sources as s
from . import nowcast_glm, nowcast_latency as latency
from . import blu as blu_map, nowcast_coverage as coverage, pulse
from .collect import atomic, encode
from .science.archive import numeric, utc
from .science.metrics import Scores

NAME = 'imediato-v1'
MIN = timedelta(minutes=1)
STEP = 15*MIN
WINDOW = timedelta(days=7)
DURATIONS = (15, 30, 60, 120)
BLU = 'https://defesacivil.blumenau.sc.gov.br/d/'
MAX_PAGE = 256 * 1024
# Centroide do bairro homônimo na malha municipal. Não é a posição exata do sensor.
NEIGHBORHOODS = {
    'Nova Esperança': ('Leste', -26.8879, -49.0522),
    'Vorstadt': ('Leste', -26.9086, -49.0370),
    'Itoupava Central': ('Norte', -26.7940, -49.0907),
    'Itoupavazinha': ('Norte', -26.8527, -49.1099),
    'Vila Itoupava': ('Norte', -26.7304, -49.0674),
    'Passo Manso': ('Oeste', -26.9121, -49.1503),
    'Velha Grande': ('Oeste', -26.9470, -49.1311),
    'Glória': ('Sul', -26.9685, -49.0574),
}
SITES = dict(shadow.SITES, **{k: dict(latitude=y, longitude=x)
                             for k, (_, y, x) in NEIGHBORHOODS.items()})
PANEL = s.digest(encode(SITES))
FAILURES = (OSError, HTTPException, ValueError, KeyError, TypeError, IndexError,
            AttributeError, OverflowError, RuntimeError, ImportError)


BLU_FAILURES = {
    'timeout': 'tempo de resposta excedido',
    'network': 'conexão indisponível',
    'tls': 'falha na conexão segura',
    'http': 'erro HTTP',
    'rejected': 'acesso recusado',
    'format': 'página incompatível',
    'empty': 'nenhuma leitura recente válida',
    'unavailable': 'indisponível, sem diagnóstico',
}


def blu_failure(exc):
    # Guardar exclusivamente o tipo da falha. Não registrar URL, HTML ou exceções.
    if isinstance(exc, HTTPError):
        return 'rejected' if exc.code in (401, 403, 429) else 'http'
    cause = exc.reason if isinstance(exc, URLError) else exc
    if isinstance(cause, ssl.SSLError):
        return 'tls'
    if isinstance(cause, TimeoutError):
        return 'timeout'
    if isinstance(cause, (OSError, HTTPException)):
        return 'network'
    return 'format'


def fetch_blu():
    for attempt, url in enumerate((BLU, blu_map.URL), 1):
        req = Request(url, headers={'User-Agent':
            'TempoNoCaminho/1.0 (https://github.com/antrologos/tempo-no-caminho)'})
        try:
            with urlopen(req, timeout=15) as response:
                if response.geturl() != url or response.status != 200:
                    raise ValueError('Origem AlertaBlu inesperada')
                return response.read(MAX_PAGE+1)
        except (OSError, HTTPException) as exc:
            transient = (exc.code in (502, 503, 504) if isinstance(exc, HTTPError)
                         else blu_failure(exc) in ('timeout', 'network'))
            if attempt == 2 or not transient:
                raise
            sleep(2)


def parse_blu(raw, received):
    """Somente colunas explícitas, com hora local de leitura e valores em mm."""
    if len(raw) > MAX_PAGE:
        raise ValueError('Página excessiva')
    if raw.lstrip().startswith(b'['):
        return blu_map.parse(raw, received, NEIGHBORHOODS)
    tables = re.findall(r'<table\b[^>]*\bid="tabela_pluvio_stations"[^>]*>(.*?)</table>',
                        raw.decode(), re.S)
    if len(tables) != 1:
        raise ValueError('Tabela municipal ausente ou repetida')
    head = re.findall(r'<th\b[^>]*>([^<>]*)</th>', tables[0])
    if head != ['Estação', 'Região', 'Hora da Leitura', '15min', '30min', '1h', '12h', '24h', '168h']:
        raise ValueError('Cabeçalho municipal incompatível')
    seen, rows = set(), {}
    for row in re.findall(r'<tr\b[^>]*>(.*?)</tr>', tables[0], re.S):
        cells = re.findall(r'<td\b([^>]*)>(.*?)</td>', row, re.S)
        if len(cells) != len(head):
            continue
        name = cells[0][1].strip()
        if name not in NEIGHBORHOODS:
            continue
        if name in seen:
            raise ValueError('Pluviômetro duplicado')
        seen.add(name)
        if cells[1][1].strip() != NEIGHBORHOODS[name][0]:
            continue
        try:
            date = datetime.strptime(cells[2][1].strip(), '%d/%m/%Y %H:%M')
            if cells[2][0].strip() != date.strftime('data-sort="%Y-%m-%d %H:%M"'):
                continue
            end = date.replace(tzinfo=ZoneInfo('America/Sao_Paulo')).astimezone(s.UTC)
            if end.minute % 5 or not received-STEP <= end <= received:
                continue
            amounts = {}
            for m, (attr, text) in zip(DURATIONS[:3], cells[3:6]):
                if text.strip() == '-' and attr.strip() == 'data-sort="None"':
                    continue
                match = re.fullmatch(r'data-sort="(\d+(?:\.\d+)?)"', attr.strip())
                mm = float(text.strip().replace(',', '.'))
                if not match or not 0 <= mm == float(match[1]) <= 500:
                    raise ValueError('Valor municipal inválido')
                amounts[str(m)] = mm
            if amounts and list(amounts.values()) == sorted(amounts.values()):
                rows[name] = dict(end=s.iso(end), mm=amounts)
        except ValueError:
            continue
    return rows


def flashes(cache, now):
    """Nunca interpretar um boletim parcial ou antigo como ausência de flashes."""
    info = dict(status='unavailable')
    path = cache/'lightning.json'
    bulletin = agora.inspect(path, 'lightning', now)
    if not bulletin:
        return info, {}
    info.update(latest=s.iso(bulletin.latest), generated=s.iso(bulletin.generated))
    if now-bulletin.latest > STEP:
        return dict(info, status='stale'), {}
    try:
        raw = path.read_bytes()
        doc = json.loads(raw)
        info.update(sha256=s.digest(raw), received=doc['received'])
        if (doc['coverage'] != 'complete' or doc['received'] != lightning.SLOTS
                or doc.get('errors') or doc.get('degraded') or utc(doc['window_end']) != bulletin.latest):
            return dict(info, status='partial'), {}
        # O antigo recorte brasileiro cobre também o raio inteiro dos 98 pontos.
        if doc['bounds'] != [-75, -35, -33, 6] and not (
                doc['bounds'] == lightning.BOUNDS and doc.get('domain') == lightning.DOMAIN):
            return info, {}
        begin = utc(doc['window_start']).timestamp()
        counts = dict.fromkeys(SITES, 0)
        for t, lat, lon in doc['flashes']:
            if (type(t) is not int or not begin <= t < bulletin.latest.timestamp()
                    or not lightning.in_bounds(lat, lon)):
                return info, {}
            for point, site in SITES.items():
                if abs(site['latitude']-lat) < .19 and s.distance(site, lat, lon) <= 20:
                    counts[point] += 1
        return dict(info, status='received'), counts
    except FAILURES:
        return info, {}


def fields(provider, now):
    if provider is None:
        return dict(status='disabled'), []
    try:
        frames = provider(now, SITES)
    except goes_rain.Unavailable as exc:
        cause = {
            'nenhum quadro GOES-19 disponível no corte': 'no_eligible_scans',
            'último quadro GOES-19 tem mais de 20 minutos': 'stale',
            'faltam três quadros GOES-19 consecutivos': 'incomplete',
            'quadro GOES-19 fora do orçamento': 'size_limit',
        }.get(str(exc), 'unavailable')
        return dict(status=cause), []
    except FAILURES:
        return dict(status='unavailable'), []
    if len(frames) != 3 or not now-goes_rain.MAX_AGE <= frames[-1][0] <= now:
        return dict(status='stale_or_missing'), []
    return dict(status='received', ends=[t.isoformat() for t, _ in frames]), frames


def extrapolate(frames, point, start):
    return projections(frames, point, (start,))[0]


def projections(frames, point, starts):
    empty = dict.fromkeys(map(str, DURATIONS))
    results = [dict(motion=empty.copy(), persistence=empty.copy(), rates=[None]*3,
                    status=dict.fromkeys(empty, 'unavailable')) for _ in starts]
    if not frames or any(point not in group for _, group in frames):
        return results
    from . import advection
    series = [(t, group[point]) for t, group in frames]
    for i, (_, grid) in enumerate(series):
        value = numeric(float(grid[advection.C, advection.C]), 0)
        if value is not None and value <= 500:
            for result in results:
                result['rates'][i] = value
    intervals = [(t, m) for t in starts for m in DURATIONS]
    for i, trial in enumerate(advection.forecast_intervals(series, intervals)):
        result = results[i//len(DURATIONS)]
        _, m = intervals[i]
        key = str(m)
        result['motion'][key] = trial['mm']
        result['persistence'][key] = trial['persistence_mm']
        result['status'][key] = trial['status']
        if trial['status'] == 'ok':
            flow = trial['diagnostics']['motion']
            result['speed_kmh'] = flow['speed_kmh']
            result['toward_degrees'] = degrees(atan2(flow['east_px'], flow['north_px'])) % 360
    return results


def combined(row, m):
    """Candidato fixado antes da pontuação. Raios nunca são convertidos em mm."""
    key = str(m)
    gauge = row['last_15_mm']
    if gauge is not None:
        gauge *= m/15
    for method in ('motion', 'persistence'):
        for name in ('radar', 'goes'):
            estimate = row[name][method][key]
            if estimate is not None:
                # Sem movimento validado, preferir o próprio pluviômetro.
                if gauge is not None:
                    return (gauge+estimate)/2 if method == 'motion' else gauge
                return estimate
    return gauge


def electrical_signal(mm, flashes):
    """Teste binário condicional. O GLM sozinho não indica chuva na superfície."""
    if mm is None or flashes is None:
        return None
    return mm >= .2 or (flashes > 0 and mm >= .05)


def next_slot(now):
    return now.replace(minute=now.minute//15*15, second=0, microsecond=0)+STEP


def filename(folder, start):
    return folder/'issues'/start.strftime('%Y-%m/%Y-%m-%dT%H%M.json.gz')


def issue(folder, cache, *, clock=s.now, fetch=fetch_blu, goes=None, radar=radar_br.frames,
          recover_glm=False):
    entered = clock()
    start = next_slot(entered)
    path = filename(folder, start)
    if path.exists():
        return 'already_issued'
    if entered+MIN >= start:
        return 'outside_window'
    try:
        raw = fetch()
        received = clock()
        gauges = parse_blu(raw, received)
        blu = dict(status='received' if gauges else 'empty', retrieved=s.iso(received),
                   sha256=s.digest(raw), rows=gauges,
                   source='map' if raw.lstrip().startswith(b'[') else 'table')
    except FAILURES as exc:
        gauges = {}
        blu = dict(status=blu_failure(exc), rows={})
    decision = clock()
    if recover_glm:
        decision, glm, counts = nowcast_glm.recover(cache, decision, start, flashes, clock)
    else:
        glm, counts = flashes(cache, decision)
    meta, frames = {'glm':glm, 'blu':blu}, {}
    if radar is radar_br.frames and not radar_br.configured():
        radar = None
    for name, provider in [('goes', goes), ('radar', radar)]:
        meta[name], frames[name] = fields(provider, decision)
        if provider is goes_rain.frames:
            meta[name]['product'] = goes_rain.PRODUCT
    # A janela imediata começa no primeiro minuto inteiro futuro com >= 60 s
    # de margem. A verificação usa outra previsão, na grade fixa dos sensores.
    immediate = clock().replace(second=0, microsecond=0)+2*MIN
    rows = {}
    ahead = {t: {} for t in coverage.starts(start)}
    for point in SITES:
        gauge = gauges.get(point, {})
        last = gauge.get('mm', {}).get('15') if gauge and utc(gauge['end']) >= decision-STEP else None
        row = dict(last_15_mm=last, flashes=counts.get(point))
        live = dict(last_15_mm=last)
        for name, source in frames.items():
            row[name], live[name], *later = projections(source, point, (start, immediate, *ahead))
            for bucket, result in zip(ahead.values(), later, strict=True):
                bucket.setdefault(point, {})[name] = result
        row['combined'] = {str(m): combined(row, m) for m in DURATIONS}
        row['immediate'] = {str(m): combined(live, m) for m in DURATIONS}
        for kind in ('immediate', 'combined'):
            row[kind+'_glm'] = {k: electrical_signal(mm, row['flashes']) for k, mm in row[kind].items()}
        rows[point] = row
    strong = short_storm.issue(meta, rows, decision)
    extra = dict(advance=dict(model=coverage.MODEL,
                              targets={s.iso(t): coverage.pack(v) for t, v in ahead.items()}))
    if start.minute == 0:
        extra['pulse'] = pulse.issue(frames['goes'], shadow.SITES, decision)
    closed = clock()
    if not entered <= decision <= closed <= min(start-MIN, immediate):
        return 'missed_deadline'
    shadow.seal(path, dict(name=NAME, panel=PANEL, decision=s.iso(decision),
                           sealed=s.iso(closed), start=s.iso(start), immediate=s.iso(immediate),
                           sources=meta, rows=rows, short_storm=strong, **extra))
    return 'issued'


def issued(folder, begin, cut):
    """Uma emissão por intervalo. Não aceitar atualização posterior ao início da janela."""
    for path in sorted((folder/'issues').glob('*/*.json.gz')):
        start = datetime.strptime(path.name, '%Y-%m-%dT%H%M.json.gz').replace(tzinfo=s.UTC)
        if not begin <= start <= cut+STEP:
            continue
        doc, _ = shadow.unseal(path)
        decision, closed = utc(doc['decision']), utc(doc['sealed'])
        if closed > cut:
            continue
        if (doc['name'] != NAME or doc['panel'] != PANEL or doc['start'] != s.iso(start)
                or path != filename(folder, start) or start.minute % 15
                or not start-STEP <= decision <= closed <= start-MIN
                or not closed <= utc(doc['immediate']) <= start+MIN
                or doc['rows'].keys() != SITES.keys()):
            raise ValueError('Emissão imediata incompatível')
        blu = doc['sources']['blu']
        if blu['rows']:
            retrieved = utc(blu['retrieved'])
            if not start-STEP <= retrieved <= decision or any(
                    k not in NEIGHBORHOODS or not retrieved-STEP <= utc(v['end']) <= retrieved
                    for k, v in blu['rows'].items()):
                raise ValueError('Medição municipal fora da janela')
        for key in ('goes', 'radar'):
            times = list(map(utc, doc['sources'][key].get('ends', [])))
            if times and not (len(times) == 3 and times[0] < times[1] < times[2] <= decision
                              and decision-times[2] <= goes_rain.MAX_AGE):
                raise ValueError('Imagens incompatíveis com o corte')
        glm = doc['sources']['glm']
        if glm['status'] == 'received' and not decision-STEP <= utc(glm['latest']) <= utc(glm['generated']) <= decision:
            raise ValueError('GLM fora da janela')
        yield doc


def blu_observations(folder, begin, cut):
    """Somente acumulados nativos. Duas leituras discordantes anulam a célula."""
    values = {}
    for doc in issued(folder, begin, cut):
        for point, gauge in doc['sources']['blu']['rows'].items():
            end = utc(gauge['end'])
            for key, mm in gauge['mm'].items():
                duration = int(key)
                if duration not in (15, 30, 60) or numeric(mm, 0) is None or mm > 500:
                    raise ValueError('Acumulado municipal inválido')
                index = point, end, duration
                if values.setdefault(index, mm) != mm:
                    values[index] = None
    return values


def total(values):
    return None if None in values else sum(values)


def blu_amount(obs, point, start, duration):
    # Nunca ajustar pelo relógio mais próximo. Se necessário somar intervalos
    # menores completos e sem sobreposição. Não repartir uma medição maior.
    end = start+duration*MIN
    key = point, end, duration
    if key in obs or duration == 15:
        return obs.get(key)
    half = duration//2
    return total([blu_amount(obs, point, t, half) for t in (start, start+half*MIN)])


class Contrast:
    """Uma interseção independente para cada método e sua referência."""

    def __init__(self, binary=False):
        self.binary = binary
        self.mm = [Scores(), Scores()]
        self.rain = [Scores(.5), Scores(.5)]
        self.available = self.measured = self.closed = 0

    def add(self, test, base, obs):
        self.closed += 1
        self.available += int(test is not None)
        self.measured += int(obs is not None)
        if None in (test, base, obs):
            return
        for value, mm, event in zip((test, base), self.mm, self.rain):
            if not self.binary:
                mm.add(value, obs)
            event.add(int(value if self.binary else value >= .2), int(obs >= .2))

    def summary(self):
        result = dict(closed=self.closed, available=self.available, measured=self.measured,
                      common=self.rain[0].n)
        for name, mm, event in zip(('test', 'base'), self.mm, self.rain):
            result[name] = dict(mae=mm.summary()['mae'], hits=event.tp,
                                false_alarms=event.fp, misses=event.fn, correct_negatives=event.tn)
        return result


def comparisons():
    return {name: Contrast(name == 'glm') for name in ('combined', 'goes', 'radar', 'glm')}


def compare(scores, row, m, observed, local):
    key = str(m)
    estimate = row['combined'][key]
    baseline = row['goes']['persistence'][key]
    if local:
        gauge = row['last_15_mm']
        baseline = gauge*m/15 if gauge is not None else None
    scores['combined'].add(estimate, baseline, observed)
    for source in ('goes', 'radar'):
        scores[source].add(row[source]['motion'][key], row[source]['persistence'][key], observed)
    # Experimento binário, sem atribuir volume ou probabilidade a um flash.
    # Medir o custo de elevar um sinal fraco apenas com apoio de chuva local.
    wet = None if estimate is None else estimate >= .2
    scores['glm'].add(row['combined_glm'][key], wet, observed)


def report(folder, now, data=None):
    begin = now-WINDOW
    municipal = blu_observations(folder, begin, now)
    national = shadow.records(data, begin, now)[2] if data is not None else None
    groups = {'blumenau': {m: comparisons() for m in DURATIONS}}
    if national is not None:
        groups['national'] = {m: comparisons() for m in (60, 120)}
    strong = dict(model=short_storm.MODEL, issues=0, threshold_mm=short_storm.LEVEL,
                  scores={area: short_storm.windows() for area in groups})
    status = {name: Counter() for name in ('blu', 'glm', 'goes', 'radar')}
    routes = Counter()
    issues = 0
    direct, advance = {}, {}
    showers = pulse.window() if national is not None else None
    first = latest = None
    timing = latency.Audit(DURATIONS)
    for doc in issued(folder, begin, now):
        timing.add(doc)
        routes[doc['sources']['glm'].get('route', 'cache_only')] += 1
        start = utc(doc['start'])
        issues += 1
        first = first or start
        latest = doc
        if 'advance' in doc:
            coverage.collect(advance, doc)
            direct[start] = {m: {point for point, r in doc['rows'].items()
                                 if r['combined'][m] is not None} for m in ('15', '60')}
        event = doc.get('pulse', {})
        if (showers is not None and event.get('model') == pulse.MODEL
                and not start.minute and start+120*MIN <= now):
            for point in shadow.SITES:
                previous, current, following = (shadow.observation(national, point, start+i*MIN)
                                                for i in (0, 60, 120))
                pulse.add(showers, event['rows'][point], previous, current, following)
        trial = doc.get('short_storm', {})
        eligible = trial.get('model') == short_storm.MODEL
        if eligible:
            strong['issues'] += 1
        for name, counter in status.items():
            counter[doc['sources'][name]['status']] += 1
        for point, row in doc['rows'].items():
            local = point in NEIGHBORHOODS
            if not local and (national is None or start.minute):
                continue
            if eligible:
                scores = strong['scores']['blumenau' if local else 'national']
                for h in short_storm.HOURS:
                    end = start + h*60*MIN
                    if end <= now:
                        value, previous = (
                            blu_amount(municipal, point, t-60*MIN, 60) if local
                            else shadow.observation(national, point, t)
                            for t in (end, end-60*MIN))
                        short_storm.add(scores[str(h)], trial['rows'][point][str(h)], value,
                                        previous=previous)
            for m, scores in groups['blumenau' if local else 'national'].items():
                if start+m*MIN > now:
                    continue
                if local:
                    value = blu_amount(municipal, point, start, m)
                else:
                    value = total([shadow.observation(national, point, start+i*MIN)
                                   for i in range(60, m+1, 60)])
                compare(scores, row, m, value, local)
    blocks = {area: {str(m): {name: item.summary() for name, item in group.items()}
                     for m, group in durations.items()} for area, durations in groups.items()}
    # Contar também lacunas entre emissões e no fim da série. O próximo início
    # só é devido se já tiver sido emitido, pois o quarto atual ainda está aberto.
    last = max(next_slot(now)-STEP, utc(latest['start'])) if latest else None
    slots = ((last-first)//STEP)+1 if first else 0
    def measure(point, end, minutes):
        if point in NEIGHBORHOODS:
            return blu_amount(municipal, point, end-minutes*MIN, minutes)
        return shadow.observation(national, point, end) if national is not None else None

    extra = coverage.summarize(advance, direct, last, now, SITES, NEIGHBORHOODS, measure)
    return dict(experiment=NAME, since=s.iso(begin), as_of=s.iso(now), publish_allowed=False,
                latency=timing.summary(slots), glm_routes=routes,
                first_start=s.iso(first) if first else None, slots=slots, missing_slots=slots-issues,
                issues=issues, sources=status, scores=blocks, latest=latest, short_storm=strong, advance=extra, pulse=showers)


def markdown(result):
    labels = {'combined':'Combinação', 'goes':'Movimento GOES',
              'radar':'Movimento radar', 'glm':'Sinal com GLM'}
    lines = ['# Chuva em 15, 30, 60 e 120 minutos', '',
             'Ensaio experimental sem uso nos aplicativos. Horários em UTC.', '',
             f"De {result['since']} até {result['as_of']}. Emissões registradas · {result['issues']}.", '']
    if result['slots']:
        lines += [f"Desde {result['first_start']}, faltaram {result['missing_slots']} de {result['slots']} janelas. "
                  "O placar considera só janelas emitidas.", '']
    lines += ['Rodadas com dados disponíveis para o ensaio, antes de validar cada ponto.', '']
    for name, label in [('blu','AlertaBlu'), ('goes','GOES-19 RRQPE'), ('glm','GOES-19 GLM'), ('radar','Radar')]:
        lines.append(f"- {label} · {result['sources'][name].get('received',0)}")
    for status, label in BLU_FAILURES.items():
        n = result['sources']['blu'].get(status, 0)
        if n:
            lines.append(f"- AlertaBlu · {label} · {n}")
    for status, label in [('partial', 'boletim parcial'), ('stale', 'boletim vencido'),
                          ('unavailable', 'sem boletim válido')]:
        n = result['sources']['glm'].get(status, 0)
        if n:
            lines.append(f"- GLM · {label} · {n}")
    for route, label in [('cache', 'cache disponível'), ('direct', 'recuperado na NOAA'),
                         ('failed', 'tentativa sem boletim utilizável'),
                         ('insufficient_time', 'prazo insuficiente para recuperar')]:
        n = result.get('glm_routes', {}).get(route, 0)
        if n:
            lines.append(f"- GLM · {label} · {n}")
    for status, label in [('disabled', 'sem fonte de taxa configurada'),
                          ('stale_or_missing', 'sem sequência válida ou recente'),
                          ('unavailable', 'falha na leitura')]:
        n = result['sources']['radar'].get(status, 0)
        if n:
            lines.append(f"- Radar · {label} · {n}")
    for status, label in [('no_eligible_scans', 'catálogo sem quadros elegíveis'),
                          ('stale', 'quadro vencido'), ('incomplete', 'sequência incompleta'),
                          ('size_limit', 'tamanho excessivo'), ('disabled', 'coleta desligada'),
                          ('unavailable', 'falha na coleta ou leitura')]:
        n = result['sources']['goes'].get(status, 0)
        if n:
            lines.append(f"- RRQPE · {label} · {n}")
    if 'latency' in result:
        lines += latency.markdown(result['latency'])
    if result['latest']:
        doc = result['latest']
        product = doc['sources']['goes'].get('product')
        if product == goes_rain.PRODUCT:
            lines += ['', f"Produto da última rodada · {goes_rain.PRODUCT}."]
        lines += ['', f"Última emissão concluída em {doc['sealed']}. Janelas imediatas a partir de "
                  f"{doc['immediate']}. Janelas para verificação a partir de {doc['start']}.", '',
                  'Os acumulados imediatos estão no campo `latest.rows[ponto].immediate` do '
                  '[JSON](nowcast.json), com a duração em minutos. Confira as datas antes de interpretar os dados.']
        lines += ['', '| Janela | Previsões imediatas / pontos | Movimento validado para a janela de verificação |',
                  '|---:|---:|---:|']
        for m in map(str, DURATIONS):
            available = sum(r['immediate'][m] is not None for r in doc['rows'].values())
            movement = sum(any(r[k]['motion'][m] is not None for k in ('goes', 'radar'))
                           for r in doc['rows'].values())
            lines.append(f"| {m} min | {available} / {len(SITES)} | {movement} |")
    lines += ['', 'A comparação usa janelas completas iniciadas em quartos de hora. Chuva significa '
              'pelo menos 0,2 mm no intervalo. Comparamos cada teste à sua referência nos mesmos pares. '
              'Os números de cada dupla mostram primeiro o teste e depois a referência. '
              'Uma lacuna não equivale a tempo seco.', '',
              'O movimento de cada campo compete com a taxa inicial mantida. O teste com GLM compara '
              'sinais binários com e sem flashes próximos. Sem valor em mm para esse teste.']
    for area, durations in result['scores'].items():
        lines += ['', '## Blumenau · oito bairros' if area == 'blumenau' else '## Brasil · 90 estações', '',
                  ('Referência da combinação · persistência dos últimos 15 minutos do pluviômetro. '
                   'As imagens usam o centroide do bairro, com erro de localização possível.'
                   if area == 'blumenau' else
                   'Referência da combinação · persistência do GOES. Apenas janelas iniciadas em hora cheia.'), '',
                  '| Min | Teste | Medidos / encerrados | Previsões | Pares | Erro absoluto médio (mm) | Acertos de chuva | Falsos sinais | Perdas |',
                  '|---:|---|---:|---:|---:|---:|---:|---:|---:|']
        for duration, group in durations.items():
            for name, item in group.items():
                if name != 'combined' and not item['available']:
                    continue
                def pair(field):
                    a, b = item['test'][field], item['base'][field]
                    if not item['common'] or a is None:
                        return '—'
                    return f'{a:.3f} / {b:.3f}'.replace('.', ',') if field == 'mae' else f'{a} / {b}'
                lines.append(f"| {duration} | {labels[name]} | {item['measured']} / {item['closed']} "
                             f"| {item['available']} | {item['common']} | {pair('mae')} | {pair('hits')} "
                             f"| {pair('false_alarms')} | {pair('misses')} |")
    lines += coverage.markdown(result['advance'])
    if result['pulse'] is not None:
        lines += pulse.markdown(result['pulse'])
    lines += short_storm.markdown(result['short_storm'])
    lines += ['', 'As janelas se sobrepõem e os bairros são próximos. A contagem de pares não representa '
              'tempestades independentes. [Método e limites](https://github.com/antrologos/tempo-no-caminho/blob/main/lab/IMEDIATO.md)', '']
    return '\n'.join(lines)


def capture(folder, cache, *, clock=s.now, pause=sleep, **kwargs):
    """Reservar um minuto para a coleta além do minuto de margem obrigatória."""
    now = clock()
    remaining = next_slot(now) - now
    if remaining <= 2*MIN:
        # Nenhuma fonte foi consultada. Recalcular tudo na janela seguinte.
        pause(remaining.total_seconds())
    return issue(folder, cache, clock=clock, **kwargs)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--store', type=Path, required=True)
    cli.add_argument('--data', type=Path)
    cli.add_argument('--cache', type=Path)
    cli.add_argument('--freeze', action='store_true')
    cli.add_argument('--goes', action='store_true')
    cli.add_argument('--glm-if-needed', action='store_true',
                     help='Consultar o GLM da NOAA apenas se faltar boletim utilizável')
    cli.add_argument('--output', type=Path)
    args = cli.parse_args()
    if args.freeze:
        if args.cache is None:
            cli.error('Informe --cache para a captura')
        print(capture(args.store, args.cache, goes=goes_rain.frames if args.goes else None,
                      recover_glm=args.glm_if_needed))
    if args.output:
        result = report(args.store, s.now(), args.data)
        atomic(args.output/'nowcast.json', encode(result))
        atomic(args.output/'nowcast.md', markdown(result).encode())
    elif not args.freeze:
        cli.error('Informe --freeze ou --output')


if __name__ == '__main__':
    main()
