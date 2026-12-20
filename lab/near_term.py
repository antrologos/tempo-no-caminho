"""Experimento paralelo de curto prazo, sem alterar o protocolo nem os aplicativos."""
from __future__ import annotations

import argparse
from collections import Counter
from datetime import timedelta
import json
from pathlib import Path

from . import isotonic, shadow as sh, paired_sources as ps, sources as s
from .collect import HOUR, atomic, encode
from .science.archive import batches, utc
from .science.metrics import Scores

NAME = 'curto-v1'
METHODS = {'original':'Original', 'iso':'Isotônica', 'logistic':'Logística', 'bayes':'Bayes hierárquico'}
WINDOW = 30 * sh.DAY
MARGIN = timedelta(minutes=5)


def curves(inputs):
    return {k: isotonic.fit((x['p'], x['y']) for x in items) for k,items in inputs.items()}


def load_models(data, folder, now):
    """Reutiliza corte, exemplos e pesos de referência já congelados pelo laboratório."""
    root = data.parent/'trials'/sh.audit.PROTOCOL
    if json.loads((root/'protocol.json').read_bytes()) != sh.protocol():
        raise ValueError('Protocolo de origem incompatível')
    day = now.date().isoformat()
    ref, sig = sh.unseal(root/'models'/(day+'.json.gz'))
    cut = utc(ref['cutoff'])
    if cut > now or cut.date()!=now.date():
        raise ValueError('Corte do ajuste inválido')
    path = folder/'curves'/(day+'.json.gz')
    if not path.exists():
        start = utc(ref['begin'])
        _,_,obs,_ = sh.records(data,start,cut)
        train = {k:[] for k in sh.TASKS}

        def add(point,end,xs):
            mm = sh.observation(obs,point,end)
            if mm is not None:
                for k,x in xs.items():
                    if x is not None:
                        train[k].append(dict(x,y=sh.outcome(k,mm)))

        for a,b,c in sh.initial(data,start,cut):
            add(a,b,c)
        for a,b,item in sh.stored(root,max(start,sh.FIRST),cut):
            add(a,b,{k:v['x'] for k,v in item['tasks'].items()})
        for k,values in train.items():
            if s.digest(encode(values))!=ref['tasks'][k]['rows_digest']:
                raise ValueError('Treino diferente do registro original')
        sh.seal(path,dict(source=sig,cutoff=ref['cutoff'],curves=curves(train)))
    saved, digest = sh.unseal(path)
    if saved['source']!=sig or saved['cutoff']!=ref['cutoff']:
        raise ValueError('Curva não corresponde ao treinamento')
    return saved['curves'], {k:t['model'] for k,t in ref['tasks'].items()}, digest


def alternatives(xs, fits, models):
    out = {}
    for k,x in xs.items():
        if not x:
            continue
        pred = sh.methods.predict(models[k],x)
        out[k] = dict(original=x['p'],iso=isotonic.predict(fits[k],x['p']),
                      logistic=pred.get('logistic'),bayes=pred.get('bayes'))
    # O evento de 6 mm está contido no de 0,2 mm. Jamais inventar uma chance ausente.
    if 'heavy' in out:
        for key in ('iso','logistic','bayes'):
            a,b = out['heavy'][key],out.get('rain',{}).get(key)
            out['heavy'][key] = None if a is None or b is None else min(a,b)
    return out


def inputs(data, now, first):
    counts = Counter()
    files,panels = batches(data,now-24*HOUR,now,counts)
    lookup = {b[2]['sha256']:b for b in files['forecasts']}
    values = {}
    for meta,row,end,models in sh.ex.selected(files,panels,data.parent/'benchmarks',sh.SITES,
                                               first,first+2*HOUR+timedelta(seconds=1),counts):
        if utc(meta['generated_at'])>now:
            raise ValueError('Fotografia posterior à decisão')
        ref = meta['input']
        if ref not in values:
            values[ref] = ps.provider(lookup[ref],sh.SITES)
        best = values[ref].get((row['point'],end),{})
        pp = {'p':best.get('provider_probability')}
        xs = {k:sh.features(row,k,pp,utc(meta['decision_at'])) for k in sh.TASKS}
        yield (row['point'],end), dict(xs=xs,source=ref,release=meta['release'],
               collected=meta['decision_at'],generated=meta['generated_at'],
               caminho=row['app']['median'],ponto=models.get('best_match'))


def motion(frames, now, start):
    from . import advection
    if len(frames)!=3 or not now-timedelta(minutes=30)<=frames[-1][0]<=now:
        return 'stale_or_missing',{}
    if not now<start<=now+HOUR:
        return 'invalid_start',{}
    estimates = {}
    for point in sh.SITES:
        series = [(t,fields[point]) for t,fields in frames if point in fields]
        if len(series)==3:
            result = advection.forecast(series,start)
            estimates[point] = {key:result[key] for key in ('status','mm','persistence_mm')}
    return 'received',estimates


def satellite(now,start,provider):
    if provider is None:
        return dict(status='disabled'),{}
    from .goes_rain import Unavailable
    try:
        frames = provider(now,sh.SITES)
    except Unavailable:
        return dict(status='unavailable'),{}
    state, values = motion(frames,now,start)
    return dict(status=state,ends=[s.iso(t) for t,_ in frames],
                counts=Counter(v['status'] for v in values.values())),values


def issue(data,folder,now,clock,provider):
    first = now.replace(minute=0,second=0,microsecond=0)+HOUR
    if first>=sh.LOCK or first-now<MARGIN:
        return 'outside_window'
    path = folder/'issues'/first.strftime('%Y-%m/%Y-%m-%dT%H.json.gz')
    if path.exists():
        return 'already_issued'
    fits,models,signature = load_models(data,folder,now)
    raw = dict(inputs(data,now,first))
    info,images = satellite(now,first,provider)
    from . import goes_rain
    if provider is goes_rain.frames:
        info['product'] = goes_rain.PRODUCT
    rows = []
    for end in (first+HOUR,first+2*HOUR):
        if end>sh.LOCK:
            break
        for point in sh.SITES:
            record = raw.get((point,end),{}).copy()
            pred = alternatives(record.pop('xs',{}),fits,models)
            image = images.get(point) if end==first+HOUR else None
            rows.append(dict(point=point,end=s.iso(end),pred=pred,image=image,**record))
    closed = clock()
    if closed<now or closed+MARGIN>first:
        return 'missed_deadline'
    sh.seal(path,dict(name=NAME,decision=s.iso(now),sealed=s.iso(closed),first=s.iso(first),
                      curves=signature,satellite=info,rows=rows))
    return 'issued'


def issued(folder,begin,cut):
    """Uma decisão por estação e hora. Não escolher o método pelas abstenções."""
    latest, history = {}, []
    for path in sorted((folder/'issues').glob('*/*.json.gz')):
        first = utc(path.stem.split('.')[0]+':00:00Z')
        if first+2*HOUR<=begin or first>cut+HOUR:
            continue
        entry,_ = sh.unseal(path)
        at,closed = utc(entry['decision']),utc(entry['sealed'])
        if closed>cut:
            continue
        model,sig = sh.unseal(folder/'curves'/(at.date().isoformat()+'.json.gz'))
        if (entry['name']!=NAME or utc(entry['first'])!=first or first>=sh.LOCK
                or not first-HOUR<=at<=closed<=first-MARGIN
                or utc(model['cutoff'])>at or sig!=entry['curves']):
            raise ValueError('Rodada incompatível com o protocolo')
        history.append(dict(sealed=entry['sealed'], first=entry['first'], **entry['satellite']))
        seen = set()
        for row in entry['rows']:
            end,point = utc(row['end']),row['point']
            key = point,end
            if (point not in sh.SITES or key in seen or end not in (first+HOUR,first+2*HOUR)
                    or end>sh.LOCK or (row['image'] and end!=first+HOUR)
                    or ('source' in row and not utc(row['collected'])<=utc(row['generated'])<=at)):
                raise ValueError('Entrada incompatível com a emissão')
            seen.add(key)
            if end-HOUR>=begin:
                latest[key] = row
        if len(seen)!=len(sh.SITES)*(1 if first+HOUR==sh.LOCK else 2):
            raise ValueError('Emissão truncada')
    return latest,history


def evaluate(entries):
    """Comparar somente os mesmos pares. Ausência de método não conta como tempo seco."""
    results = {}
    for task in sh.TASKS:
        usable = [(r['pred'][task],sh.outcome(task,mm)) for r,mm in entries
                  if task in r['pred'] and mm is not None]
        common = [(p,y) for p,y in usable if all(p[k] is not None for k in METHODS)]
        scores = {}
        for key in METHODS:
            score = Scores(.30)
            for pred,y in common:
                score.add(pred[key],y)
            scores[key] = sh.ex.metrics(score)
        results[task] = dict(available=len(usable), common=len(common),
                             events=sum(y for _,y in common), scores=scores)
    return results


def movement(entries):
    values = []
    for row,mm in entries:
        image = row['image']
        if not image or mm is None or image['status']!='ok':
            continue
        vs = dict(motion=image['mm'],persistence=image['persistence_mm'],
                  caminho=row.get('caminho'),ponto=row.get('ponto'))
        if all(sh.op.numeric(v,0) is not None for v in vs.values()):
            values.append((vs,mm))
    scores = {}
    for name in ('motion','persistence','caminho','ponto'):
        volumes = Scores()
        rain,heavy = Scores(.5),Scores(.5)
        for vs,mm in values:
            v = vs[name]
            volumes.add(v,mm)
            rain.add(int(v>=.2),int(mm>=.2))
            heavy.add(int(v>=6),int(mm>=6))
        scores[name] = dict(mae=volumes.summary()['mae'],rain=sh.ex.metrics(rain),heavy=sh.ex.metrics(heavy))
    return dict(common=len(values), available=sum(bool(r['image'] and r['image']['status']=='ok')
                                                 for r,_ in entries),scores=scores)


def report(data,folder,now):
    stop = min(now,sh.LOCK+7*sh.DAY)
    begin = max(sh.ex.LAUNCH,min(stop,sh.LOCK)-WINDOW)
    snapshots,history = issued(folder,begin,stop)
    ready = {key:r for key,r in snapshots.items() if key[1]<stop}
    obs = sh.records(data,begin,stop)[2] if ready else {}
    pairs = [(r,sh.observation(obs,p,end)) for (p,end),r in ready.items()]
    return dict(experiment=NAME,as_of=s.iso(stop),publish_allowed=False,
                since=s.iso(begin),pending=len(snapshots)-len(ready),closed=len(ready),
                measured=sum(mm is not None for _,mm in pairs),
                calibration=evaluate(pairs),motion=movement(pairs),
                captures=history,coverage=Counter(item['status'] for item in history))


def markdown(result):
    def num(x):
        return '—' if x is None else f'{x:.4f}'.replace('.',',')
    lines = ['# Quanto erramos nas duas próximas horas completas?', '',
             'Experimento de curto prazo. Nenhum ajuste deste ensaio está ativo nos aplicativos.', '',
             f"De {result['since']} até {result['as_of']} (UTC). Estações e horas com medição "
             f"{result['measured']} de {result['closed']} encerradas. Pendentes {result['pending']}.",
             '', '## Probabilidade de chuva', '',
             'Corte de 30% para simular um sinal. Brier menor indica menor erro. Somente pares com todos os '
             'métodos entram nas contagens. Cada estação pode contribuir em várias horas.', '',
             '| Evento | Método | Pares | Detectadas | Falsos sinais | Perdas | Brier |',
             '|---|---|---:|---:|---:|---:|---:|']
    for k,title in sh.TASKS.items():
        block=result['calibration'][k]
        if not block['common']:
            lines.append(f"| {title} | Aguardando pares | 0 | — | — | — | — |")
            continue
        for key,label in METHODS.items():
            v=block['scores'][key]
            lines.append(f"| {title} | {label} | {v['n']} | {v['hits']} | {v['false_alarms']} | {v['misses']} | {num(v['brier'])} |")
    motion=result['motion']
    lines += ['', '## Movimento da chuva estimada pelo satélite GOES-19', '',
              f"Rodadas com os três quadros válidos · {result['coverage'].get('received',0)} de {len(result['captures'])}. "
              f"Estimativas emitidas para horas encerradas · {motion['available']}. Pares comuns com medição · {motion['common']}.", '',
              'Usamos apenas a primeira hora completa. Falta de dados ou movimento inconclusivo deixam a extrapolação sem valor. '
              'As taxas estimadas por satélite são diferentes das medições na superfície.', '']
    if motion['common']:
        lines += ['| Volume | Erro médio absoluto (mm) | Falsos ≥ 0,2 mm | Perdas ≥ 0,2 mm | Falsos ≥ 6 mm | Perdas ≥ 6 mm |',
                  '|---|---:|---:|---:|---:|---:|']
        for k,label in [('motion','Movimento'),('persistence','Taxa mantida'),('caminho','Mediana do Caminho'),('ponto','Volume do Ponto')]:
            v=motion['scores'][k]
            a,b=v['rain'],v['heavy']
            lines.append(f"| {label} | {num(v['mae'])} | {a['false_alarms']} | {a['misses']} | {b['false_alarms']} | {b['misses']} |")
    lines += ['', 'Amostra exploratória. As fontes de previsão e as regras dos aplicativos podem mudar. '
              'Veja os testes de [Google Weather e WeatherNext 3](external.md) nos respectivos horários. '
              '[Método](https://github.com/antrologos/tempo-no-caminho/blob/main/lab/PROXIMAS.md) · [Detalhes](near-term.json)', '']
    return '\n'.join(lines)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--data',required=True,type=Path)
    cli.add_argument('--output',required=True,type=Path)
    cli.add_argument('--freeze',action='store_true')
    cli.add_argument('--goes',action='store_true')
    args = cli.parse_args()
    folder = args.data.parent/'experiments'/NAME
    if args.freeze:
        from . import goes_rain
        now = s.now()
        if now<sh.LOCK and (args.data.parent/'trials'/sh.audit.PROTOCOL/'models'/(now.date().isoformat()+'.json.gz')).exists():
            print(issue(args.data,folder,now,s.now,goes_rain.frames if args.goes else None))
    result = report(args.data,folder,s.now())
    atomic(args.output/'near-term.json',encode(result))
    atomic(args.output/'near-term.md',markdown(result).encode())


if __name__=='__main__':
    main()
