"""Comparações pareadas e reconstituição histórica de sinais imediatos. Sem publicar avisos."""
from __future__ import annotations

import argparse
from collections import Counter
from itertools import product
from pathlib import Path
from statistics import mean

from . import immediate_skill_replay as replay, nowcast, shadow, sources as s
from .collect import atomic, encode
from .science.archive import HOUR, numeric, utc
from .science.metrics import Scores

NAME = 'immediate-skill-v1'
KEYS = ('gauge', 'goes', 'glm')
EVENT = .2
ALERT = .30
SHRINK = 12
MIN = replay.MIN


def signals(gauge, goes, flashes):
    """Limiar em milímetros. O GLM indica atividade elétrica, sem conversão para volume."""
    return dict(gauge=gauge >= EVENT if numeric(gauge, 0) is not None else None,
                goes=goes >= EVENT if numeric(goes, 0) is not None else None,
                glm=flashes > 0 if type(flashes) is int and flashes >= 0 else None)


def binary_methods(bits):
    if any(bits[k] is None for k in KEYS):
        return None
    return dict(persistence=int(bits['gauge']), goes_persistence=int(bits['goes']),
                flashes_only=int(bits['glm']), agreement=int(sum(bits[k] for k in KEYS) >= 2))


def train(rows):
    """Frequências regularizadas em oito estados. O ajuste recebe apenas alvos do passado."""
    if not rows:
        return None
    counts = Counter(tuple(r['bits'][k] for k in KEYS) for r in rows)
    wet = Counter(tuple(r['bits'][k] for k in KEYS) for r in rows if r['mm'] >= EVENT)
    prior = (sum(wet.values()) + 1) / (len(rows) + 2)

    def rate(state, cols, center):
        matching = [x for x in counts if all(x[i] == state[i] for i in cols)]
        return ((sum(wet[x] for x in matching) + SHRINK*center) /
                (sum(counts[x] for x in matching) + SHRINK))

    table = {}
    for state in product((0, 1), repeat=3):
        alone = [rate(state, [i], prior) for i in range(3)]
        values = dict(zip(KEYS, alone))
        values.update(climatology=prior, joint=rate(state, range(3), mean(alone)))
        for i, key in enumerate(KEYS):
            keep = [j for j in range(3) if j != i]
            values['without_'+key] = rate(state, keep, mean(alone[j] for j in keep))
        table[''.join(map(str, state))] = values
    return table


def predict(bits, table):
    raw = binary_methods(bits)
    if raw is None:
        return None
    state = ''.join(str(int(bits[k])) for k in KEYS)
    return {**raw, **(table[state] if table else {})}


def score(rows):
    """Mesmo conjunto de estação e janela em todos os métodos da tabela."""
    methods = {}
    for row in rows:
        if methods and methods.keys() != row['methods'].keys():
            raise ValueError('A previsão de um método está ausente no pareamento')
        for name, prob in row['methods'].items():
            methods.setdefault(name, Scores(ALERT)).add(prob, int(row['mm'] >= EVENT))
    columns = ('n', 'brier', 'hits', 'false_alarms', 'misses', 'correct_negatives', 'csi', 'pod', 'far')
    result = {}
    for name, method in methods.items():
        values = method.summary()
        result[name] = {k: values[k] for k in columns}
    return dict(pairs=len(rows), wet=sum(r['mm'] >= EVENT for r in rows),
                points=len({r['point'] for r in rows}), starts=len({r['start'] for r in rows}),
                methods=result)


def validate(row):
    cut, start = utc(row['decision']), utc(row['start'])
    if row['lead'] not in replay.LEADS or start-cut != row['lead']*MIN:
        raise ValueError('Antecedência incorreta')
    split = 'train' if start+HOUR <= replay.LOCK else 'test'
    if (row['split'] != split or not replay.FIRST <= start <= replay.LAST
            or split == 'test' and cut < replay.LOCK):
        raise ValueError('Janela atravessa o corte entre treino e teste')
    label_cut = replay.LOCK if split == 'train' else replay.CUT
    if row['mm'] is not None and (numeric(row['mm'], 0) is None
            or not start+HOUR <= utc(row['label_known']) < label_cut):
        raise ValueError('Rótulo fora do corte')
    if row['gauge'] is not None and not (
            cut-3*HOUR <= utc(row['gauge_end']) <= utc(row['gauge_known']) < cut):
        raise ValueError('Leitura do pluviômetro fora do corte')
    if row['goes'] is not None and not cut-20*MIN <= utc(row['scan_end']) <= cut:
        raise ValueError('Imagem fora do corte')


def compare(rows):
    groups, tested, seen = {}, [], set()
    for row in rows:
        validate(row)
        key = row['point'], utc(row['start']), row['lead']
        if key in seen:
            raise ValueError('Janela repetida')
        seen.add(key)
    for lead in replay.LEADS:
        subset = [r for r in rows if r['lead'] == lead]
        samples, stats = {}, {}
        for split in ('train', 'test'):
            candidates = [r for r in subset if r['split'] == split]
            common = []
            coverage = Counter()
            for r in candidates:
                bits = signals(r['gauge'], r['goes'], r['flashes'])
                coverage.update(k for k in KEYS if bits[k] is not None)
                coverage['measured'] += int(r['mm'] is not None)
                if r['mm'] is not None and None not in bits.values():
                    common.append(dict(r, bits=bits))
            samples[split] = common
            stats[split] = dict(opportunities=len(candidates), coverage=dict(coverage),
                                pairs=len(common), wet=sum(r['mm'] >= EVENT for r in common),
                                active={k: sum(r['bits'][k] for r in common) for k in KEYS})
        table = train(samples['train'])
        pairs = [dict(r, methods=predict(r['bits'], table)) for r in samples['test']]
        stats['test'].update(score(pairs))
        stats['model'] = table
        groups[str(lead)] = stats
        tested.extend(pairs)
    return groups, tested


def historical(folder, data, output):
    rows, hashes = replay.build_rows(folder, data)
    return write_comparison(rows, hashes, output)


def write_comparison(rows, hashes, output):
    groups, tested = compare(rows)
    # Interseção extra para comparar antecedências sem trocar os locais elegíveis.
    eligible = Counter((r['point'], r['start']) for r in tested)
    shared = [r for r in tested if eligible[r['point'], r['start']] == len(replay.LEADS)]
    across = {str(lead): score([r for r in shared if r['lead'] == lead]) for lead in replay.LEADS}
    result = dict(name=NAME, mode='retrospective', across_leads=across, publish_allowed=False, event_mm=EVENT,
                  lock=s.iso(replay.LOCK), cutoff=s.iso(replay.CUT), target_minutes=60,
                  leads=groups, sources_sha256=s.digest(encode(hashes)))
    atomic(output/'immediate_skill_sources.json', encode(hashes))
    atomic(output/'immediate_skill_pairs.jsonl', b''.join(encode(r) for r in tested))
    atomic(output/'immediate_skill_replay.json', encode(result))
    return result


def native_signals(doc, point, minutes):
    """Aplicar a regra às fontes seladas da própria emissão, sem buscar novas entradas."""
    row, sources, cut = doc['rows'][point], doc['sources'], utc(doc['decision'])
    gauge, goes, flashes = None, None, None
    blu = sources['blu']
    local = blu['rows'].get(point)
    if (local and blu['status'] == 'received'
            and cut-15*MIN <= utc(local['end']) <= utc(blu['retrieved']) <= cut):
        amount = numeric(local['mm'].get('15'), 0)
        if amount is not None and amount <= 500 and amount == row['last_15_mm']:
            gauge = amount*minutes/15
    image = sources['goes']
    if image['status'] == 'received' and len(image.get('ends', ())) == 3:
        rate = numeric(row['goes']['rates'][-1], 0)
        if rate is not None and rate <= 500:
            goes = rate*minutes/60
    glm = sources['glm']
    if glm['status'] == 'received' and glm.get('received') == nowcast.lightning.SLOTS:
        flashes = row['flashes']
    return signals(gauge, goes, flashes)


def archive_report(folder, cut, data=None):
    begin = cut-nowcast.WINDOW
    local = nowcast.blu_observations(folder, begin, cut)
    national = shadow.records(data, begin, cut)[2] if data else None
    issues = list(nowcast.issued(folder, begin, cut))
    groups = {}
    for area in ('blumenau', 'national'):
        municipal = area == 'blumenau'
        if not municipal and national is None:
            continue
        sites = nowcast.NEIGHBORHOODS if municipal else shadow.SITES
        groups[area] = {}
        for m in nowcast.DURATIONS if municipal else (60, 120):
            pairs, coverage = [], Counter()
            for doc in issues:
                t = utc(doc['start'])
                if t+m*MIN > cut or (not municipal and t.minute):
                    continue
                for point in sites:
                    coverage['eligible'] += 1
                    bits = native_signals(doc, point, m)
                    coverage.update(k for k in KEYS if bits[k] is not None)
                    if municipal:
                        mm = nowcast.blu_amount(local, point, t, m)
                        methods = binary_methods(bits)
                    else:
                        mm = nowcast.total([shadow.observation(national, point, t+i*MIN)
                                            for i in range(60, m+1, 60)])
                        methods = None
                        if bits['goes'] is not None and bits['glm'] is not None:
                            methods = dict(goes_persistence=int(bits['goes']), flashes_only=int(bits['glm']),
                                           agreement=int(bits['goes'] and bits['glm']))
                    coverage['measured'] += int(mm is not None)
                    if methods is not None and mm is not None:
                        pairs.append(dict(point=point, start=doc['start'], methods=methods, mm=mm))
            groups[area][str(m)] = dict(coverage=coverage, **score(pairs))
    return dict(name=NAME, mode='sealed_inputs', publish_allowed=False, event_mm=EVENT,
                since=s.iso(begin), as_of=s.iso(cut), issues=len(issues), durations=groups)


def markdown(result):
    rows = ['# Chuva imediata com sinais combinados', '',
            'Reconstituição com insumos selados. Os aplicativos permanecem inalterados.',
            f"Até {result['as_of']} · {result['issues']} emissões · acumulado de pelo menos 0,2 mm.",
            '', 'A duração é a janela de chuva após o início previsto. Todos os métodos de cada linha usam os mesmos pares.',
            '', '| Rede | Minutos | Janelas locais | Medidas | Pares | Chuva |',
            '|---|---:|---:|---:|---:|---:|']
    details = []
    for area, groups in result['durations'].items():
        title = 'Blumenau' if area == 'blumenau' else 'Nacional'
        for minutes, panel in groups.items():
            c = panel['coverage']
            rows.append(f"| {title} | {minutes} | {c.get('eligible',0)} | {c.get('measured',0)} | "
                        f"{panel['pairs']} | {panel['wet']} |")
            for model, metrics in panel['methods'].items():
                label = {'goes_persistence': 'Taxa do GOES', 'persistence': 'Pluviômetro',
                         'flashes_only': 'Raios', 'agreement': 'Concordância'}[model]
                details.append(f"| {title} | {minutes} | {label} | {metrics['hits']} | "
                               f"{metrics['false_alarms']} | {metrics['misses']} | {metrics['correct_negatives']} |")
    rows += ['', 'Em Blumenau a concordância exige dois de três sinais. No painel horário exige GOES e GLM. '
             'O GLM indica raios próximos e serve como comparação experimental.']
    if details:
        rows += ['', '| Rede | Minutos | Método | Acertos com chuva | Falsos | Perdas | Acertos secos |',
                 '|---|---:|---|---:|---:|---:|---:|', *details]
    else:
        rows += ['', 'Ainda faltam janelas com todos os insumos e medição compatível.']
    return '\n'.join(rows)+'\n'


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    inputs = cli.add_mutually_exclusive_group(required=True)
    inputs.add_argument('--store', type=Path)
    inputs.add_argument('--archive', type=Path)
    cli.add_argument('--data', type=Path)
    cli.add_argument('--output', type=Path, required=True)
    cli.add_argument('--cutoff', type=utc)
    args = cli.parse_args()
    if args.archive:
        if not args.data or args.cutoff:
            cli.error('A reprodução NOAA exige --data e tem corte próprio.')
        historical(args.archive, args.data, args.output)
    else:
        result = archive_report(args.store, args.cutoff or s.now(), args.data)
        atomic(args.output/'immediate_skill.json', encode(result))
        atomic(args.output/'immediate_skill.md', markdown(result).encode())


if __name__ == '__main__':
    main()
