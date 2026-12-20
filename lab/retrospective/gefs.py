"""Daily-cycle GEFS ensemble-mean 6h accumulations. No forecast API or credentials."""
from concurrent.futures import ThreadPoolExecutor
import argparse
import csv
from datetime import date, timedelta
import hashlib
from http.client import HTTPException
from pathlib import Path
from threading import Event
import time
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from ..collect import atomic

BASE = "https://noaa-gefs-pds.s3.amazonaws.com/"
MAX_BYTES = 2_000_000


def periods(start, end):
    """Rotate the UTC period within three one-day lead ranges. Always include +24."""
    if end < start or (end-start).days > 366*5:
        raise ValueError("Período fora do limite de cinco anos por lote")
    for i in range((end-start).days//7+1):
        d = start + timedelta(days=7*i)
        for h in sorted({24, *(12+6*(i%4)+24*j for j in range(3))}):
            yield d, h


def bounds(idx, d, h):
    rows = idx.decode('ascii').splitlines()
    target = f"d={d:%Y%m%d}00:APCP:surface:{h-6}-{h} hour acc fcst:ens mean"
    found = [i for i, row in enumerate(rows) if row.split(':', 2)[-1] == target]
    if len(found) != 1 or found[0]+1 >= len(rows):
        raise ValueError("Acumulado GEFS ausente ou ambíguo")
    i = found[0]
    low, stop = [int(row.split(':')[1]) for row in rows[i:i+2]]
    if not 0 <= low < stop <= low+MAX_BYTES:
        raise ValueError("Índice GEFS inconsistente")
    return low, stop


def read(url, byte_range=None):
    headers = {"User-Agent":"TempoNoCaminho/1.0 (https://github.com/antrologos/tempo-no-caminho)"}
    size = 100_000
    if byte_range:
        low, stop = byte_range
        size = stop-low
        headers['Range'] = f'bytes={low}-{stop-1}'
    with urlopen(Request(url, headers=headers), timeout=20) as r:
        if byte_range:
            if r.status != 206 or not r.headers.get('Content-Range','').startswith(f'bytes {low}-{stop-1}/'):
                raise ValueError('O servidor não retornou o intervalo solicitado')
        elif r.status != 200:
            raise ValueError('Falha ao obter o índice')
        data = r.read(size+1)
        if len(data) > size or (byte_range and len(data) != size):
            raise ValueError('Tamanho do conteúdo inesperado')
        return data


def fetch(d, h, cache):
    path = cache / f'{d:%Y%m%d}_{h}.grib'
    if path.exists():
        if not 0 < path.stat().st_size <= MAX_BYTES:
            raise ValueError('Arquivo local inválido')
        return path
    url = BASE + f'gefs.{d:%Y%m%d}/00/atmos/pgrb2sp25/geavg.t00z.pgrb2s.0p25.f{h:03d}'
    index = path.with_suffix('.idx')
    for attempt in range(2):
        try:
            if not index.is_file():
                atomic(index, read(url+'.idx'))
            message = read(url, bounds(index.read_bytes(),d,h))
            if message[:4] != b'GRIB' or message[-4:] != b'7777':
                raise ValueError('Resposta não contém GRIB')
            atomic(path, message)
            return path
        except (OSError, HTTPException) as exc:
            # A network proxy can lose the connection before reaching S3.
            # Respect actual throttling and Retry-After; only retry transport resets.
            if attempt:
                raise
            if isinstance(exc, HTTPError):
                reset = (exc.code == 503 and not exc.headers.get('Retry-After')
                         and exc.read(120).startswith(b'upstream connect error'))
                if not reset and exc.code != 504:
                    raise
            time.sleep(5)
    raise RuntimeError('Falha na coleta')


def decode(payload, d, h, ix, iy):
    import eccodes as ec
    import numpy as np
    g = ec.codes_new_from_message(payload)
    try:
        expected = dict(centre='kwbc', derivedForecast=0, shortName='tp', units='kg m**-2',
                        stepType='accum', typeOfLevel='surface', stepUnits=1,
                        dataDate=int(d.strftime('%Y%m%d')), dataTime=0, startStep=h-6, endStep=h,
                        Ni=1440, Nj=721, gridType='regular_ll', scanningMode=0,
                        iDirectionIncrementInDegrees=.25, jDirectionIncrementInDegrees=.25,
                        latitudeOfFirstGridPointInDegrees=90., longitudeOfFirstGridPointInDegrees=0.)
        if ec.codes_get_message_size(g) != len(payload) or any(
                ec.codes_get(g,k)!=v for k,v in expected.items()):
            raise ValueError('Tempo, unidade, grade ou produto GEFS divergente')
        v = ec.codes_get_values(g).reshape(721,1440)[iy,ix]
        return np.where(np.isfinite(v) & (v >= 0) & (v <= 3000), v, np.nan)
    finally:
        ec.codes_release(g)


def collect(stations, cache, output, start, end, offline=False):
    import numpy as np
    with stations.open(encoding='utf8',newline='') as handle:
        rows = list(csv.DictReader(handle))
    station = [r['station'] for r in rows]
    lat, lon = (np.array([float(r[k]) for r in rows]) for k in ('lat','lon'))
    if len(set(station)) != len(rows) or not rows or not (
            ((lat >= -35) & (lat <= 6) & (lon >= -75) & (lon <= -30)).all()):
        raise ValueError('Painel de estações inválido')
    ix, iy = np.rint((lon+360)*4).astype(int), np.rint((90-lat)*4).astype(int)
    runs = list(periods(start,end))
    dates = sorted({d for d,_ in runs})
    leads = sorted({h for _,h in runs})
    values = np.full((len(dates),len(rows),len(leads)),np.nan,dtype='f4')
    sha = np.full((len(dates),len(leads)),'',dtype='U64')
    # Preserve temporal spread even if there is an outage partway through.
    runs.sort(key=lambda r: ((r[0]-start).days//7%5, r[1]!=24, (r[0]-start).days//35%10, r[0], r[1]))
    pause=Event()
    def load(args):
        d,h = args
        try:
            if (offline or pause.is_set()) and not (cache / f'{d:%Y%m%d}_{h}.grib').is_file():
                return None
            return fetch(d,h,cache)
        except (OSError, HTTPException, ValueError) as exc:
            if isinstance(exc,HTTPError) and exc.code in (429,503):
                pause.set()
            print('Lacuna',d,h,type(exc).__name__,str(exc)[:95],flush=True)
            return None
    with ThreadPoolExecutor(max_workers=2) as pool:
        for n,((d,h),path) in enumerate(zip(runs,pool.map(load,runs),strict=True),1):
            if path:
                i,j=dates.index(d),leads.index(h)
                payload=path.read_bytes()
                values[i,:,j]=decode(payload,d,h,ix,iy)
                sha[i,j]=hashlib.sha256(payload).hexdigest()
            if n%50==0:
                print(n,len(runs),flush=True)
    output.parent.mkdir(parents=True,exist_ok=True)
    print('Rodadas e prazos válidos',np.count_nonzero(sha),'de',len(runs))
    if not np.count_nonzero(sha):
        raise ValueError('Sem previsões GEFS')
    np.savez_compressed(output, station=station, lat=lat,lon=lon, grid_lat=90-iy/4, grid_lon=ix/4-360,
                        init_time=np.array(dates,dtype='datetime64[h]'),lead_hour=leads,
                        model='GEFS',duration_h=6, rain_mm=values,sha256=sha)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--stations',type=Path,required=True)
    cli.add_argument('--cache',type=Path,required=True)
    cli.add_argument('--output',type=Path,required=True)
    cli.add_argument('--start',type=date.fromisoformat,default=date(2024,1,1))
    cli.add_argument('--end',type=date.fromisoformat,default=date(2026,11,30))
    cli.add_argument('--offline',action='store_true')
    collect(**vars(cli.parse_args()))
