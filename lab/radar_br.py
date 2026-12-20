"""Triagem de radar brasileiro e leitura opcional de taxa nativa. Sem inferir taxa de imagens."""
import argparse
from datetime import datetime, timedelta, timezone
from hashlib import sha256
from http.client import HTTPException
import io
import json
import os
from pathlib import Path
import re
from urllib.request import urlopen

UTC = timezone.utc
CPTEC = "https://ftp.cptec.inpe.br/nowcasting/DADOS/radar_volumetrico/"
PPI = "https://dataserver.cptec.inpe.br/dataserver_dissm/radar/decea/cangucu/ppi/ppicz/"
MAX_FILE = 32 * 1024**2
MAX_AGE = timedelta(minutes=20)


def _utc(value):
    t = datetime.fromisoformat(value.replace('Z', '+00:00')) if isinstance(value, str) else value
    if t.utcoffset() is None:
        raise ValueError("Horário de radar sem fuso")
    return t.astimezone(UTC)


def _text(a):
    return a.decode() if isinstance(a, bytes) else str(a)


def _download(url, limit):
    with urlopen(url, timeout=12) as response:
        if response.geturl() != url:
            raise ValueError("Origem diferente do catálogo")
        raw = response.read(limit+1)
    if len(raw) > limit:
        raise ValueError("Arquivo excede o limite de leitura")
    return raw


def _volume(raw):
    """Diagnóstico de CAPPI do CPTEC em dBZ. Hora nominal, sem data de fim comprovada."""
    import h5py
    import numpy as np
    with h5py.File(io.BytesIO(raw), "r") as f:
        dbz = f['dbz']
        if (_text(dbz.attrs['units']).lower() != 'dbz' or
                _text(f['sfc'].attrs['units']) != 'm' or dbz.ndim != 4 or
                dbz.shape != (1, len(f['sfc']), len(f['lat']), len(f['lon'])) or
                max(dbz.shape) > 4096 or float(f['time'][0]) != 0):
            raise ValueError("Volume incompatível")
        stamp = _text(f['time'].attrs['units'])
        if not stamp.startswith('days since '):
            raise ValueError("Tempo desconhecido no volume")
        level = int(np.argmin(f['sfc'][:]))
        a = dbz[0,level,:,:]
        valid = np.isfinite(a) & (a != dbz.attrs['_FillValue'])
        a = np.where(valid, a, np.nan)
        return dict(nominal=datetime.fromisoformat(stamp[11:]).isoformat(),
                    height_m=float(f['sfc'][level]), units='dBZ', shape=list(a.shape),
                    valid=int(valid.sum()), maximum=float(a[valid].max()) if valid.any() else None,
                    usable_rate=False, sha256=sha256(raw).hexdigest()), f['lat'][:], f['lon'][:], a


def inspect_volume(raw):
    return _volume(raw)[0]


def _displacement(a, b, radius=16):
    """Sobreposição de ecos fortes apenas em pixels medidos em ambos os instantes."""
    import numpy as np
    margin = (slice(radius,-radius),)*2
    center = a[margin]
    valid = np.isfinite(center)
    strong = center >= 35
    best = None
    unshifted = None
    for dy in range(-radius, radius+1):
        for dx in range(-radius, radius+1):
            patch = b[radius+dy:b.shape[0]-radius+dy, radius+dx:b.shape[1]-radius+dx]
            common = valid & np.isfinite(patch)
            if common.sum() < .6*valid.sum():
                continue
            echo = patch >= 35
            union = int(np.count_nonzero(common & (strong | echo)))
            if union < 100:
                continue
            score = int(np.count_nonzero(common & strong & echo))/union
            if dx == dy == 0:
                unshifted = score
            value = score, -(dy*dy+dx*dx), dx, dy
            if best is None or value > best:
                best = value
    if not best or unshifted is None:
        return None
    score, _, dx, dy = best
    return dict(dx_columns=dx, dy_rows=dy, iou=score, unshifted_iou=unshifted,
                at_boundary=max(abs(dx), abs(dy))==radius)


def replay(paths):
    """Somente diagnóstico de eco de CAPPI em dBZ, separado da API de taxas."""
    import numpy as np
    if len(paths) != 3:
        raise ValueError("Esperados três volumes")
    fields = [_volume(Path(p).read_bytes()) for p in paths]
    meta, ys, xs, data = zip(*fields)
    a,b,c = (datetime.fromisoformat(m['nominal']) for m in meta)
    if (b-a != timedelta(minutes=10) or c-b != b-a or
            not all(m['height_m'] == 2000 for m in meta) or
            not all(np.array_equal(axis[0],x) for axis in (ys,xs) for x in axis[1:])):
        raise ValueError("CAPPI sem alinhamento temporal ou espacial")
    return dict(volumes=meta, lat=[float(ys[0][i]) for i in (0,-1)],
                lon=[float(xs[0][i]) for i in (0,-1)],
                displacement=[_displacement(t,u) for t,u in zip(data,data[1:])])


def probe(now, *, sample=True):
    """Lê dois índices públicos e, opcionalmente, uma amostra do acervo CAPPI."""
    now = _utc(now)
    out = {}
    for source, url, ext in [('cptec', CPTEC, 'nc'), ('cangucu', PPI+now.strftime('%Y/%m/'), 'png')]:
        try:
            page = _download(url, 8*1024**2).decode('ascii', 'ignore')
            names = set(re.findall(r'href="(R[0-9]{8}_[0-9]{12}\.'+ext+r')"', page))
            name = max(names, key=lambda s: s[10:22], default=None)
            candidates = set(re.findall(
                r'href="([a-zA-Z0-9_.-]+\.(?:nc|h5|hdf5|tiff?|grib2?|grb2?))"', page, re.I))
            out[source] = dict(index=url, latest=name, count=len(names), usable_rate=False,
                               numeric_candidates=len(candidates),
                               catalog_sha256=sha256(json.dumps(sorted(candidates)).encode()).hexdigest())
            if sample and ext == 'nc' and name:
                out[source]['volume'] = inspect_volume(_download(url+name, MAX_FILE))
        except (OSError, HTTPException, ValueError, KeyError, ImportError) as exc:
            out.setdefault(source, dict(index=url, usable_rate=False))['error'] = type(exc).__name__
    return out


def configured():
    return bool(os.environ.get('RADAR_BR_DIR'))


def watch(path, now):
    """Uma triagem diária dos índices. A descoberta de arquivo nunca habilita uma taxa."""
    from .collect import atomic, encode

    now = _utc(now)
    previous = {}
    if path.exists():
        previous = json.loads(path.read_bytes())
        if _utc(previous['checked_at']).date() >= now.date():
            return previous
    indices = probe(now, sample=False)
    changes = []
    last_known = dict(previous.get('last_known', {}))
    for key, status in indices.items():
        if 'error' in status:
            continue
        signature = status['catalog_sha256']
        if key in last_known and signature != last_known[key]:
            changes.append(key)
        last_known[key] = signature
    result = dict(checked_at=now.isoformat(), indices=indices, last_known=last_known,
                  changed=changes, usable_rate=False)
    atomic(path, encode(result))
    return result


def _axis(ds, units):
    import numpy as np
    if ds.ndim != 1 or not 2 <= len(ds) <= 4096 or _text(ds.attrs['units']) != units:
        raise ValueError("Eixo geográfico incompatível")
    a = np.asarray(ds[:], dtype=float)
    limit = 90 if units == 'degrees_north' else 180
    if (not np.all(np.isfinite(a) & (abs(a) <= limit)) or a[0] == a[1]
            or not np.allclose(np.diff(a), a[1]-a[0], rtol=.002, atol=1e-6)
            or any(k in ds.attrs for k in ('scale_factor','add_offset'))):
        raise ValueError("Coordenadas precisam formar uma grade regular")
    return a


def _rate(raw, known, source):
    """Subconjunto explícito NetCDF4/HDF5, uma taxa por pixel e uma captura por arquivo."""
    import h5py
    import numpy as np
    with h5py.File(io.BytesIO(raw), 'r') as f:
        start, end = (_utc(_text(f.attrs['time_coverage_'+key])) for key in ('start','end'))
        if not start <= end <= known or end-start > timedelta(minutes=15):
            raise ValueError("Janela de captura inválida")
        if _text(f.attrs['source']) != source:
            raise ValueError("A origem dos três campos precisa coincidir")
        y = _axis(f['lat'], 'degrees_north')
        x = _axis(f['lon'], 'degrees_east')
        data = f['rainfall_rate']
        if (_text(data.attrs['units']) not in ('mm/h','mm h-1','mm hr-1') or
                _text(data.attrs['standard_name']) != 'rainfall_rate' or
                _text(data.attrs.get('cell_methods','')) not in ('', 'time: point') or
                _text(data.attrs.get('coordinates','')) != 'lat lon' or
                data.shape != (len(y),len(x)) or data.dtype.kind not in 'fiu' or
                any(k in data.attrs for k in ('_Unsigned','valid_range','valid_min','valid_max'))):
            raise ValueError("Esperada taxa instantânea nativa de radar em mm/h, eixos lat lon")
        v = data[:].astype(float)
        absent = ~np.isfinite(v)
        for field in ('_FillValue','missing_value'):
            if field in data.attrs:
                absent |= np.isin(v, data.attrs[field])
        scale = float(data.attrs.get('scale_factor', 1))
        offset = float(data.attrs.get('add_offset', 0))
        if not np.isfinite(scale) or not np.isfinite(offset) or scale <= 0:
            raise ValueError("Escala de taxa inválida")
        v = v*scale + offset
        v[absent | (v < 0) | ~np.isfinite(v)] = np.nan
    return end, y, x, v


def _tile(y, x, v, site):
    """Vizinhança mais próxima em grade local de 2 km, norte no topo e leste à direita."""
    import numpy as np
    lat, lon = float(site['latitude']), float(site['longitude'])
    if not (-90 < lat < 90 and -180 <= lon <= 180):
        raise ValueError("Posição inválida")
    if not min(y) <= lat <= max(y) or not min(x) <= lon <= max(x):
        return None
    from .advection import C, KM
    d = KM*np.arange(-C,C+1)
    def axis(a, q):
        return np.rint((q-a[0])/(a[1]-a[0])).astype(int), (q < min(a)) | (q > max(a))
    i, offy = axis(y, lat-d/111.195)
    j, offx = axis(x, lon+d/(111.195*np.cos(np.radians(lat))))
    out = v[np.ix_(np.clip(i,0,len(y)-1), np.clip(j,0,len(x)-1))]
    out[offy,:] = out[:,offx] = np.nan
    return out if np.isfinite(out).any() else None


def frames(now, sites):
    """Três capturas autorizadas ou nenhuma. Dados locais confiáveis, sem rede implícita."""
    now = _utc(now)
    path = os.environ.get('RADAR_BR_DIR')
    if not path or not sites:
        return []
    root = Path(path)
    index = json.loads((root/'frames.json').read_bytes())
    if not index['source'] or len(index['files']) != 3:
        raise ValueError("Esperadas três capturas da mesma origem")
    result = []
    previous = None
    for row in index['files']:
        known = _utc(row['received_at'])
        if known > now:
            return []
        name = row['file']
        if not re.fullmatch(r'[a-zA-Z0-9_-]+\.nc',name):
            raise ValueError("Nome de captura inválido")
        with (root/name).open('rb') as stream:
            raw = stream.read(MAX_FILE+1)
        if len(raw) > MAX_FILE or sha256(raw).hexdigest() != row['sha256']:
            raise ValueError("Arquivo de radar incompatível com o manifesto")
        end, y, x, v = _rate(raw, known, index['source'])
        if previous is not None:
            import numpy as np
            if not all(np.array_equal(a,b) for a,b in zip(previous,(y,x))):
                raise ValueError("Grade alterada entre capturas")
        previous = y,x
        result.append((end,{k:t for k,site in sites.items() if (t:=_tile(y,x,v,site)) is not None}))
    a,b,c = (t for t,_ in result)
    if now-c > MAX_AGE or not timedelta(minutes=1) <= b-a <= timedelta(minutes=15) or c-b != b-a:
        return []
    common = set.intersection(*(set(m) for _,m in result))
    return [(t,{k:m[k] for k in common}) for t,m in result] if common else []


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--probe', action='store_true')
    mode.add_argument('--watch', type=Path, help='Conferir apenas índices, uma vez por dia UTC')
    mode.add_argument('--replay', nargs=3, type=Path)
    args = parser.parse_args()
    if args.watch:
        now = datetime.now(UTC)
        result = watch(args.watch, now)
        if result['changed'] and result['checked_at'] == now.isoformat():
            print('::warning::A lista de arquivos de radar mudou. Conferir unidade, horário e autorização.')
    else:
        result = replay(args.replay) if args.replay else probe(datetime.now(UTC))
    print(json.dumps(result, indent=2))
