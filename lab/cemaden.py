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
from itertools import zip_longest
from time import monotonic, sleep
from urllib.error import HTTPError

from . import sources as s
from .collect import read, save, verify

BASE = "https://mapservices.cemaden.gov.br/MapaInterativoWS/resources/horario"
PANEL = s.CEMADEN
INITIAL_PANEL = PANEL.parent / "panels" / "v1" / "cemaden.csv"
COUNTS = {"Norte": 14, "Nordeste": 14, "Centro-Oeste": 4, "Sudeste": 4, "Sul": 4}
TRANSIENT = {500, 502, 503, 504}
BUDGET_SECONDS = 480
HOUR = timedelta(hours=1)
DELAY = 2 * HOUR


def points():
    pts = s.read_panel(PANEL)
    if (Counter(p["region"] for p in pts) != COUNTS
            or len({p["uf"] for p in pts}) != 27
            or len({p["station_id"] for p in pts}) != len(pts)
            or len({(p["latitude"], p["longitude"]) for p in pts}) != len(pts)):
        raise ValueError("painel do Cemaden incompleto ou repetido")
    # Uma revisão do catálogo não pode reaproveitar o código de um sensor antigo.
    original = s.read_panel(INITIAL_PANEL)
    if pts[:len(original)] != original:
        raise ValueError("cadastro original do Cemaden modificado")
    _validate_ids(pts)
    return pts


def _validate_ids(pts):
    for p in pts:
        if not (re.fullmatch(r"CM[0-9]+", p["point_id"]) and re.fullmatch(r"[0-9]{7}", p["codibge"])
                and p["station_id"].startswith(p["codibge"]) and re.fullmatch(r"[A-Z]{2}", p["uf"])):
            raise ValueError("identificação inválida no painel do Cemaden")


def extra_points():
    pts = s.read_panel(s.EXTRA)
    all_sites = points() + pts
    _validate_ids(pts)
    if (Counter(p["region"] for p in all_sites) != {r: 20 for r in COUNTS}
            or any(len({p[k] for p in all_sites}) != len(all_sites)
                   for k in ("point_id", "station_id", "codibge"))
            or len({(p["latitude"], p["longitude"]) for p in all_sites}) != len(all_sites)):
        raise ValueError("expansão do Cemaden incompleta ou repetida")
    # Intercalar regiões mesmo quando alguns grupos são menores.
    groups = [[p for p in pts if p["region"] == region] for region in COUNTS]
    return [p for row in zip_longest(*groups) for p in row if p]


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


def _recent(root, now, *, extra=False):
    """Reter revisões tardias e preencher interrupções dentro da janela de 96 horas."""
    previous = {}
    versions = {s.digest(p.read_bytes()) for p in ((s.EXTRA,) if extra else (INITIAL_PANEL, PANEL))}
    for ago in range(4, -1, -1):
        directory = root / (now - timedelta(days=ago)).strftime("%Y/%m/%d")
        for path in sorted(directory.glob("cemaden-extra-??.json" if extra else "cemaden-??.json")):
            manifest = verify(path)
            if manifest["data_type"] != "cemaden" or manifest["panel_sha256"] not in versions:
                raise ValueError("lote anterior do Cemaden incompatível")
            for row in read(path.with_suffix(".jsonl.gz")):
                previous[row["point_id"], row["valid_at"]] = row["quality"], row["values"]
    return previous


def _fetch(fetch, url, deadline, pause):
    """Uma nova tentativa limitada para falhas transitórias de comunicação."""
    try:
        return fetch(url)
    except OSError as exc:
        if isinstance(exc, HTTPError):
            if exc.code not in TRANSIENT:
                raise
            exc.close()
        if monotonic() + 2 >= deadline:
            raise
        pause(2)
    return fetch(url)


def _order(sites):
    """Intercalar as versões para que uma pane tardia não afete só o Norte e o Nordeste."""
    original = len(s.read_panel(INITIAL_PANEL))
    north = [p for p in sites[original:] if p["region"] == "Norte"]
    northeast = [p for p in sites[original:] if p["region"] == "Nordeste"]
    return [p for group in zip(sites[:original:2], north, sites[1:original:2], northeast,
                               strict=True) for p in group]


def capture(root, fetch=s.get, clock=s.now, *, pause=sleep, extra=False):
    started = clock()
    prefix = "cemaden-extra" if extra else "cemaden"
    path = root / started.strftime(f"%Y/%m/%d/{prefix}-%H.json")
    if path.exists():
        return verify(path)
    previous = _recent(root, started, extra=extra)
    rows, requests, errors = [], [], []
    cutoff = s.iso(started - DELAY - 24 * HOUR)
    deadline = monotonic() + BUDGET_SECONDS
    failures = 0
    sites = extra_points() if extra else _order(points())
    for i, p in enumerate(sites):
        if monotonic() >= deadline or failures >= 4:
            errors.append({"reason": "coleta interrompida", "pending": len(sites)-i})
            break
        url = f"{BASE}/{p['point_id'][2:]}/95"
        try:
            data, sha, received = _fetch(fetch, url, deadline, pause)
            failures = 0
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
            if status is not None:
                exc.close()
            if isinstance(exc, OSError) and (status is None or status in TRANSIENT):
                failures += 1
            else:
                failures = 0
            errors.append({"station_id": p["station_id"], "reason": f"HTTP {status}" if status else type(exc).__name__})
            if status in (401, 403, 429):
                pending = len(sites) - i - 1
                if pending:
                    errors.append({"reason": "coleta interrompida", "pending": pending})
                break
    return save(path, "cemaden", rows, requests, errors, clock(), panel=s.EXTRA if extra else PANEL)
