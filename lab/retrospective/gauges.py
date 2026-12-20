"""Pluviômetros INMET, acumulados na hora encerrada em cada marca UTC.

python -m lab.retrospective.gauges --out /dados /dados/2024.zip /dados/2025.zip /dados/2026.zip
python -m lab.retrospective.gauges --out /dados/longo /dados/{2021..2026}.zip  # Bash

Os ZIPs anuais são os do portal de históricos. Dados e auditoria ficam fora do
projeto. Uma linha por código do painel de 2024–26, inclusive sem leituras.
Anos anteriores consecutivos ampliam só o eixo temporal, até 2021 inclusive.
O catálogo usa a última posição publicada. Não une locais distantes sob o
mesmo código. Cada célula sem observação utilizável continua NaN.
"""
from __future__ import annotations

import argparse
from collections import Counter
import csv
from datetime import datetime, timedelta, timezone
import hashlib
import json
import math
from pathlib import Path
import re
from tempfile import TemporaryDirectory
from zipfile import ZipFile

import numpy as np

from lab import inmet, inmet_archive, sources

YEARS = (2024, 2025, 2026)
AVAILABLE_YEARS = (2021, 2022, 2023) + YEARS
START = datetime(2024, 1, 1, tzinfo=timezone.utc)
STOP = datetime(2026, 12, 1, tzinfo=timezone.utc)
COLUMNS = ("station", "lat", "lon", "region", "uf", "name")
REGIONS = {uf: region for region, states in {
    "N": "AC AM AP PA RO RR TO", "NE": "AL BA CE MA PB PE PI RN SE",
    "CO": "DF GO MS MT", "SE": "ES MG RJ SP", "S": "PR RS SC",
}.items() for uf in states.split()}
MAX_MM = 300
ZERO_HOURS = 90 * 24
FLAT_HOURS = 24
MAX_KM = 1
MAX_ALT_M = 100


def location(header, filename):
    """Esquema dos arquivos anuais. A altitude pode faltar (ex. A772)."""
    try:
        lines = header.decode("utf-8-sig").splitlines()
    except UnicodeDecodeError:
        lines = header.decode("latin1").splitlines()
    if len(lines) < 9:
        raise ValueError(f"cabeçalho incompleto em {filename}")
    fields = [inmet.norm(c) for c in lines[8].split(";")]
    rain = "PRECIPITACAO TOTAL HORARIO MM"
    if fields[:3] != ["DATA", "HORA UTC", rain] or fields.count(rain) != 1:
        raise ValueError(f"esquema de precipitação inesperado em {filename}")
    meta = {}
    for line in lines[:8]:
        key, _, value = line.partition(";")
        key = inmet.norm(key)
        if key in meta:
            raise ValueError(f"metadado duplicado em {filename}")
        meta[key] = value.strip()
    if not {"UF", "REGIAO", "ESTACAO", "CODIGO WMO", "LATITUDE", "LONGITUDE", "ALTITUDE"} <= meta.keys():
        raise ValueError(f"metadados incompletos em {filename}")
    station, uf, region = meta["CODIGO WMO"], meta["UF"], meta["REGIAO"]
    if (not re.fullmatch(r"[A-Z][0-9]{3}", station) or not meta["ESTACAO"]
            or REGIONS.get(uf) != region
            or not Path(filename).name.startswith(f"INMET_{region}_{uf}_{station}_")):
        raise ValueError(f"identidade, região ou UF divergente em {filename}")
    lat, lon, alt = (inmet.number(meta[key]) for key in ("LATITUDE", "LONGITUDE", "ALTITUDE"))
    if (lat is None or lon is None or not -34 <= lat <= 6 or not -74 <= lon <= -28
            or (alt is not None and not -500 <= alt <= 9000)):
        raise ValueError(f"coordenadas inválidas em {filename}")
    return dict(station=station, lat=lat, lon=lon, region=region, uf=uf,
                name=meta["ESTACAO"], altitude_m=alt)


def same_site(new, old):
    distance = sources.distance(dict(latitude=new["lat"], longitude=new["lon"]),
                                old["lat"], old["lon"])
    a, b = new["altitude_m"], old["altitude_m"]
    return (new["uf"] == old["uf"] and distance <= MAX_KM
            and (a is None or b is None or abs(a - b) <= MAX_ALT_M))


def hours(year):
    """Chaves exatas para validar simultaneamente data, ano e hora cheia UTC."""
    first = datetime(year, 1, 1, tzinfo=timezone.utc)
    stop = min(STOP, first.replace(year=year + 1))
    return {(first + timedelta(hours=i)).strftime("%Y/%m/%d;%H00 UTC;").encode(): i
            for i in range((stop - first).days * 24)}


def parse_rain(lines, index):
    """Uma estação-ano. Duplicatas invalidam a hora inteira em qualquer ordem."""
    values = np.full(len(index), np.nan, dtype=np.float32)
    seen = bytearray(len(index))
    counts = Counter()
    for row in lines:
        i = index.get(row[:20])
        if i is None:
            counts["invalid_timestamp"] += 1
            continue
        if seen[i]:
            values[i] = np.nan
            counts["duplicate_rows"] += 1
            continue
        seen[i] = 1
        raw = row[20:].partition(b";")[0]
        if raw == b"0":
            values[i] = 0
        elif raw in (b"", b"-9999", b"NULL", b"NA", b"N/A"):
            counts["missing"] += 1
        else:
            try:
                mm = float(raw.replace(b",", b"."))
            except ValueError:
                counts["invalid_mm"] += 1
                continue
            if not math.isfinite(mm) or not 0 <= mm <= MAX_MM:
                counts["invalid_mm"] += 1
                continue
            values[i] = mm
    counts["no_row"] = seen.count(0)
    return values, counts


def screen(values, counts):
    """Triagem conservadora do alvo, sem consultar nenhuma previsão.

    Uma leitura positiva idêntica por um dia inteiro sugere sensor travado.
    Uma estação-ano só com zeros e ao menos 90 dias de leituras (mesmo
    intercaladas) é suspeita. Não se eliminam meses secos de um ano com chuva.
    São critérios de pesquisa, não uma certificação do instrumento.
    """
    repeated = (values[1:] == values[:-1]) & (values[1:] > 0)
    edges = np.flatnonzero(np.diff(repeated, prepend=False, append=False))
    for begin, end in edges.reshape(-1, 2):
        if end - begin + 1 >= FLAT_HOURS:
            counts["flat_positive"] += int(end - begin + 1)
            values[begin:end + 1] = np.nan
    valid = int(np.isfinite(values).sum())
    if valid >= ZERO_HOURS and not np.any(values > 0):
        counts["all_zero"] += valid
        values.fill(np.nan)
    counts["valid"] = int(np.isfinite(values).sum())
    counts["wet"] = int((values > 0).sum())


def prepare(archives, out):
    out = Path(out).resolve()
    if out.is_relative_to(Path(__file__).resolve().parents[2]):
        raise ValueError("mantenha os dados INMET fora do projeto")
    years = AVAILABLE_YEARS[-len(archives):]
    if len(archives) < len(YEARS) or set(archives) != set(years):
        raise ValueError("forneça anos consecutivos de 2021, 2022, 2023 ou 2024 até 2026")
    start = START.replace(year=years[0])
    end = np.arange(int(start.timestamp()), int(STOP.timestamp()), 3600, dtype=np.int64)
    sites, series, audit = {}, {}, {}
    # O painel e a posição de referência já estão definidos ao chegar a 2023.
    for year in reversed(years):
        path = Path(archives[year])
        if path.stat().st_size > inmet_archive.MAX_ZIP:
            raise ValueError(f"arquivo grande demais em {year}")
        with path.open("rb") as stream:
            sha = hashlib.file_digest(stream, "sha256").hexdigest()
        index = hours(year)
        offset = (datetime(year, 1, 1, tzinfo=timezone.utc) - start).days * 24
        records = {}
        excluded = set()
        totals = Counter()
        with ZipFile(path) as archive:
            for item in inmet_archive._members(archive):
                payload = archive.read(item)
                meta = location(payload[:4096], item.filename)
                code = meta["station"]
                if code in records or code in excluded:
                    raise ValueError(f"estação repetida em {year} {code}")
                values, counts = parse_rain(payload.splitlines()[9:], index)
                if counts["no_row"] == len(index):
                    raise ValueError(f"nenhum horário compatível em {year} {code}")
                if code not in sites:
                    if year < YEARS[0]:
                        excluded.add(code)
                        continue
                    sites[code] = meta
                    series[code] = np.full(end.size, np.nan, dtype=np.float32)
                if same_site(sites[code], meta):
                    screen(values, counts)
                    series[code][offset:offset + len(values)] = values
                else:
                    counts["different_site"] = int(np.isfinite(values).sum())
                    counts["valid"] = counts["wet"] = 0
                records[code] = {**meta, **counts}
                totals.update(counts)
        audit[year] = dict(url=f"{inmet_archive.BASE}{year}.zip", sha256=sha,
                           hours=len(index), stations=len(records), totals=totals, records=records)
        if year < YEARS[0]:
            audit[year]["excluded_stations"] = sorted(excluded)

    codes = sorted(sites)
    out.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=out) as tmp:
        stage = Path(tmp)
        with (stage / "stations.csv").open("w", newline="", encoding="utf8") as file:
            writer = csv.DictWriter(file, COLUMNS, extrasaction="ignore")
            writer.writeheader()
            writer.writerows(sites[code] for code in codes)
        (stage / "gauges.json").write_text(json.dumps(audit, ensure_ascii=False, indent=2),
                                           encoding="utf8")
        np.savez(stage / "gauges.npz", station=np.asarray(codes), end=end,
                 mm=np.stack([series[code] for code in codes]))
        for name in ("stations.csv", "gauges.json", "gauges.npz"):
            (stage / name).replace(out / name)
    return audit


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("archives", nargs="+", type=Path, metavar="ZIP",
                        help="3 a 6 ZIPs anuais consecutivos em ordem cronológica até 2026")
    args = parser.parse_args()
    if not len(YEARS) <= len(args.archives) <= len(AVAILABLE_YEARS):
        parser.error("esperados 3 a 6 ZIPs anuais consecutivos até 2026")
    years = AVAILABLE_YEARS[-len(args.archives):]
    audit = prepare(dict(zip(years, args.archives)), args.out)
    for year in years:
        print(year, audit[year]["stations"], dict(audit[year]["totals"]))


if __name__ == "__main__":
    main()
