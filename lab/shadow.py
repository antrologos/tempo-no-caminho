"""Previsões concorrentes datadas. Nenhuma função altera os aplicativos."""
from __future__ import annotations

import argparse
from collections import Counter
from datetime import timedelta
import gzip
import json
from pathlib import Path

from . import extremes as ex, operational as op, shadow_models as methods, sources as s
from . import shadow_review as audit
from .collect import HOUR, atomic, encode, read
from .route_eval import measured, probability
from . import route_eval
from .science import models, archive
from .science.archive import ENSEMBLES, MEMBERS, batches, hour_matches, read_batch, utc

DAY = 24 * HOUR
FIRST = utc('2026-12-21T00:00:00Z')
LOCK = utc('2027-03-29T00:00:00Z')
STOP = utc('2027-09-27T00:00:00Z')
FINAL = utc('2027-10-04T00:00:00Z')
TASKS = {'rain': 'Caminho · pelo menos 0,2 mm', 'heavy': 'Caminho · pelo menos 6 mm',
         'point': 'Ponto · mais de 0,1 mm'}
SITES = {p['point_id']: dict(p, network=op.NETWORK[panel.name])
         for panel in (s.STATIONS, s.CEMADEN) for p in s.read_panel(panel)}


def protocol():
    # A unidade de comparação é a versão do procedimento, não o valor ajustado a cada dia.
    import inspect
    files = [Path(m.__file__) for m in (methods, models, audit, archive)] + [Path(__file__)]
    bound = [inspect.getsource(fn).encode() for fn in
             (ex.selected, op.observations, op.references, route_eval.measured, route_eval.probability)]
    rules = encode(dict(members=MEMBERS, families=ENSEMBLES, events=ex.EVENTS,
                        sites=s.digest(encode(SITES)), networks=op.NETWORK))
    return dict(name=audit.PROTOCOL, sha256=s.digest(b'\0'.join([rules, *bound, *(p.read_bytes() for p in files)])),
                start=s.iso(FIRST), lock=s.iso(LOCK), stop=s.iso(STOP), final=s.iso(FINAL))


def seal(path, record):
    if path.exists():
        raise FileExistsError(path)
    payload = dict(record=record, sha256=s.digest(encode(record)))
    atomic(path, gzip.compress(encode(payload), compresslevel=4, mtime=0))
    return payload['sha256']


def unseal(path):
    payload = json.loads(gzip.decompress(path.read_bytes()))
    if payload['sha256'] != s.digest(encode(payload['record'])):
        raise ValueError('Ensaio alterado ' + path.name)
    return payload['record'], payload['sha256']


def lead(hours):
    return '0-6h' if hours < 6 else '6-18h' if hours < 18 else '18-48h' if hours < 48 else '48-72h'


def outcome(task, mm):
    return int(mm > .1 if task == 'point' else mm >= ex.EVENTS[task][1])


def features(row, task, point_probability, decision):
    if task == 'point':
        values = point_probability or {}
        p = probability(values.get('p'))
        members = [values.get(k) for k in ENSEMBLES]
        if None in members:
            members = None
    else:
        p = probability(row['app'].get(ex.EVENTS[task][0]))
        members = [probability(row[task].get(k)) for k in ENSEMBLES]
        if None in members:
            members = None
    if p is None:
        return None
    start = utc(row['end']) - HOUR
    ahead = (start - decision)/HOUR
    if not 0 <= ahead < 72:
        raise ValueError('Antecedência fora do protocolo')
    return dict(day=start.date().isoformat(), point=row['point'], region=row['region'],
                lead=lead(ahead), p=p, members=members)


def native(batch, counts):
    # A chance best_match tem alvo próprio. O volume best_match não é uma probabilidade.
    out = {}
    for r in read_batch(batch, counts):
        model = r['model']
        if model not in (*ENSEMBLES, 'best_match') or not hour_matches(r, utc(r['valid_at']), required=True):
            continue
        record = out.setdefault((r['point_id'],r['valid_at']), {})
        if model == 'best_match':
            record['p'] = probability(r['values'].get('provider_probability'))
        else:
            mm = r['values'].get('members_mm')
            if (isinstance(mm,list) and len(mm)==MEMBERS[model[9:]][1] and
                    all(op.numeric(v,0) is not None for v in mm)):
                record[model] = sum(v > .1 for v in mm)/len(mm)
    return out


def records(data, begin, cut):
    counts = Counter()
    files, panels = batches(data, begin-72*HOUR, cut, counts)
    obs = op.observations(files, panels, SITES, begin, cut, counts)
    return files, panels, obs, counts


def initial(data, start, cutoff):
    """Apenas para ajuste inicial. Nenhum resultado do passado pontua um candidato novo."""
    stop = min(cutoff, FIRST+timedelta(seconds=1))
    if start >= stop:
        return
    counts = Counter()
    files, panels = batches(data, start-72*HOUR, stop, counts)
    native_by_id = {b[2]['sha256']: native(b, counts) for b in files['forecasts']
                    if panels[b[2]['panel_sha256']] in op.NETWORK}
    for meta, row, end, _ in ex.selected(files, panels, data.parent/'benchmarks', SITES, start, stop, counts):
        pp = native_by_id[meta['input']].get((row['point'],row['end']))
        yield row['point'], end, {k: features(row, k, pp, utc(meta['decision_at'])) for k in TASKS}


def model_key(at):
    # Um único ajuste imutável para toda a confirmação, incluindo as emissões anteriores
    # à primeira hora de teste. Nunca reestimar com medições do período reservado.
    return 'confirm' if LOCK <= at < STOP else at.date().isoformat()


def stored(folder, begin, cutoff):
    """Último lote elegível antes da hora, igual para todos os métodos, inclusive nas falhas."""
    latest = {}
    models_seen = {}
    # Um lote decidido neste dia nunca pode rever uma hora de um dia anterior.
    # Liberar os dados encerrados em vez de carregar meses inteiros de cenários.
    previous_day = None
    for path in sorted((folder/'forecasts').glob('*/*.gz')):
        day = utc(path.name[:10]+'T00:00:00Z')
        if day+4*DAY < begin or day >= cutoff:
            continue
        if day != previous_day:
            for point,end in sorted(key for key in latest if key[1] <= day):
                yield point,end,latest.pop((point,end))[1]
            previous_day = day
        record, _ = unseal(path)
        at = utc(record['sealed_at'])
        if at >= cutoff:
            continue
        decision = utc(record['decision_at'])
        key = record['fit']
        if (decision.date() != day.date() or path.name != day.date().isoformat()+'-'+record['input']+'.json.gz'):
            raise ValueError('Nome ou data incorreta no arquivo de ensaio')
        if key != model_key(at) or not decision <= utc(record['generated_at']) <= at <= decision+12*HOUR:
            raise ValueError('Cronologia do ensaio inválida')
        if key not in models_seen:
            config, sig = unseal(folder/'models'/(key+'.json.gz'))
            models_seen[key] = sig, utc(config['cutoff'])
        sig, train_end = models_seen[key]
        if sig != record['model_digest'] or train_end > at or (key=='confirm' and train_end != LOCK):
            raise ValueError('Ajuste incompatível com a previsão')
        seen = set()
        for item in record['rows']:
            end = utc(item['end'])
            start, point = end-HOUR, item['point']
            if (at+HOUR > start or start >= decision+72*HOUR or point not in SITES or
                    end.minute or end.second or end.microsecond or (point,end) in seen):
                raise ValueError('Hora, estação ou duplicata inválida')
            seen.add((point,end))
            if any(
                    v['x']['point'] != point or v['x']['region'] != SITES[point]['region'] or
                    v['x']['day'] != start.date().isoformat() or v['x']['lead'] != lead((start-at)/HOUR)
                    for v in item['tasks'].values()):
                raise ValueError('Características divergentes da emissão')
            if not begin <= start or end >= cutoff:
                continue
            if LOCK <= start < STOP and key != 'confirm':
                continue
            priority = decision, at, record['input']
            previous = latest.get((point,end))
            if not previous or previous[0] < priority:
                latest[point,end] = priority, dict(item,release=record['release'],engine=record['engine'])
    for (point,end), (_,item) in sorted(latest.items()):
        yield point, end, item


def observation(obs, point, end):
    site = SITES[point]
    return measured(obs, point, site['network'], end, site)[0]


def fit_daily(data, folder, now):
    key = model_key(now)
    path = folder/'models'/(key+'.json.gz')
    if path.exists():
        fit, sig = unseal(path)
        cutoff = utc(fit['cutoff'])
        if cutoff > now or (key == 'confirm' and cutoff != LOCK) or model_key(cutoff) != key:
            raise ValueError('Ajuste de outra data')
        return fit, sig
    cutoff = LOCK if key == 'confirm' else now
    start = max(ex.LAUNCH, cutoff-90*DAY)
    _, _, obs, _ = records(data, start, cutoff)
    train = {k:[] for k in TASKS}

    def add(point, end, xs):
        mm = observation(obs, point, end)
        if mm is not None:
            for k, x in xs.items():
                if x is not None:
                    train[k].append(dict(x, y=outcome(k, mm)))

    for a,b,c in initial(data, start, cutoff):
        add(a,b,c)
    for point,end,item in stored(folder, max(start,FIRST), cutoff):
        add(point,end,{k:v['x'] for k,v in item['tasks'].items()})
    fitted = {}
    for task, values in train.items():
        fitted[task] = dict(n=len(values), events=sum(v['y'] for v in values),
                            rows_digest=s.digest(encode(values)), model=methods.fit(values))
    result = dict(begin=s.iso(start), cutoff=s.iso(cutoff), tasks=fitted)
    return result, seal(path, result)


def predict(model, x):
    estimates = methods.predict(model, x)
    if set(estimates) - {'base_rate','bayes','logistic','stack'}:
        raise ValueError('Método sem registro')
    estimates = {**estimates, 'dry':0.}
    if x['members'] is not None:
        estimates['equal'] = sum(x['members'])/3
    if any(probability(p) is None for p in estimates.values()):
        raise ValueError('Probabilidade inválida')
    return estimates


def issue(data, folder, now, clock):
    files, panels = batches(data, now-12*HOUR, now, Counter())
    n = 0
    fit, signature = fit_daily(data, folder, now)
    for batch in files['forecasts']:
        decision, raw, info = batch
        panel = panels[info['panel_sha256']]
        if panel not in op.NETWORK:
            continue
        ref = info['sha256']
        if s.digest(raw.read_bytes()) != ref:
            raise ValueError('Lote alterado')
        path = folder/'forecasts'/decision.strftime('%Y-%m')/(decision.date().isoformat()+'-'+ref+'.json.gz')
        if path.exists():
            continue
        opfile = data.parent/'benchmarks'/decision.strftime('%Y/%m/%d')/(ref+'.json')
        if not opfile.exists():
            continue
        meta = json.loads(opfile.read_bytes())
        generated = utc(meta['generated_at'])
        source = opfile.with_suffix('.jsonl.gz')
        if (meta['input']!=ref or meta['panel']!=panel or utc(meta['decision_at'])!=decision or
                generated<decision or meta['sha256']!=s.digest(source.read_bytes())):
            raise ValueError('Referência operacional incompatível')
        if generated > now or generated-decision > HOUR/2:
            continue
        by_id = native(batch,Counter())
        pending, seen = [], set()
        for row in read(source):
            point, end = row['point'], utc(row['end'])
            if ((point,end) in seen or SITES[point]['network'] != op.NETWORK[panel] or
                    row['region'] != SITES[point]['region'] or end.minute or end.second or end.microsecond):
                raise ValueError('Identidade do ponto ou hora inválida')
            seen.add((point,end))
            if end-HOUR < now+HOUR:
                continue
            pp = by_id.get((point,row['end']))
            tasks = {}
            for task in TASKS:
                x = features(row,task,pp,now)
                if x:
                    tasks[task] = dict(x=x, preds=predict(fit['tasks'][task]['model'],x))
            # Os eventos são encaixados. Projetar apenas os candidatos que
            # cruzaram os limiares. Não alterar probabilidades de referência.
            if 'heavy' in tasks and 'rain' in tasks:
                for k in audit.CANDIDATES:
                    heavy, rain = tasks['heavy']['preds'], tasks['rain']['preds']
                    if k in heavy and k in rain:
                        heavy[k] = min(heavy[k], rain[k])
            pending.append(dict(point=point,end=row['end'],tasks=tasks))
        if len(seen) != meta['records']:
            raise ValueError('Número de registros divergente')
        at = clock()
        if at < now or model_key(at) != model_key(now):
            raise ValueError('Mudança de relógio ou dia durante a emissão')
        # Uma hora de margem para o lançamento público. Sem remendar previsões antigas.
        pending = [row for row in pending if utc(row['end'])-2*HOUR >= at
                   and lead((utc(row['end'])-HOUR-at)/HOUR) == lead((utc(row['end'])-HOUR-now)/HOUR)]
        if not pending or at > decision+12*HOUR:
            continue
        seal(path, dict(input=ref, decision_at=meta['decision_at'], generated_at=meta['generated_at'],
                        sealed_at=s.iso(at), release=meta['release'], engine=meta['engine'],
                        fit=model_key(at), model_digest=signature, rows=pending))
        n += len(pending)
    return n


def score(data, folder, cut):
    # Regras fixas. Não entregar placares parciais da amostra de confirmação.
    end = min(cut, FINAL)
    reviews = {k:audit.Review(as_of=end) for k in TASKS}
    missing, engines, leads = Counter(), Counter(), Counter()
    if end > FIRST:
        _, _, obs, _ = records(data, FIRST, end)
        for point, hour, item in stored(folder, FIRST, end):
            if hour-HOUR >= STOP or (hour-HOUR >= LOCK and end < FINAL):
                continue
            mm = observation(obs, point, hour)
            if mm is None:
                missing['observations'] += 1
                continue
            engines[item['release']+' / '+item['engine']] += 1
            if 'rain' in item['tasks']:
                leads[item['tasks']['rain']['x']['lead']] += 1
            for k in TASKS:
                if k not in item['tasks']:
                    missing[k] += 1
                    continue
                v = item['tasks'][k]
                reviews[k].add(dict(point=point, day=(hour-HOUR).date().isoformat(),
                                    region=SITES[point]['region'], lead=v['x']['lead'], p=v['x']['p'],
                                    y=outcome(k, mm), preds=v['preds']))
    return dict(through_exclusive=s.iso(end), gaps=dict(missing),
                versions=dict(engines), rain_leads=dict(leads),
                evaluations={k:trial.finish() for k,trial in reviews.items()})


def summary(folder, now):
    # Nunca chamar de verificadas as horas que ainda estão no futuro.
    pending = set()
    versions = Counter()
    count = 0
    last = None
    for path in sorted((folder/'forecasts').glob('*/*.gz')):
        if utc(path.name[:10]+'T00:00:00Z')+4*DAY < now:
            continue
        record, _ = unseal(path)
        at = utc(record['sealed_at'])
        if at >= now:
            continue
        last = max(last or at, at)
        for r in record['rows']:
            if utc(r['end']) >= now:
                count += 1
                pending.add((r['point'],r['end']))
                versions[record['release']] += 1
    return dict(last_seal=s.iso(last) if last else None, pending_snapshots=count,
                unique_pending=len(pending), versions_pending=dict(versions))


def run(data, output, *, freeze=False, clock=s.now):
    now = clock()
    folder = data.parent/'trials'/audit.PROTOCOL
    identity = protocol()
    registration = folder/'protocol.json'
    if not registration.exists() and freeze:
        if list(folder.glob('**/*.gz')):
            raise ValueError('Protocolo ausente em arquivo não vazio')
        atomic(registration,encode(identity))
    if not registration.exists() or json.loads(registration.read_bytes()) != identity:
        raise ValueError('Protocolo ausente ou alterado. Registrar uma nova série separada.')
    n = 0
    if freeze and now < STOP:
        n = issue(data,folder,now,clock)
    # O corte posterior inclui os arquivos recém-lacrados somente no inventário.
    now = max(now,clock())
    # Uma única leitura do desenvolvimento após sete dias para revisões. Durante
    # a confirmação, os novos resultados ficam fora da leitura e do treino.
    fixed = FINAL if now >= FINAL else LOCK+7*DAY
    snapshot = folder/('final.json.gz' if now >= FINAL else 'exploration.json.gz')
    if now >= fixed and snapshot.exists():
        result, _ = unseal(snapshot)
        if utc(result['through_exclusive']) != fixed:
            raise ValueError('Corte divergente no relatório fechado')
    else:
        result = score(data,folder,min(now,fixed))
        if now >= fixed and freeze:
            seal(snapshot,result)
    fitfile = folder/'models'/(('confirm' if now >= LOCK else model_key(now))+'.json.gz')
    fit = None
    if fitfile.exists():
        record, _ = unseal(fitfile)
        if utc(record['cutoff'])<=now:
            fit = dict(begin=record['begin'], cutoff=record['cutoff'],
                       tasks={key:dict(item['model']['metadata'],events=item['events'])
                              for key,item in record['tasks'].items()})
    report = dict(schema=1, protocol=identity, as_of=s.iso(now), publish_allowed=False,
                  training=fit, new_predictions=n, **summary(folder,now+timedelta(seconds=1)), **result)
    body = markdown(report).encode()
    atomic(output/'shadow.json',encode(report))
    atomic(output/'shadow.md',body)
    return report


def markdown(report):
    def value(v):
        return '—' if v is None else f'{v:.4f}'.replace('.',',')
    lines = ['# As correções melhoram as próximas previsões?', '',
             f"Corte de {report['as_of']} · Horários em UTC · Ensaio {audit.PROTOCOL}.", '',
             '**Os aplicativos continuam com as previsões originais.** As alternativas ficam registradas antes de cada hora. '
             'Um candidato só entra na comparação se houver medição correspondente.', '',
             f"Há **{report['unique_pending']}** combinações de estação e hora aguardando o fim do intervalo. "
             'Uma estação pode contribuir em várias horas. Reedições da mesma hora não multiplicam os acertos.', '',
             'O treino usa somente informações anteriores à emissão. As linhas de treino nunca contam como acertos do ajuste que as usou.', '']
    train = report['training']
    if train:
        lines += [f"## Dados do ajuste com corte em {train['cutoff']}", '',
                  '| Alvo por hora | Pares | Ocorrências | Dias | Estações |',
                  '|---|---:|---:|---:|---:|']
        for k, title in TASKS.items():
            d = train['tasks'][k]
            lines.append(f"| {title} | {d['rows']} | {d['events']} | {d['days']} | {d['points']} |")
        lines.append('')
    names = dict(bayes='Bayes hierárquico',logistic='Logística',stack='Combinação de três famílias')
    lines += ['## Acompanhamento exploratório', '',
              'De 21/12/2026 a 28/03/2027. O erro de Brier menor indica probabilidades melhores. '
              'Cada linha compara exatamente as mesmas estações e horas com a previsão original. '
              'As duas últimas colunas mostram candidato / original segundo um corte experimental de 30%. '
              'Esses sinais não são notificações do celular.', '',
              'O placar só abrange as versões e antecedências representadas. Para cada estação e hora, '
              'vale a rodada mais recente disponível em tempo hábil. Confira a distribuição no arquivo JSON.', '']
    for k,title in TASKS.items():
        d=report['evaluations'][k]
        p=d['support']
        lines += ['### '+title, '', f"{p['n']} pares, {p['events']} ocorrências e {p['days']} dias com dados.", '']
        if not p['n']:
            lines += ['Ainda sem horas futuras verificadas nesta janela.', '']
            continue
        lines += ['| Método | Pares | Brier | Original | Falsos | Perdas |','|---|---:|---:|---:|---:|---:|']
        for method,c in d['candidates'].items():
            q=c['comparisons']['app']
            if q['n']:
                lines.append(f"| {names[method]} | {q['n']} | {value(q['brier'])} | {value(q['brier_ref'])} | "
                             f"{q['false_alarms']} / {q['false_alarms_ref']} | {q['misses']} / {q['misses_ref']} |")
        lines += ['']
    lines += ['## Teste reservado', '',
              'O ajuste de confirmação fica fixo a partir de 29/03/2027. As 26 semanas seguintes têm uma leitura única '
              'com corte em 04/10/2027. O resultado pode solicitar revisão científica. Nenhum peso é ativado automaticamente.', '']
    status = dict(locked='aguardando o corte',insufficient_support='dados insuficientes',inconclusive='inconclusivo',
                  scientific_review='encaminhar para revisão',requires_frozen_cut='aguardando o corte fixo')
    for k,d in report['evaluations'].items():
        lines.append(f"- {TASKS[k]} · {status[d['confirmation']['status']]}")
    lines += ['', '[Critérios, referências, falhas e intervalos por bloco](shadow.json) · '
              '[Protocolo](https://github.com/antrologos/tempo-no-caminho/blob/main/lab/ENSAIO.md) · '
              '[Comparação das fontes](paired.md) · [Auditoria espacial e temporal](sources.md)', '',
              'Dados abertos de Open-Meteo, INMET, Cemaden e NOAA. Leituras do Cemaden são provisórias. '
              'Google Weather e WeatherNext 3 em tempo real ficam fora deste treino.']
    return '\n'.join(lines)+'\n'


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--data', type=Path, required=True)
    cli.add_argument('--output', type=Path, required=True)
    mode = cli.add_mutually_exclusive_group()
    mode.add_argument('--freeze', action='store_true')
    mode.add_argument('--as-of', type=utc)
    args=cli.parse_args()
    if args.as_of and args.as_of > s.now():
        cli.error('Uma data futura não pode abrir o conjunto reservado')
    if not args.data.is_dir() or not (args.data.parent/'benchmarks').is_dir():
        cli.error('Acervo ou arquivo de previsões ausente')
    run(args.data,args.output,freeze=args.freeze,clock=(lambda:args.as_of) if args.as_of else s.now)


if __name__ == '__main__':
    main()
