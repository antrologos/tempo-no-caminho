"""Comparação mundial retrospectiva GFS × METAR/SPECI, separada do placar do app."""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import gzip
import json
from pathlib import Path

from . import sources as s, world_gfs, world_metar
from .collect import atomic, encode, HOUR
from .science.archive import numeric, utc

TOLERANCE = 15 * 60
HEADER = ["icao", "country", "lat", "lon", "alt_m", "observed_epoch", "temp_c",
          "wind_kmh", "visibility_lt_1000m", "gfs_temp_c", "gfs_wind_kmh", "gfs_visibility_m", "grid_km"]


def window(now):
    return now.replace(hour=now.hour//12*12, minute=0, second=0, microsecond=0)


def check_source(info, target):
    cycle = utc(info["cycle"])
    published = utc(info["last_modified"])
    lead = 12 + target.hour % 6
    if (utc(info["valid_at"]) != target or not cycle < published <= target-6*HOUR
            or target.minute or target.second or target.microsecond
            or target-cycle != lead*HOUR or info["lead_hours"] != lead):
        raise ValueError("vigência ou disponibilidade prévia da previsão GFS não comprovada")


def capture(root, now):
    """No máximo um par de arquivos por metade de dia UTC, sem consultas por estação."""
    begin = window(now)
    path = root / begin.strftime("%Y/%m/%d/%H.json.gz")
    if path.exists():
        return path
    stations, readings, metar = world_metar.snapshot()
    stamp = utc(metar["generated_at"])
    if abs(stamp-now) > HOUR/4:
        raise ValueError("horário incoerente no extrato NOAA")
    target = stamp.replace(minute=0, second=0, microsecond=0)
    # Uma captura raramente atravessa 00 ou 12 UTC. Atribuir ao horário real.
    path = root / window(stamp).strftime("%Y/%m/%d/%H.json.gz")
    if path.exists():
        return path
    points = {k: stations[k] for k, row in readings.items()
              if abs(row[0]-target.timestamp()) <= TOLERANCE and row[0] <= stamp.timestamp()}
    if not points:
        raise ValueError("nenhum METAR/SPECI compatível com a hora de previsão")
    cycle = target - (12 + target.hour % 6) * HOUR
    values, gfs = world_gfs.snapshot(cycle, target, points)
    check_source(gfs, target)
    if points.keys() != values.keys():
        raise ValueError("amostra GFS incompleta")
    pairs = [[k, stations[k][3], *stations[k][:3], *readings[k], *values[k]] for k in sorted(points)]
    data = dict(schema=1, fields=HEADER, target=s.iso(target), catalogue=len(stations),
                recent=len(readings), metar=metar, gfs=gfs, pairs=pairs)
    atomic(path, gzip.compress(encode(data), mtime=0))
    return path


def load(path):
    with gzip.open(path, "rb") as f:
        data = json.load(f)
    target = utc(data["target"])
    stamp = utc(data["metar"]["generated_at"])
    check_source(data["gfs"], target)
    if (data["schema"] != 1 or data["fields"] != HEADER or not target <= stamp < target+HOUR
            or not 0 < len(data["pairs"]) <= data["recent"] <= data["catalogue"]):
        raise ValueError(f"lote mundial incompatível em {path}")
    seen = set()
    limits = {2:(-90,90), 3:(-180,180), 4:(-500,6000), 6:(-95,60), 7:(0,450),
              9:(-110,75), 10:(0,600), 11:(0,1_000_000), 12:(0,19.7)}
    for row in data["pairs"]:
        if (len(row) != len(HEADER) or row[0] in seen or type(row[5]) is not int
                or abs(row[5]-target.timestamp()) > TOLERANCE
                or any(numeric(row[i], lo) is None or row[i] > hi for i,(lo,hi) in limits.items()
                       if i not in (6,7) or row[i] is not None)
                or not 0 <= stamp.timestamp()-row[5] <= 3600
                or (row[8] is not None and type(row[8]) is not bool) or all(x is None for x in row[6:9])):
            raise ValueError(f"par repetido ou incompatível em {path}")
        seen.add(row[0])
    return data


class Sample:
    def __init__(self):
        self.sites = set()
        self.countries = set()
        self.counts = Counter()
        self.errors = Counter()

    def add(self, row):
        self.sites.add(row[0])
        self.countries.add(row[1])
        n = self.counts
        n["pairs"] += 1
        for name, observed, predicted in (("temp_c", row[6], row[9]), ("wind_kmh", row[7], row[10])):
            if observed is not None:
                n[name] += 1
                self.errors[name] += abs(predicted-observed)
        if row[8] is not None:
            n["visibility"] += 1
            if row[11] < 1000:
                n["hits" if row[8] else "false_alarms"] += 1
            else:
                n["misses" if row[8] else "correct_negatives"] += 1

    def summary(self):
        n = self.counts
        result = {k:n[k] for k in ("pairs", "temp_c", "wind_kmh", "visibility", "hits",
                                    "false_alarms", "misses", "correct_negatives")}
        for name in ("temp_c", "wind_kmh"):
            result["mae_"+name] = round(self.errors[name]/n[name], 2) if n[name] else None
        return dict(sites=len(self.sites), countries=len(self.countries), **result)


def report(root, last):
    data = load(last)
    target = utc(data["target"])
    if last != root / window(target).strftime("%Y/%m/%d/%H.json.gz"):
        raise ValueError("lote mais recente fora da janela correspondente")
    total, countries = Sample(), defaultdict(Sample)
    batches = 0
    for offset in range(60):
        slot = window(target)-offset*12*HOUR
        path = root / slot.strftime("%Y/%m/%d/%H.json.gz")
        if not path.exists():
            continue
        batch = data if path == last else load(path)
        if window(utc(batch["target"])) != slot:
            raise ValueError("arquivo de outra janela")
        batches += 1
        for row in batch["pairs"]:
            total.add(row)
            countries[row[1]].add(row)
        if not offset:
            latest = total.summary()
    return dict(schema=1, target=data["target"], latest=latest, recent=data["recent"],
                catalogue=data["catalogue"], batches=batches, summary=total.summary(),
                countries={k:v.summary() for k,v in sorted(countries.items())},
                last_file=str(last.relative_to(root)), last_bytes=last.stat().st_size,
                last_sha256=s.digest(last.read_bytes()), published=data["gfs"]["last_modified"],
                cycle=data["gfs"]["cycle"])


def markdown(r):
    now, total = r["latest"], r["summary"]
    lines = ["# Avaliação mundial do GFS em aeródromos", "",
             f'**{now["sites"]} locais com pares em {now["countries"]} países ou territórios** '
             f'para a hora de {r["target"]}. O catálogo tinha {r["catalogue"]} locais e '
             f'{r["recent"]} boletins recentes com pelo menos uma variável válida.', "",
             f'Ciclo GFS de {r["cycle"]}. Arquivo publicado em {r["published"]}. '
             f'[Lote compactado](../world/{r["last_file"]}) · [Indicadores](world.json)', "",
             "Comparação retrospectiva de um modelo da NOAA com medições de aeroportos. "
             "O resultado não mede o desempenho do aplicativo ou a chuva nas estradas. "
             "A concentração de aeroportos e os horários de emissão variam entre países.", "",
             f'## Últimos 30 dias · lotes disponíveis ({r["batches"]})', "",
             "Erro absoluto médio de temperatura e vento. Quanto menor, melhor. "
             "O vento do modelo a 10 m e a média do boletim podem ter durações diferentes. "
             "Para visibilidade abaixo de 1 km, uma perda é um evento sem previsão. "
             "Um falso aviso é uma previsão de baixa visibilidade sem confirmação. "
             "Campos ausentes ou inconclusivos ficam fora do denominador da variável.", "",
             "| País ou território | Locais | Pares | Erro °C (n) | Erro km/h (n) | Visibilidade (n) | Acertos <1 km | Perdas | Falsos avisos |",
             "|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for country, v in [("Total",total), *r["countries"].items()]:
        def mae(k):
            return f'{v["mae_"+k]} ({v[k]})' if v[k] else "—"
        lines.append(f'| {country} | {v["sites"]} | {v["pairs"]} | {mae("temp_c")} | {mae("wind_kmh")} | '
                     f'{v["visibility"]} | {v["hits"]} | {v["misses"]} | {v["false_alarms"]} |')
    lines += ["", "Fontes públicas da NOAA, [GFS](https://registry.opendata.aws/noaa-gfs-bdp-pds/) "
              "e [Aviation Weather Center](https://aviationweather.gov/data/api/). "
              "[Método e limites](https://github.com/antrologos/tempo-no-caminho/blob/main/lab/WORLD.md)", ""]
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", required=True, type=Path)
    root = parser.parse_args().root
    last = capture(root/"world", s.now())
    result = report(root/"world", last)
    atomic(root/"reports/world.json", encode(result))
    atomic(root/"reports/world.md", markdown(result).encode())
    print(result["latest"], result["last_bytes"], "bytes compactados")


if __name__ == "__main__":
    main()
