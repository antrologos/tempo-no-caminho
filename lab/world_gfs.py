"""GFS determinístico 0,25° da NOAA. Quatro campos instantâneos por hora UTC."""
from __future__ import annotations

from datetime import timedelta
from email.utils import parsedate_to_datetime
import math
import re
from urllib.request import Request, urlopen

from . import sources as s

BASE = "https://noaa-gfs-bdp-pds.s3.amazonaws.com"
FIELDS = {
    ("TMP", "2 m above ground"): ("2t", "heightAboveGround", 2, "K"),
    ("UGRD", "10 m above ground"): ("10u", "heightAboveGround", 10, "m s**-1"),
    ("VGRD", "10 m above ground"): ("10v", "heightAboveGround", 10, "m s**-1"),
    ("VIS", "surface"): ("vis", "surface", 0, "m"),
}
GRID = dict(gridType="regular_ll", Ni=1440, Nj=721, scanningMode=0,
            latitudeOfFirstGridPointInDegrees=90, longitudeOfFirstGridPointInDegrees=0,
            latitudeOfLastGridPointInDegrees=-90, longitudeOfLastGridPointInDegrees=359.75,
            iDirectionIncrementInDegrees=.25, jDirectionIncrementInDegrees=.25,
            numberOfDataPoints=1440 * 721, numberOfValues=1440 * 721, numberOfMissing=0)


def _lead(cycle, valid):
    for dt in (cycle, valid):
        if dt.utcoffset() != timedelta(0) or dt.minute or dt.second or dt.microsecond:
            raise ValueError("GFS exige horas cheias em UTC")
    hours = (valid - cycle) // timedelta(hours=1)
    if cycle.hour % 6 or not 6 <= hours <= 24:
        raise ValueError("ciclo GFS inválido ou prazo fora de 6 a 24 horas")
    return hours


def _nearest(lat, lon):
    if not (-90 <= lat <= 90 and -180 <= lon <= 180):
        raise ValueError("coordenadas inválidas para GFS")
    i = math.floor(lon * 4 + .5) % 1440
    # Latitude de menor distância angular sobre o meridiano escolhido.
    phi = math.radians(lat)
    delta = math.radians(lon - i / 4)
    best = math.degrees(math.atan2(math.sin(phi), math.cos(phi) * math.cos(delta)))
    j = math.floor((90 - best) * 4 + .5)
    km = s.distance({"latitude": lat, "longitude": lon}, 90 - j / 4, i / 4)
    if not 0 <= j <= 720 or km > 19.7:  # meia diagonal no equador
        raise ValueError("estação fora da tolerância da grade GFS")
    return j * 1440 + i, km


def _ranges(index, cycle, hours):
    rows = [line.split(":") for line in index.decode("ascii").splitlines()]
    previous = -1
    result = {}
    for i, row in enumerate(rows):
        if len(row) < 6 or row[2] != f"d={cycle:%Y%m%d%H}" or int(row[1]) <= previous:
            raise ValueError("índice GFS inválido ou de outro ciclo")
        previous = int(row[1])
        field = tuple(row[3:5])
        if field not in FIELDS:
            continue
        if (field in result or row[5] != f"{hours} hour fcst"
                or i + 1 == len(rows) or len(rows[i + 1]) < 2):
            raise ValueError(f"campo GFS ambíguo, incompleto ou de outro prazo {field}")
        end = int(rows[i + 1][1]) - 1
        if not 20 <= end - previous + 1 <= 8_000_000:
            raise ValueError("tamanho inválido de mensagem GFS")
        result[field] = previous, end
    if result.keys() != FIELDS.keys():
        raise ValueError("índice GFS sem todos os campos requeridos")
    return result


def _fetch(url, start, end):
    req = Request(url, headers={"Range": f"bytes={start}-{end}"})
    with urlopen(req, timeout=40) as response:
        match = re.fullmatch(rf"bytes {start}-{end}/(\d+)", response.headers.get("Content-Range", ""))
        etag = response.headers.get("ETag")
        if response.status != 206 or not match or int(match[1]) <= end or not etag:
            raise OSError("NOAA não confirmou a faixa de bytes solicitada")
        data = response.read(end - start + 2)
        if len(data) != end - start + 1:
            raise OSError("mensagem GFS truncada ou longa demais")
        stamp = response.headers.get("Last-Modified")
        if not stamp:
            raise OSError("NOAA não informou a data de publicação do arquivo GFS")
        modified = parsedate_to_datetime(stamp)
        if modified.utcoffset() != timedelta(0):
            raise ValueError("data de publicação NOAA fora de UTC")
        return data, (etag, int(match[1]), modified)


def _decode(data, spec, cycle, valid, hours, indices):
    import eccodes as ec

    if (len(data) < 20 or data[:4] != b"GRIB" or data[7] != 2 or data[-4:] != b"7777"
            or int.from_bytes(data[8:16], "big") != len(data)):
        raise ValueError("mensagem GRIB2 inválida")
    short, kind, level, units = spec
    expected = dict(GRID, centre="kwbc", typeOfProcessedData="fc", productDefinitionTemplateNumber=0,
                    shortName=short, typeOfLevel=kind, level=level, units=units,
                    stepType="instant", stepUnits=1, startStep=hours, endStep=hours,
                    dataDate=int(cycle.strftime("%Y%m%d")), dataTime=cycle.hour * 100,
                    validityDate=int(valid.strftime("%Y%m%d")), validityTime=valid.hour * 100)
    msg = ec.codes_new_from_message(data)
    try:
        for key, value in expected.items():
            if ec.codes_get(msg, key) != value:
                raise ValueError(f"GFS {short} com {key} divergente")
        values = ec.codes_get_double_elements(msg, "values", indices)
        if len(values) != len(indices) or not all(map(math.isfinite, values)):
            raise ValueError(f"campo GFS inválido {short}")
        return values
    finally:
        ec.codes_release(msg)


def snapshot(cycle, valid, points):
    """Devolve por ICAO [°C a 2 m, km/h a 10 m, visibilidade em m, distância em km] e origem."""
    hours = _lead(cycle, valid)
    if not points:
        raise ValueError("painel GFS vazio")
    nearest = [_nearest(p[0], p[1]) for p in points.values()]
    indices = [i for i, _ in nearest]
    url = f"{BASE}/gfs.{cycle:%Y%m%d/%H}/atmos/gfs.t{cycle:%H}z.pgrb2.0p25.f{hours:03d}"
    index, sha, _ = s.download(url + ".idx")
    provenance = dict(url=url, index_url=url + ".idx", index_sha256=sha, fields={},
                      cycle=s.iso(cycle), valid_at=s.iso(valid), lead_hours=hours)
    fields, version = {}, None
    for field, (start, end) in _ranges(index, cycle, hours).items():
        data, current = _fetch(url, start, end)
        if version and version != current:
            raise OSError("arquivo GFS alterado durante a leitura")
        version = current
        name = field[0]
        fields[name] = _decode(data, FIELDS[field], cycle, valid, hours, indices)
        provenance["fields"][name] = dict(start=start, end=end, sha256=s.digest(data))
    provenance.update(etag=version[0], size_bytes=version[1], last_modified=s.iso(version[2]),
                      retrieved_at=s.iso(s.now()))
    result = {}
    for n, site in enumerate(points):
        temp = fields["TMP"][n] - 273.15
        wind = 3.6 * math.hypot(fields["UGRD"][n], fields["VGRD"][n])
        vis = fields["VIS"][n]
        if not (-110 <= temp <= 75 and wind <= 600 and 0 <= vis <= 1_000_000):
            raise ValueError(f"valor GFS implausível em {site}")
        result[site] = [round(temp, 3), round(wind, 3), round(vis, 1), nearest[n][1]]
    return result, provenance
