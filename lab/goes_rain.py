"""GOES-19 ABI RRQPEF, taxa instantânea estimada em mm/h. Só para o laboratório."""
from __future__ import annotations

import argparse
from datetime import datetime, timedelta
from http.client import HTTPException
from io import BytesIO
from pathlib import Path
import re
from urllib.request import urlopen
from xml.etree import ElementTree as ET

from . import sources as s
from .lightning import BASE, _text, _timestamp, _utc

PRODUCT = "NOAA/NESDIS Enterprise RRQPEF AWIPS G19 v1r1"
BUCKET = "noaa-enterprise-rainrate-pds"
ENTERPRISE_BASE = f"https://{BUCKET}.s3.amazonaws.com/"
DIRECTORY = "G19/ABI-L2-FLDK-RRQPE-AWIPS/"
ENTERPRISE_KEY = re.compile(r"RRQPEF_v1r1_g19_s([0-9]{15})_e([0-9]{15})_c([0-9]{15})\.nc")
SIZE, KM = 101, 2.0
SIDE = 5424
MAX_AGE = timedelta(minutes=20)
MAX_FILE, MAX_CATALOG = 5 * 1024**2, 64 * 1024
KEY = re.compile(r"OR_ABI-L2-RRQPEF-M6_G19_s([0-9]{14})_e([0-9]{14})_c([0-9]{14})\.nc")


class Unavailable(RuntimeError):
    """Sequência indisponível. Um pixel local inválido, em contraste, é NaN."""


def _fetch(url, limit):
    with urlopen(url, timeout=15) as response:
        return response.read(limit + 1)


def _prefix(dt):
    return dt.strftime("ABI-L2-RRQPEF/%Y/%j/%H/")


def _enterprise_prefix(dt):
    return DIRECTORY + dt.strftime("%Y/%m/%d/%H/")


def _enterprise_time(stamp):
    value = datetime.strptime(stamp[:-1], "%Y%m%d%H%M%S").replace(
        microsecond=int(stamp[-1])*100_000, tzinfo=s.UTC)
    if value.strftime("%Y%m%d%H%M%S") != stamp[:-1]:
        raise ValueError("hora Enterprise inválida")
    return value


def _catalog(payload, prefix, now):
    if len(payload) > MAX_CATALOG or b"<!DOCTYPE" in payload.upper():
        raise ValueError("catálogo inválido")
    root = ET.fromstring(payload)
    bucket, pattern = ((BUCKET, ENTERPRISE_KEY) if prefix.startswith(DIRECTORY)
                       else ("noaa-goes19", KEY))
    if (root.findtext("{*}Name") != bucket or root.findtext("{*}Prefix") != prefix
            or root.findtext("{*}IsTruncated") != "false"):
        raise ValueError("origem ou paginação do catálogo")
    for entry in root.findall("{*}Contents"):
        key = entry.findtext("{*}Key", "")
        if key.startswith(prefix) and pattern.fullmatch(key[len(prefix):]):
            if _utc(datetime.fromisoformat(entry.findtext("{*}LastModified").replace("Z", "+00:00"))) <= now:
                yield key, int(entry.findtext("{*}Size"))


def _select(entries, now):
    selected = {}
    for key, size in entries:
        pattern, stamp, prefix = ((ENTERPRISE_KEY, _enterprise_time, _enterprise_prefix)
                                  if key.startswith(DIRECTORY) else (KEY, _timestamp, _prefix))
        match = pattern.fullmatch(key.split("/")[-1])
        if not match:
            continue
        start, end, created = map(stamp, match.groups())
        if (key != prefix(start) + match.group() or not end <= created <= now
                or not 480 <= (end-start).total_seconds() <= 660):
            continue
        if start not in selected or created > selected[start][0]:
            selected[start] = created, end, key, size
    scans = [(start, *selected[start][1:]) for start in sorted(selected)[-3:]]
    if len({scan[2].startswith(DIRECTORY) for scan in scans}) > 1:
        raise Unavailable("produtos GOES incompatíveis")
    if not scans:
        raise Unavailable("nenhum quadro GOES-19 disponível no corte")
    if now - scans[-1][1] > MAX_AGE:
        raise Unavailable("último quadro GOES-19 tem mais de 20 minutos")
    if len(scans) != 3 or any(not 540 <= (b[1]-a[1]).total_seconds() <= 660
                              for a, b in zip(scans, scans[1:])):
        raise Unavailable("faltam três quadros GOES-19 consecutivos")
    if any(not 0 < size <= MAX_FILE for _, _, _, size in scans):
        raise Unavailable("quadro GOES-19 fora do orçamento")
    return scans


def _scalar(attrs, field):
    import numpy as np

    result = float(np.asarray(attrs[field]).item())
    if not np.isfinite(result):
        raise ValueError("atributo não finito")
    return result


def _grid(data):
    import numpy as np

    p = data["goes_imager_projection"].attrs
    if (_text(p["sweep_angle_axis"]) != "x" or _text(p["grid_mapping_name"]) != "geostationary"
            or _scalar(p, "latitude_of_projection_origin") != 0):
        raise ValueError("projeção desconhecida")
    a, b, height, origin = (_scalar(p, name) for name in (
        "semi_major_axis", "semi_minor_axis", "perspective_point_height", "longitude_of_projection_origin"))
    if not (6.37e6 < a < 6.38e6 and 6.35e6 < b < 6.36e6 and 35e6 < height < 36e6 and -76 < origin < -74):
        raise ValueError("geometria GOES incompatível")
    axes = []
    for name, sign in (("x", 1), ("y", -1)):
        axis = data[name]
        step = _scalar(axis.attrs, "scale_factor")
        offset = _scalar(axis.attrs, "add_offset")
        if (axis.shape != (SIDE,) or _text(axis.attrs["units"]) != "rad"
                or not np.array_equal(axis[:], np.arange(SIDE))
                or abs(step * sign - 56e-6) > 1e-9 or abs(offset * sign + .151844) > 1e-6):
            raise ValueError("eixo ABI inválido")
        axes.extend((offset, step))
    return a, b, height, origin, *axes


def _indices(site, grid):
    """Grade tangente local em metros para ângulos de varredura ABI, sweep x."""
    import numpy as np

    a, b, height, origin, x0, sx, y0, sy = grid
    latitude, longitude = site["latitude"], site["longitude"]
    if not (-90 <= latitude <= 90 and -180 <= longitude <= 180):
        raise ValueError("local inválido")
    angle = np.deg2rad(latitude)
    e2 = 1 - (b / a)**2
    w = np.sqrt(1 - e2 * np.sin(angle)**2)
    delta = (np.arange(SIZE) - SIZE // 2) * KM * 1000
    lat = angle - delta[:, None] / (a * (1-e2) / w**3)
    lon = np.deg2rad(longitude-origin) + delta[None, :] / (a * np.cos(angle) / w)
    n = a / np.sqrt(1 - e2 * np.sin(lat)**2)
    x = n * np.cos(lat) * np.cos(lon)
    y = n * np.cos(lat) * np.sin(lon)
    z = n * (1-e2) * np.sin(lat)
    dx = a + height - x
    visible = x * dx >= y*y + (a/b)**2 * z*z
    col = np.rint((np.arctan2(y, np.hypot(dx, z)) - x0) / sx).astype(int)
    row = np.rint((np.arctan2(z, dx) - y0) / sy).astype(int)
    inside = visible & (row >= 0) & (col >= 0) & (row < SIDE) & (col < SIDE)
    return row.clip(0, SIDE-1), col.clip(0, SIDE-1), inside


def _rates(raw, flags, attrs, inside):
    import numpy as np

    good = inside & (flags == 0) & (raw != _scalar(attrs, "_FillValue"))
    low, high = attrs["valid_range"]
    scale, offset = _scalar(attrs, "scale_factor"), _scalar(attrs, "add_offset")
    if scale <= 0 or not 0 <= low < high <= 65535:
        raise ValueError("escala RRQPE inválida")
    values = raw.astype(np.float32) * scale + offset
    good &= (raw >= low) & (raw <= high) & np.isfinite(values) & (values >= 0)
    values[~good] = np.nan
    return values


def _enterprise_quality(rate, flags):
    import numpy as np

    # Cada bit não nulo indica um problema, inclusive dados de entrada ausentes.
    # Alguns arquivos têm também -9990, excluído pelo intervalo válido.
    return (rate.dtype.kind == "i" and rate.dtype.itemsize == 2 and flags.dtype == np.dtype("i1")
            and _text(rate.attrs["ancillary_variables"]) == "DQF"
            and _text(flags.attrs["standard_name"]) == "status_flag"
            and _text(flags.attrs["long_name"]).startswith("Rainfall Rate - QPE output quality flags (0-No/1-Yes)")
            and _scalar(flags.attrs, "_FillValue") == -1
            and _scalar(rate.attrs, "_FillValue") == -999
            and np.array_equal(rate.attrs["valid_range"], [0, 1000])
            and abs(_scalar(rate.attrs, "scale_factor") - .1) < 1e-7
            and _scalar(rate.attrs, "add_offset") == 0)


def _decode(payload, scan, sites):
    import h5py
    import numpy as np

    start, end, key, size = scan
    if len(payload) != size:
        raise ValueError("tamanho do quadro divergente")
    with h5py.File(BytesIO(payload), "r") as data:
        enterprise = key.startswith(DIRECTORY)
        identity = ({"platform": "GOES 19", "instrument": "ABI", "production_environment": "prod",
                     "scene_id": "Full Disk"} if enterprise else {"platform_ID": "G19"})
        if (_text(data.attrs["dataset_name"]) != key.split("/")[-1]
                or any(_text(data.attrs[k]) != v for k, v in identity.items())
                or _text(data.attrs["production_data_source"]) != "Realtime"):
            raise ValueError("identidade do quadro divergente")
        for name, expected in (("start", start), ("end", end)):
            stamp = _text(data.attrs["time_coverage_" + name])
            # O Enterprise preserva décimos de segundo no nome e trunca no cabeçalho.
            if enterprise:
                expected = expected.replace(microsecond=0)
            if _utc(datetime.fromisoformat(stamp.replace("Z", "+00:00"))) != expected:
                raise ValueError("hora interna do quadro divergente")
        rate, flags = data["RRQPE"], data["DQF"]
        quality = (_enterprise_quality(rate, flags) if enterprise else
                   rate.dtype.kind == "u" and rate.dtype.itemsize == 2 and flags.dtype == np.dtype("u1")
                   and _text(flags.attrs["flag_meanings"]).split()[0] == "good_quality_qf"
                   and flags.attrs["flag_values"][0] == 0 and _scalar(flags.attrs, "_FillValue") != 0)
        if (rate.shape != (SIDE, SIDE) or flags.shape != rate.shape or not quality
                or _text(rate.attrs["units"]) != "mm h-1" or _text(rate.attrs["standard_name"]) != "rainfall_rate"
                or _text(rate.attrs["grid_mapping"]) != "goes_imager_projection"):
            raise ValueError("campo, unidade ou qualidade RRQPE incompatível")
        grid = _grid(data)
        # Ler uma vez por quadro. Decodificar em float só os recortes solicitados.
        raw, dqf = rate[:], flags[:]
        attrs = {k: rate.attrs[k] for k in ("scale_factor", "add_offset", "_FillValue", "valid_range")}
        result = {}
        for point, site in sites.items():
            row, col, inside = _indices(site, grid)
            result[point] = _rates(raw[row, col], dqf[row, col], attrs, inside)
        return end, result


def _read(entries, now, sites, load):
    try:
        scans = _select(entries, now)
        return [_decode(load(scan[2]), scan, sites) for scan in scans]
    except Unavailable:
        raise
    except (HTTPException, OSError, ValueError, KeyError, RuntimeError, ET.ParseError,
            TypeError, IndexError, AttributeError, ImportError, OverflowError) as exc:
        raise Unavailable(f"falha na coleta GOES-19: {exc}") from exc


def frames(now, sites, *, fetch=_fetch, enterprise=True):
    """Três quadros consecutivos. Somente os dois catálogos horários mais recentes."""
    now = _utc(now)
    base, folder = (ENTERPRISE_BASE, _enterprise_prefix) if enterprise else (BASE, _prefix)
    entries = (entry for prefix in (folder(now), folder(now - timedelta(hours=1)))
               for entry in _catalog(fetch(base + "?list-type=2&prefix=" + prefix, MAX_CATALOG), prefix, now))
    return _read(entries, now, sites, lambda key: fetch(base + key, MAX_FILE))


def replay(directory, now, sites):
    """Reproduzir capturas locais sem rede. A data de publicação original não é inferida."""
    now = _utc(now)
    directory = Path(directory)

    def local(name, limit):
        with (directory / name).open("rb") as src:
            return src.read(limit + 1)

    def entries():
        if (directory / "enterprise.xml").is_file():
            for filename, dt in (("enterprise.xml", now), ("enterprise-previous.xml", now-timedelta(hours=1))):
                yield from _catalog(local(filename, MAX_CATALOG), _enterprise_prefix(dt), now)
        elif (directory / "catalog.xml").is_file():
            # Catálogo salvo no ensaio das horas cheias, apenas o prefixo da hora anterior.
            yield from _catalog(local("catalog.xml", MAX_CATALOG), _prefix(now - timedelta(hours=1)), now)
        else:
            for path in directory.glob("*.nc"):
                match = KEY.fullmatch(path.name)
                if match:
                    yield _prefix(_timestamp(match[1])) + path.name, path.stat().st_size
                elif match := ENTERPRISE_KEY.fullmatch(path.name):
                    yield _enterprise_prefix(_enterprise_time(match[1])) + path.name, path.stat().st_size

    return _read(entries(), now, sites, lambda key: local(Path(key).name, MAX_FILE))


def main():
    import numpy as np

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--replay", type=Path)
    parser.add_argument("--as-of")
    args = parser.parse_args()
    if bool(args.replay) != bool(args.as_of):
        parser.error("use --replay e --as-of juntos")
    sites = {p["point_id"]: p for panel in (s.STATIONS, s.CEMADEN, s.EXTRA) for p in s.read_panel(panel)}
    try:
        results = (replay(args.replay, datetime.fromisoformat(args.as_of.replace("Z", "+00:00")), sites)
                   if args.replay else frames(s.now(), sites))
    except (Unavailable, ValueError) as exc:
        parser.exit(1, f"Indisponível: {exc}\n")
    for end, windows in results:
        centers = np.array([v[SIZE//2, SIZE//2] for v in windows.values()])
        print(end.isoformat(), f"centros válidos {np.isfinite(centers).sum()}/{len(sites)}, "
              f"taxa positiva {(centers > 0).sum()}, sem pixels válidos "
              f"{sum(not np.isfinite(v).any() for v in windows.values())}")


if __name__ == "__main__":
    main()
