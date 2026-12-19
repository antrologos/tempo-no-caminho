"""Pluviômetros próprios do Cemaden/MCTI no Mapa Interativo, dados provisórios.

A camada automática consulta a série pública em mm/h (manual §2.4.1).
https://mapainterativo.cemaden.gov.br/arquivos/MapaInterativo.pdf
https://resources.cemaden.gov.br/graficos/interativo/grafico_pcds.php?idpcd=2997
A série por estação não é o acumulado móvel do mapa nem o arquivo mensal.
Altitude do terreno em cemaden.csv via Open-Meteo, Copernicus DEM 2021 GLO-90
(https://doi.org/10.5270/ESA-c5d3d65). O serviço não informa altura do sensor.
"""
from __future__ import annotations

import re
from collections import Counter
from datetime import datetime, timedelta
from urllib.error import HTTPError

from . import sources as s
from .collect import read, save, verify

BASE = "https://mapservices.cemaden.gov.br/MapaInterativoWS/resources/horario"
PANEL = s.CEMADEN
HOUR = timedelta(hours=1)
DELAY = 2 * HOUR


def points():
    pts = s.read_panel(PANEL)
    if (Counter(p["region"] for p in pts) != dict.fromkeys(
            ("Norte", "Nordeste", "Centro-Oeste", "Sudeste", "Sul"), 4)
            or len({p["station_id"] for p in pts}) != 20):
        raise ValueError("painel do Cemaden incompleto ou repetido")
    for p in pts:
        if not (re.fullmatch(r"CM[0-9]+", p["point_id"]) and re.fullmatch(r"[0-9]{7}", p["codibge"])
                and p["station_id"].startswith(p["codibge"]) and re.fullmatch(r"[A-Z]{2}", p["uf"])):
            raise ValueError("identificação inválida no painel do Cemaden")
    return pts


def parse(data, p, received):
    """Cada coluna é a hora de fim em UTC. Somente sua linha de data pode ter valor."""
    station = data["estacao"]
    if (station["idRede"]["sigla"] != "CEMADEN" or station["idRede"]["idRede"] != 11
            or station["status"] != "ENABLED" or station["idTipoestacao"]["idTipoestacao"] != 1
            or "CM" + str(station["idEstacao"]) != p["point_id"] or station["codEstacao"] != p["station_id"]
            or station["idMunicipio"]["uf"] != p["uf"] or str(station["idMunicipio"]["codibge"]) != p["codibge"]
            or station["latitude"] != p["latitude"] or station["longitude"] != p["longitude"]):
        raise ValueError("estação, rede ou posição mudou")
    hours, matrix = data["horarios"], data["acumulados"]
    days = [datetime.strptime(d, "%d/%m/%Y").replace(tzinfo=s.UTC) for d in data["datas"]]
    if (not days or len(hours) != 96 or len(matrix) != len(days)
            or any(len(row) != len(hours) for row in matrix)
            or not re.fullmatch(r"(?:[0-9]|1[0-9]|2[0-3])h", hours[0])):
        raise ValueError("dimensões ou hora do quadro inválidas")
    first = days[0] + int(hours[0][:-1]) * HOUR
    last = first + (len(hours) - 1) * HOUR
    if last > received or received - last > 96 * HOUR:
        raise ValueError("série futura ou desatualizada")
    if days != [days[0] + timedelta(days=i) for i in range((last - days[0]).days + 1)]:
        raise ValueError("sequência de dias inválida")
    for j, label in enumerate(hours):
        end = first + j * HOUR
        i = (end - days[0]).days
        if label != f"{end.hour}h" or any(row[j] is not None for k, row in enumerate(matrix) if i != k):
            raise ValueError("hora repetida ou coluna associada ao dia errado")
        if received - end < DELAY:
            continue
        mm = matrix[i][j]
        # Nulo dentro da diagonal é lacuna. Não inferir tempo seco de lacunas nem de '-'.
        if mm is None:
            quality = "missing"
        elif type(mm) not in (int, float) or not 0 <= mm <= 500:
            quality, mm = "suspect", None
        else:
            quality = "ok"
        row = s.station_record(p, "CEMADEN", p["station_id"], p["latitude"], p["longitude"], None, end, received)
        yield {**row, "model": "pluviometro", "provisional": True, "quality": quality,
               "duration_minutes": 60, "interval_start": s.iso(end - HOUR),
               "values": {"precipitation_mm": mm}}


def _recent(root, now):
    """Reter revisões tardias e preencher interrupções dentro da janela de 96 horas."""
    previous = {}
    for ago in range(4, -1, -1):
        directory = root / (now - timedelta(days=ago)).strftime("%Y/%m/%d")
        for path in sorted(directory.glob("cemaden-??.json")):
            verify(path)
            for row in read(path.with_suffix(".jsonl.gz")):
                previous[row["point_id"], row["valid_at"]] = row["quality"], row["values"]
    return previous


def capture(root, fetch=s.get, clock=s.now):
    started = clock()
    path = root / started.strftime("%Y/%m/%d/cemaden-%H.json")
    if path.exists():
        return verify(path)
    previous = _recent(root, started)
    rows, requests, errors = [], [], []
    cutoff = s.iso(started - DELAY - 24 * HOUR)
    for p in points():
        url = f"{BASE}/{p['point_id'][2:]}/95"
        try:
            data, sha, received = fetch(url)
            parsed = list(parse(data, p, received))
            part = [r for r in parsed if r["valid_at"] > cutoff or
                    previous.get((r["point_id"], r["valid_at"])) != (r["quality"], r["values"])]
            valid = [r for r in parsed if r["quality"] == "ok"]
            rows.extend(part)
            requests.append({"url": url, "sha256": sha, "retrieved_at": s.iso(received),
                             "records": len(part), "available": len(valid),
                             "latest": valid[-1]["valid_at"] if valid else None})
            if not valid or valid[-1]["valid_at"] <= cutoff:
                errors.append({"station_id": p["station_id"], "reason": "sem medição recente"})
        except (OSError, ValueError, KeyError, TypeError, IndexError, AttributeError) as exc:
            status = exc.code if isinstance(exc, HTTPError) else None
            errors.append({"station_id": p["station_id"], "reason": f"HTTP {status}" if status else type(exc).__name__})
            if status in (401, 403, 429):
                break
    return save(path, "cemaden", rows, requests, errors, clock(), panel=PANEL)
