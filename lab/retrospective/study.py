"""Reconstituição da chuva horária. Lê apenas NPZ e CSV locais. Nenhum envio ao app."""
import argparse
import csv
import hashlib
import json
from pathlib import Path

import numpy as np

from ..collect import atomic, encode

REGIONS = ("N","NE","CO","SE","S")
FIT_END = np.datetime64("2026-01-01T00","h").astype(int)
LONG_START = np.datetime64("2024-01-01T00","h").astype(int)
SHORT_START = np.datetime64("2025-01-01T00","h").astype(int)
TEST_START = np.datetime64("2026-01-05T00","h").astype(int)
LEVELS = (.2, 6.)
ALARM = .30
EDGES = (.05, .2, .5, 1., 2., 4., 6., 10., 20.)


def reserved(lat, lon):
    """Reserve whole degree tiles derived from the GFS cell, independent of outcomes."""
    tile = (int(np.floor(lat)),int(np.floor(lon)))
    key = f'br-hour-01/{tile[0]}/{tile[1]}'.encode()
    return int.from_bytes(hashlib.sha256(key).digest()[:8],'big') % 5 == 0


def load_gauges(path):
    with (path/'stations.csv').open(encoding='utf8', newline='') as f:
        sites = list(csv.DictReader(f))
    ids = [s['station'] for s in sites]
    with np.load(path/'gauges.npz',allow_pickle=False) as z:
        time, mm = z['end'],z['mm']
        if (not ids or len(set(ids)) != len(ids) or ids != z['station'].tolist()
                or time.ndim != 1 or not len(time) or (time%3600 != 0).any()
                or not (np.diff(time)==3600).all() or mm.shape != (len(ids),len(time))
                or np.isinf(mm).any() or (mm < 0).any() or (mm > 300).any()):
            raise ValueError('Grade de observação inconsistente')
    return sites, int(time[0]//3600), mm


def forecast(path, sites, source):
    with np.load(path, allow_pickle=False) as z:
        f = {k:z[k] for k in z.files}
    ids = [s['station'] for s in sites]
    init, lead, mm = f['init_time'], f['lead_hour'], f['rain_mm']
    if (str(f['model']) != source or ids != f['station'].tolist()
            or init.ndim != 1 or init.dtype != np.dtype('datetime64[h]') or np.isnat(init).any()
            or len(init)==0 or (np.diff(init.astype(int))<168).any()
            or lead.ndim != 1 or not len(lead) or lead.dtype.kind not in 'iu'
            or (np.diff(lead.astype(int))<=0).any() or lead.min()<=0 or lead.max()>104
            or mm.shape != (len(init),len(ids),len(lead)) or np.isinf(mm).any()
            or (mm<0).any() or (mm>3000).any()):
        raise ValueError('Rodada, cadastro, unidade ou eixo inválido')
    for k in ('lat','lon'):
        coords = np.array([float(s[k]) for s in sites])
        if (f['grid_'+k].shape != coords.shape or not np.isfinite(f['grid_'+k]).all()
                or np.max(abs(f['grid_'+k]-coords)) > .126
                or (k in f and not np.allclose(f[k],coords,rtol=0,atol=1.e-6))):
            raise ValueError('Localização divergente')
    if source=='GFS' and (int(f['duration_h'])!=1 or not np.array_equal(lead,np.arange(1,105))):
        raise ValueError('GFS horário incompleto')
    if source=='GEFS' and (int(f['duration_h'])!=6 or (lead%6).any()):
        raise ValueError('Esperada média GEFS acumulada em seis horas')
    if source=='WeatherNext 3':
        q=f['p90_mm']
        if (q.shape!=mm.shape or (q<0).any() or (q>3000).any() or np.isinf(q).any()
                or not np.array_equal(lead,[24])):
            raise ValueError('WeatherNext 3 requer P90 e média a +24 h')
    return f


def match_observations(obs, origin, ends):
    """ends are UTC hours since epoch. No moving, rounding or filling missing hours."""
    rows = np.full((len(obs),len(ends)), np.nan, dtype=np.float32)
    use = (ends >= origin) & (ends < origin+obs.shape[1])
    rows[:,use] = obs[:,ends[use]-origin]
    return rows


def aligned(sites, origin, obs, gfs, gefs=None):
    # Retain exactly one forecast for each station-hour. The 104 h archive
    # is sampled weekly, with 7..96h used for evaluation and room for neighbours.
    reserved_site = np.array([reserved(a,b) for a,b in zip(gfs['grid_lat'],gfs['grid_lon'])])
    regions = np.array([REGIONS.index(s['region']) for s in sites],dtype=np.int8)
    lon = np.array([float(s['lon']) for s in sites])
    lead = np.arange(7,97)
    gefs_index = {} if gefs is None else {int(t):i for i,t in enumerate(gefs['init_time'].astype(int))}
    parts = []
    for i,t in enumerate(gfs['init_time'].astype(int)):
        ends = t+lead
        rain = gfs['rain_mm'][i]
        past = match_observations(obs,origin,ends)
        kept = np.isfinite(past) & np.isfinite(rain[:,lead-1])
        site,j = np.nonzero(kept)
        end = ends[j]
        values = rain[site,lead[j]-1]
        # All five hours were in the same forecast file. Never use neighbouring observations.
        near = np.max(np.stack([rain[site,lead[j]-1+k] for k in (-2,-1,0,1,2)]),axis=0)
        extra = np.full_like(values,np.nan)
        if t in gefs_index:
            # The six-hour sum is a separate predictor of the weather pattern.
            # It is never divided by six or treated as an hourly measurement.
            for k,h in enumerate(gefs['lead_hour']):
                select = (lead[j]>h-6)&(lead[j]<=h)
                extra[select] = gefs['rain_mm'][gefs_index[t],site[select],k]
        month = end.astype('datetime64[h]').astype('datetime64[M]').astype(int)
        hour = np.floor((end-.5+lon[site]/15)%24).astype('i1')
        parts.append(dict(y=past[site,j],rain=values,near=near,gefs=extra,site=site.astype('i2'),
                          lead=lead[j].astype('i2'),end=end.astype('i4'),run=np.full(len(j),t//168,'i2'),
                          month=month.astype('i2'),hour=hour,region=regions[site],held=reserved_site[site]))
    return {k:np.concatenate([part[k] for part in parts]) for k in parts[0]}


def masks(p):
    # Require both a completed training label and a distinct, later initialisation.
    train = (p['end']<FIT_END) & ~p['held']
    test = p['end']-p['lead'] >= TEST_START
    return train, test & ~p['held'], test & p['held']


def features(p, extra=False):
    """Nested partitions. A sparse subdivision inherits the probability of its parent."""
    bin_rain=np.searchsorted(EDGES,p['rain'],side='right').astype('i4')
    peak=np.searchsorted((.2,1.,6.),p['near'],side='right').astype('i4')
    peak[~np.isfinite(p['near'])]=4
    yield 'volume',bin_rain,10,30
    yield 'vizinhas',peak,5,50
    if extra=='wn3':
        yield 'media_wn3',np.searchsorted((.05,.2,1.),p['wn3'],side='right').astype('i4'),4,30
        yield 'p90_wn3',np.searchsorted((.2,1.,6.),p['q90'],side='right').astype('i4'),4,50
    elif extra:
        if not np.isfinite(p['gefs']).all():
            raise ValueError('Comparar modelos somente em pares completos')
        yield 'gefs',np.searchsorted((.2,1.,4.,12.),p['gefs'],side='right').astype('i4'),5,80
    yield 'regiao',p['region'],5,80
    yield 'prazo',(p['lead']-1)//24,4,100
    yield 'trimestre',((p['month']%12+1)%12)//3,4,120
    yield 'hora_solar',p['hour']//6,4,120


def fit(p,train,threshold,extra=False):
    """Empirical Bayes partial pooling on binary outcomes. Save sparse counts for audit."""
    n=int(train.sum())
    if n==0:
        raise ValueError('Treino indisponível')
    wet=(p['y'][train]>=threshold).astype(float)
    initial=(float(wet.sum())+1)/(n+2)
    model=dict(interest=threshold,p0=initial,n=n,events=int(wet.sum()),levels=[])
    ids=np.zeros(n,dtype='i4')
    for name,cat,base,strength in features(p,extra):
        ids=ids*base+cat[train]
        counts=np.bincount(ids)
        hits=np.bincount(ids,weights=wet)
        idx=np.flatnonzero(counts)
        model['levels'].append(dict(name=name,strength=strength,base=base,ids=idx.tolist(),
                                    counts=counts[idx].tolist(),hits=hits[idx].astype(int).tolist()))
    return model


def predict(p,model,extra=False,depth=None):
    levels=model['levels']
    out=np.full(len(p['rain']),model['p0'])
    ids=np.zeros(len(out),dtype='i4')
    size=1
    for i,(name,cat,base,s) in enumerate(features(p,extra)):
        if depth is not None and i>=depth:
            break
        level=levels[i]
        if (name,base,s)!=(level['name'],level['base'],level['strength']):
            raise ValueError('Modelo e preditores incompatíveis')
        size*=base
        ids=ids*base+cat
        counts=np.zeros(size)
        hits=np.zeros(size)
        counts[level['ids']]=level['counts']
        hits[level['ids']]=level['hits']
        out=(hits[ids]+s*out)/(counts[ids]+s)
    return out


def select(p,use):
    return {k:v[use] for k,v in p.items()}


def score(y,prob,cutoff=ALARM):
    if not len(y):
        return None
    if not np.isfinite(prob).all() or np.min(prob)<0 or np.max(prob)>1:
        raise ValueError('Probabilidade inválida')
    alert=prob>=cutoff
    return dict(n=int(len(y)), wet=int(y.sum()), hits=int((y&alert).sum()),
                false=int((~y&alert).sum()),misses=int((y&~alert).sum()),
                correct_dry=int((~y&~alert).sum()),brier=float(np.mean((prob-y)**2)))


def intervals(y,old,new,runs):
    """Paired bootstrap by four-week blocks, conditional on the fitted models."""
    blocks=(runs-runs.min())//4
    if len(np.unique(blocks))<4:
        return None
    raw=np.stack([np.ones(len(y)), (new-y)**2-(old-y)**2,
                  (~y)*((new>=ALARM).astype(int)-(old>=ALARM)),
                  y*((new<ALARM).astype(int)-(old<ALARM))])
    sums=np.array([np.bincount(blocks,weights=w) for w in raw]).T
    sums=sums[sums[:,0]>0]
    pick=np.random.default_rng(20261220).integers(0,len(sums),(2000,len(sums)))
    rep=sums[pick].sum(axis=1)
    intervals=np.quantile(rep[:,1:]/rep[:,:1],[.025,.975],axis=0)
    return dict(blocks=len(sums),delta_brier=intervals[:,0].tolist(),
                delta_false_per_1000=(intervals[:,1]*1000).tolist(),
                delta_misses_per_1000=(intervals[:,2]*1000).tolist())


def evaluate(p,extra=False):
    if extra:
        p=select(p,np.isfinite(p['gefs']))
    history,known,new_site=masks(p)
    train=history & (p["end"]>=LONG_START)
    if not (train.any() and known.any() and new_site.any()):
        return dict(status='insufficient',train=int(train.sum()),temporal=int(known.sum()),
                    spatial=int(new_site.sum())),{}
    keep_12=train & (p['end']>=SHORT_START)
    if not keep_12.any():
        return dict(status='no_recent_training'),{}
    # The temporal test also requires the location to have contributed to training.
    seen=np.unique(p['site'][keep_12])
    known &= np.isin(p['site'],seen)
    if not known.any():
        return dict(status='no_temporal_overlap'),{}
    test=select(p,known|new_site)
    models={}
    result=dict(status='ok',train=int(train.sum()),train12=int(keep_12.sum()),
                sites_train=int(len(np.unique(p['site'][train]))),sites_train12=len(seen),
                weeks_train=int(len(np.unique(p['run'][train]))),
                weeks_train12=int(len(np.unique(p['run'][keep_12]))),
                start_train=str(np.datetime64(int(p['end'][train].min()),'h')),
                end_train=str(np.datetime64(int(p['end'][train].max()),'h')),
                start_test=str(np.datetime64(int(test['end'].min()),'h')),
                end_test=str(np.datetime64(int(test['end'].max()),'h')),events={})
    for threshold in LEVELS:
        key=str(threshold)
        trained={'regional24':fit(p,train,threshold,extra),'regional12':fit(p,keep_12,threshold,extra)}
        if history.sum()>train.sum():
            # An older archive may be shorter than advertised or have gaps.
            result['historical_train']=int(history.sum())
            result['historical_start']=str(np.datetime64(int(p['end'][history].min()),'h'))
            trained['historical']=fit(p,history,threshold,extra)
        if extra:
            trained['without_gefs']=fit(p,train,threshold,False)
        models[key]=trained
        pr={k:predict(test,v,extra and k!='without_gefs') for k,v in trained.items()}
        pr['national24']=predict(test,trained['regional24'],extra,depth=1)
        # Same partition and strengths for both targets imply nested probabilities.
        if threshold==LEVELS[0]:
            common=pr
        elif any(np.any(q>common[k]+1e-12) for k,q in pr.items()):
            raise ValueError('Chance de chuva forte excedeu chance de chuva')
        y=test['y']>=threshold
        groups={}
        for subset,mask in [('temporal',~test['held']),('spatial',test['held'])]:
            def compare(m):
                return {k:score(y[m],v[m]) for k,v in pr.items()}
            ref='without_gefs' if extra else 'regional12'
            group=dict(summary=compare(mask),stations=int(len(np.unique(test['site'][mask]))),
                       weeks=int(len(np.unique(test['run'][mask]))),
                       uncertainty=intervals(y[mask],pr[ref][mask],pr['regional24'][mask],test['run'][mask]))
            # A fixed grid for inspecting costs, never for selecting a deployment threshold.
            cutoffs=(.1,.2,.3,.4,.5) if threshold==.2 else (.01,.02,.05,.1,.3)
            group['cutoffs']={str(c):{k:score(y[mask],v[mask],c) for k,v in pr.items()} for c in cutoffs}
            for label,variable in [('region',test['region']),('lead_day',(test['lead']-1)//24+1),
                                   ('quarter',((test['month']%12+1)%12)//3),('solar_bin',test['hour']//6),
                                   ('month',test['month'])]:
                group[label]={}
                for value in np.unique(variable[mask]):
                    sub=mask & (variable==value)
                    name=REGIONS[value] if label=='region' else (str(np.datetime64(int(value),'M'))
                             if label=='month' else str(int(value)))
                    group[label][name]=compare(sub)
            groups[subset]=group
        result['events'][key]=groups
    return result,models


def amount_scores(y, mm):
    """Direct checks of amounts. No conversion of means or quantiles to probability."""
    if not len(y):
        return None
    events={}
    for level in LEVELS:
        observed=y>=level
        wet=mm>=level
        events[str(level)]=dict(wet=int(observed.sum()),hits=int((wet&observed).sum()),
                                false=int((wet&~observed).sum()),misses=int((~wet&observed).sum()),
                                correct_dry=int((~wet&~observed).sum()))
    return dict(n=int(len(y)),mae=float(np.mean(abs(mm-y),dtype=float)),
                bias=float(np.mean(mm-y,dtype=float)),events=events)


def compare_wn3(origin, obs, wn3, gfs):
    """Keep only synchronous forecasts from the same cycle with a +24 h lead."""
    times=wn3['init_time'].astype(int)
    y=match_observations(obs,origin,times+24).T
    mean=wn3['rain_mm'][:,:,0]
    q90=wn3['p90_mm'][:,:,0]
    other=np.full_like(mean,np.nan)
    by_time={int(t):i for i,t in enumerate(gfs['init_time'].astype(int))}
    col=gfs['lead_hour'].tolist().index(24)
    for j,t in enumerate(times):
        if t in by_time:
            other[j]=gfs['rain_mm'][by_time[t],:,col]
    valid=np.isfinite(y)&np.isfinite(mean)
    both=valid&np.isfinite(other)
    quantile=np.isfinite(y)&np.isfinite(q90)
    return dict(lead=24,dates=wn3['init_time'].astype(str).tolist(),planned=int(y.size),
                available_mean=int(np.isfinite(mean).sum()),observed=int(np.isfinite(y).sum()),
                all_wn3=amount_scores(y[valid],mean[valid]),
                p90=dict(n=int(quantile.sum()),above=int((y[quantile]>q90[quantile]).sum())),
                paired=dict(n=int(both.sum()),stations=int(both.any(axis=0).sum()),
                            runs=int(both.any(axis=1).sum()),
                            wn3=amount_scores(y[both],mean[both]),gfs=amount_scores(y[both],other[both])))


def rolling_wn3(p, wn3):
    """Exploratory study on the intersection alone, holding out whole cycles and sites.

    Both variants are refitted on exactly the same past cases. The second adds
    WeatherNext mean and P90 before the geographic and temporal subdivisions.
    """
    day=select(p,p['lead']==24)
    times=wn3['init_time'].astype(int)
    joined=select(day,np.isin(day['end']-24,times))
    row=np.searchsorted(times,joined['end']-24)
    for field,label in [('rain_mm','wn3'),('p90_mm','q90')]:
        joined[label]=wn3[field][row,joined['site'],0]
    joined=select(joined,np.isfinite(joined['wn3'])&np.isfinite(joined['q90']))
    folds=[]
    for t in times:
        train=(joined['end']<t)&~joined['held']
        test=joined['end']==t+24
        if len(np.unique(joined['run'][train]))>=2 and test.any():
            folds.append((train,test))
    if not folds:
        return dict(status='insufficient')
    result=dict(status='exploratory',folds=len(folds),events={})
    for level in LEVELS:
        samples=[]
        for train,test in folds:
            current=select(joined,test)
            for key,mode in [('gfs',False),('gfs_wn3','wn3')]:
                current[key]=predict(current,fit(joined,train,level,mode),mode)
            current['seen']=np.isin(current['site'],joined['site'][train])
            samples.append(current)
        all_rows={k:np.concatenate([s[k] for s in samples]) for k in samples[0]}
        groups={}
        for group,subset in [('temporal',all_rows['seen']),('spatial',all_rows['held'])]:
            y=all_rows['y'][subset]>=level
            groups[group]={k:score(y,all_rows[k][subset]) for k in ['gfs','gfs_wn3']}
        result['events'][str(level)]=groups
    return result


def station_audit(sites, origin, obs, path):
    by_year=json.loads((path/'gauges.json').read_text(encoding='utf8'))
    years=(origin+np.arange(obs.shape[1])).astype('datetime64[h]').astype('datetime64[Y]').astype(str)
    annual={}
    for year in np.unique(years):
        info=by_year[str(year)]
        data=obs[:,years==year]
        n=int(np.isfinite(data).sum())
        if n!=info['totals']['valid'] or data.shape[1]!=info['hours']:
            raise ValueError('Cadastro anual de estações inconsistente')
        valid=np.isfinite(data).any(axis=1)
        annual[str(year)]=dict(hours=n,stations=int(valid.sum()),counts=info['totals'],
                               ufs=sorted({s['uf'] for i,s in enumerate(sites) if valid[i]}),
                               archive=info['url'],sha256=info['sha256'])
    return dict(years=annual,sites=len(sites),valid_sites=int(np.isfinite(obs).any(axis=1).sum()),
                hours=int(np.isfinite(obs).sum()),wet=int((obs>=.2).sum()),heavy=int((obs>=6).sum()))


def describe(f):
    return dict(dates=f['init_time'].astype(str).tolist(),runs=len(f['init_time']),
                values=int(np.isfinite(f['rain_mm']).sum()),version=str(f['version']),
                credit=str(f['attribution']),snapshot=str(f['snapshot_id']))


def main():
    from .sensitivity import exclude_suspect
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--data',required=True,type=Path,help='Pasta das estações e previsões')
    cli.add_argument('--gefs',type=Path,help='Ativar ensaio extra com GEFS')
    cli.add_argument('--gfs',type=Path,help='Alternativa a gfs.npz')
    args=cli.parse_args()
    d=args.data
    sites,origin,obs=load_gauges(d)
    gfs=forecast(args.gfs or d/'gfs.npz',sites,'GFS')
    result=dict(version=1,alarm=ALARM,levels=list(LEVELS),gfs=describe(gfs),
                inmet=station_audit(sites,origin,obs,d),deployment=False)
    gefs=forecast(args.gefs,sites,'GEFS') if args.gefs else None
    p=aligned(sites,origin,obs,gfs,gefs)
    # GFS alignment is unchanged if the supplemental archive is incomplete.
    result['coverage']={key:int(len(np.unique(p[key]))) for key in ('month','site','run')}
    print('Pares GFS',len(p['y']),flush=True)
    result['pairs']=len(p['y'])
    result['study'],models=evaluate(p)
    if not models:
        raise ValueError('Pares insuficientes para comparar os treinos')
    if gefs is not None:
        result['gefs'],joint=evaluate(p,extra=True)
        result['gefs']['fields']=int(np.isfinite(gefs['rain_mm']).any(axis=1).sum())
        if joint:
            atomic(d/'model-gefs.json',encode(joint))
    if (d/'wn3.npz').exists():
        wn3=forecast(d/'wn3.npz',sites,'WeatherNext 3')
        result['wn3']=describe(wn3)
        result['wn3']['amounts']=compare_wn3(origin,obs,wn3,gfs)
        result['wn3']['rolling']=rolling_wn3(p,wn3)
    del p
    filtered,audit=exclude_suspect(origin,obs)
    check,_=evaluate(aligned(sites,origin,filtered,gfs))
    result['sensitivity']=dict(exclusions=audit,study=check)
    atomic(d/'model-gfs.json',encode(models))
    atomic(d/'resultado.json',encode(result))
    print('Relatório',d/'resultado.json')


if __name__=='__main__':
    main()
