"""Captura prospectiva e importação de observações locais. Python 3.10+."""
from __future__ import annotations

import argparse
import gzip
import json
import os
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta
from pathlib import Path
from tempfile import NamedTemporaryFile
from urllib.error import HTTPError, URLError

from . import sources as s, wn_commit

HOUR = timedelta(hours=1)
# Fins dos intervalos desde a hora UTC de início do lote de estações.
ENDS = (*range(1, 25), *range(43, 49), *range(67, 73))
OPERATIONAL_ONLY = range(13, 19)  # ampliação exclusiva da avaliação operacional

# Unidades conservadoras estimadas por lote de dez pontos, por produto.
COST = {"forecast": 45, "ensemble": 122, "history": 10, "awc": 0}
BUDGET = 9000
PRODUCTS = {"forecasts": ("forecast", "ensemble"),
            "observations": ("awc",), "hindcasts": ("history",)}
LICENSE = {
    "forecasts": "Open-Meteo / ECMWF, NOAA, DWD, Met Office. CC BY 4.0. Séries normalizadas.",
    "observations": "NOAA Aviation Weather Center. Dados de aeródromos normalizados, sem endosso oficial.",
    "hindcasts": "Google DeepMind WeatherNext 3 via Open-Meteo, somente passado ≥1 h. CC BY 4.0.",
    "ghcnh": "NOAA NCEI GHCNh via AWS. CC0 1.0. Chuva horária em mm, sem endosso oficial.",
    "inmet": "INMET. Uso local conforme autorização do arquivo de origem.",
    "cemaden": "Cemaden/MCTI, pluviômetros automáticos. Dados provisórios de chuva horária. "
               "Decreto 8.777/2016, art. 4º. Cota de terreno Copernicus DEM GLO-90 via Open-Meteo.",
}


def encode(value):
    return (json.dumps(value, sort_keys=True, ensure_ascii=False, allow_nan=False, separators=(",", ":")) + "\n").encode()


def atomic(path, payload):
    path.parent.mkdir(exist_ok=True, parents=True)
    with NamedTemporaryFile(dir=path.parent, prefix=".stage-", delete=False) as tmp:
        tmp.write(payload)
        tmp.flush()
        os.fsync(tmp.fileno())
    os.replace(tmp.name, path)


def read(path):
    with gzip.open(path, "rt", encoding="utf8") as f:
        yield from map(json.loads, f)


def verify(path):
    manifest = json.loads(path.read_bytes())
    data = path.with_suffix(".jsonl.gz")
    if s.digest(data.read_bytes()) != manifest["sha256"]:
        raise ValueError(f"arquivo corrompido: {data}")
    if sum(1 for _ in read(data)) != manifest["records"]:
        raise ValueError(f"contagem divergente: {data}")
    return manifest


def code_digest():
    return s.digest(b"".join(p.name.encode() + b"\0" + p.read_bytes()
                            for p in sorted(Path(__file__).parent.glob("*.py"))
                            if not p.name.startswith("test")))


def save(path, name, rows, requests, errors, decision, *, panel=s.POINTS, license_text=None):
    if path.exists():
        return verify(path)
    for row in rows:
        if row["retrieved_at"] > s.iso(decision):
            raise ValueError("decisão anterior à coleta")
        row["decision_at"] = s.iso(decision)
    payload = gzip.compress(b"".join(encode(row) for row in rows), compresslevel=5, mtime=0)
    data = path.with_suffix(".jsonl.gz")
    atomic(data, payload)
    if sum(1 for _ in read(data)) != len(rows):
        raise ValueError("contagem divergente ao gravar")
    manifest = {"schema": 1, "data_type": name, "license": license_text or LICENSE[name],
                "panel_sha256": s.digest(panel.read_bytes()), "panel_file": panel.name, "decision_at": s.iso(decision),
                "code_sha256": code_digest(),
                "records": len(rows), "quality": Counter(r["quality"] for r in rows),
                "points": len({r["point_id"] for r in rows}), "models": Counter(r["model"] for r in rows),
                "sha256": s.digest(payload), "requests": requests, "errors": errors}
    atomic(path, encode(manifest))
    return verify(path)


def quota(directory, cost, now, pause=time.sleep):
    if not cost:
        return
    path = directory / "quota.json"
    ledger = json.loads(path.read_bytes()) if path.exists() else []
    if sum(a["cost"] for a in ledger) + cost > BUDGET:
        raise RuntimeError("cota diária do laboratório atingida")
    history = ledger
    # Cotas por janela móvel, inclusive na virada UTC.
    prev = directory.parent.parent.parent / (now - timedelta(days=1)).strftime("%Y/%m/%d/quota.json")
    if prev.is_file():
        history = json.loads(prev.read_bytes()) + ledger
    recent = lambda seconds: [a for a in history if now.timestamp() - a["time"] < seconds]
    if sum(a["cost"] for a in recent(86400)) + cost > BUDGET:
        raise RuntimeError("cota móvel de 24 horas atingida")
    if sum(a["cost"] for a in recent(3600)) + cost > 4700:
        raise RuntimeError("cota horária do laboratório atingida")
    fresh = recent(60)
    if sum(a["cost"] for a in fresh) + cost > 500:
        pause(max(0, 61 - (now.timestamp() - max(a["time"] for a in fresh))))
    ledger.append({"time": int(max(now, s.now()).timestamp()), "cost": cost})
    atomic(path, encode(ledger))


def keep_hours(rows, selected, *, operational_only=()):
    """Conservar vizinhos temporais do mesmo lote, sem criar previsões extras."""
    volumes = {(r["point_id"],r["model"],r["valid_at"]):r["values"].get("precipitation_mm")
               for r in rows if r["model"] in s.MODELS and r["model"] != "best_match"}
    kept = [r for r in rows if r["valid_at"] in selected]
    for r in kept:
        if r["valid_at"] in operational_only:
            r["operational_only"] = True
        if r["model"] not in s.MODELS or r["model"] == "best_match":
            continue
        end = datetime.fromisoformat(r["valid_at"].replace("Z","+00:00"))
        for offset, label in ((-1,"previous_mm"),(1,"next_mm")):
            stamp = s.iso(end+offset*HOUR)
            key = (r["point_id"],r["model"],stamp)
            if stamp not in selected and key in volumes:
                r[label] = volumes[key]
    return kept


TRANSIENT = frozenset(("URLError", "TimeoutError", "ConnectionError", "ConnectionResetError",
                       "ConnectionRefusedError", "BrokenPipeError", "RemoteDisconnected",
                       "HTTP 408", "HTTP 500", "HTTP 502", "HTTP 503", "HTTP 504"))


def retry_room(root, now, panel, product, index):
    """Custear nova tentativa sem consumir o restante da rodada em curso."""
    panels = (s.EXTRA,) if panel == s.EXTRA else (s.POINTS, s.STATIONS, s.CEMADEN)
    sizes = {p: (len(s.read_panel(p))+9)//10 for p in panels}
    # Todos os painéis de previsão precedem todos os de histórico. Na fase
    # histórica, só falta concluir a fila de históricos a partir deste bloco.
    if product == "history":
        reserve = 0
        products = ("history",)
    else:
        reserve = sum(sizes.values()) * COST["history"]
        products = ("forecast",) if panel == s.EXTRA else PRODUCTS["forecasts"]
    for p in panels[panels.index(panel):]:
        for k in products:
            if p == panel and products.index(k) < products.index(product):
                continue
            # Inclui o próprio lote interrompido. A primeira tentativa já foi debitada.
            reserve += (sizes[p] - (index if (p, k) == (panel, product) else 0)) * COST[k]
    ledger = []
    for day in (now, now-24*HOUR):
        path = root / day.strftime("%Y/%m/%d/quota.json")
        if path.exists():
            ledger.extend(json.loads(path.read_bytes()))
    return all(reserve+sum(a["cost"] for a in ledger if now.timestamp()-a["time"] < span) <= cap
               for span, cap in ((3600, 4700), (86400, BUDGET)))


def collect(root, name, hours, fetch=s.get, clock=s.now, compact=False, *, panel=s.POINTS):
    """Uma fotografia por produto e hora UTC. Não substituir a primeira observação."""
    started = clock()
    directory = root / started.strftime("%Y/%m/%d")
    extra = panel != s.POINTS
    if extra and (name not in ("forecasts", "hindcasts") or panel not in (s.STATIONS, s.CEMADEN, s.EXTRA)):
        raise ValueError("painel de previsão incompatível")
    suffix = {s.STATIONS: "-gauges", s.CEMADEN: "-cemaden", s.EXTRA: "-extra"}.get(panel, "")
    path = directory / f"{name}{suffix}-{started.hour:02d}.json"
    recovery = None
    if path.exists():
        previous = verify(path)
        errors = previous["errors"]
        # Um 504 gravado na mesma hora não deve impedir a recuperação de METAR.
        # Preserve a falha e escreva no máximo um suplemento, com hora real.
        if (name != "observations" or previous["records"] or len(errors) != 1 or
                errors[0].get("product") != "awc" or errors[0].get("reason") not in TRANSIENT or
                previous["panel_sha256"] != s.digest(panel.read_bytes())):
            return previous
        recovery = s.digest(path.read_bytes())
        path = directory / f"observations-recovered-{started.hour:02d}.json"
        if path.exists():
            return verify(path)
    pts = s.stations() if panel == s.STATIONS else s.read_panel(panel) if extra else s.points()
    rows, requests, errors = [], [], []
    throttled = retried = False
    receipts = (name == "hindcasts" and panel in (s.STATIONS, s.CEMADEN)
                and os.environ.get("LAB_WN_RECEIPTS") == "1")
    products = ("forecast",) if panel == s.EXTRA and name == "forecasts" else PRODUCTS[name]
    for product in products:
        batches = [pts] if product == "awc" else [pts[i:i + 10] for i in range(0, len(pts), 10)]
        for index, batch in enumerate(batches):
            if throttled:
                break
            url = s.url_for(product, batch, hours)
            if receipts:
                url = url.replace("forecast_hours=0", "forecast_hours=10")
            check = clock()
            quota(root / check.strftime("%Y/%m/%d"), COST[product], check)
            requested = clock()
            try:
                retry = None
                try:
                    result, sha, received = fetch(url)
                except (URLError, TimeoutError, ConnectionError) as exc:
                    code = getattr(exc, "code", None)
                    reason = f"HTTP {code}" if code else type(exc).__name__
                    if (not (name in ("forecasts", "observations") or receipts)
                            or retried or reason not in TRANSIENT
                            or (COST[product] and not retry_room(root, clock(), panel, product, index))):
                        raise
                    retried = True
                    retry = reason
                    time.sleep(3)
                    check = clock()
                    quota(root / check.strftime("%Y/%m/%d"), COST[product], check)
                    result, sha, received = fetch(url)
                if product == "awc":
                    part = list(s.awc_records(batch, result, received))
                    if compact:
                        for r in part:
                            r.pop("original", None)
                            r.pop("wx_codes", None)
                else:
                    data = wn_commit.past(result, hours) if receipts else result
                    part = list(s.om_records(product, batch, data, received))
                if not part:
                    raise ValueError("sem registros")
                requests.append({"url": url, "sha256": sha, "retrieved_at": s.iso(received), "records": len(part)})
                if receipts:
                    requests[-1]["wn3_receipts"] = wn_commit.receipts(batch, result, received)
                if recovery:
                    requests[-1]["recovered_manifest_sha256"] = recovery
                if retry:
                    requests[-1]["retry_after"] = retry
                rows.extend(part)
            except (HTTPError, URLError, OSError, KeyError, TypeError, IndexError, ValueError) as exc:
                status = getattr(exc, "code", None)
                error = {"product": product, "points": [p["point_id"] for p in batch],
                         "reason": f"HTTP {status}" if status else type(exc).__name__}
                if product == "history":
                    error.update(requested_at=s.iso(requested), hours=hours)
                    if receipts:
                        error["wn3_requested"] = True
                    if retry:
                        error["retry_after"] = retry
                errors.append(error)
                throttled = status in (401, 403, 429)
    decision = clock()
    if receipts:
        wn_commit.finalize(requests, decision)
    if name == "forecasts":
        # Um lote pode cruzar a hora cheia. Não incluir previsões já vencidas.
        rows = [row for row in rows if row["valid_at"] > s.iso(decision)]
        if extra and panel != s.EXTRA:
            target = started.replace(minute=0, second=0, microsecond=0)
            selected = {s.iso(target + h * HOUR) for h in ENDS}
            additional = {s.iso(target + h * HOUR) for h in OPERATIONAL_ONLY}
            rows = keep_hours(rows, selected, operational_only=additional)
    return save(path, name, rows, requests, errors, decision, panel=panel)


def recovery_hours(root, clock=s.now):
    """Repor lacunas entre rodadas onde a retenção da rede permitir."""
    now = clock()
    for day in (now, now - 24*HOUR):
        for file in sorted((root / day.strftime("%Y/%m/%d")).glob("inmet-wis2-??.json"), reverse=True):
            manifest = verify(file)
            if manifest["errors"] or not manifest["records"]:
                continue
            # Se só a busca tardia teve sucesso, ela não deve deslocar para
            # trás o último horário da coleta regular e inflar a próxima janela.
            recent = [item["valid_at"] for item in manifest["requests"]
                      if item.get("records") and not item.get("recovery")]
            if not recent:
                continue
            last = datetime.fromisoformat(max(recent).replace("Z", "+00:00"))
            return min(26, max(3, int((now-last)/HOUR)+3))
    return 26


def history_hours(root, panel, clock=s.now):
    """Cobrir atrasos do agendador sem criar previsões retroativas."""
    now = clock()
    hour = now.replace(minute=0, second=0, microsecond=0)
    prefix = {s.POINTS: "hindcasts", s.STATIONS: "hindcasts-gauges", s.CEMADEN: "hindcasts-cemaden"}[panel]
    for day in (now, now-24*HOUR):
        for path in sorted((root/day.strftime("%Y/%m/%d")).glob(f"{prefix}-??.json"), reverse=True):
            m = verify(path)
            if not m["records"] or m["panel_sha256"] != s.digest(panel.read_bytes()):
                continue
            # As consultas de um painel podem atravessar a hora cheia. O
            # último bloco pode ter uma hora a mais que o primeiro, cuja
            # lacuna sumiria se usássemos o maior horário de todo o painel.
            latest = {}
            for row in read(path.with_suffix(".jsonl.gz")):
                point = row["point_id"]
                latest[point] = max(latest.get(point, ""), row["valid_at"])
            last = min(latest.values())
            end = datetime.fromisoformat(last.replace("Z", "+00:00"))
            return min(24, max(6, (hour-end)//HOUR-1))
    return 6


def extra_due(root, now):
    """Uma emissão complementar por 24 h, somente se couber o lote inteiro."""
    usage = []
    for day in (now, now-24*HOUR):
        directory = root / day.strftime("%Y/%m/%d")
        for path in directory.glob("forecasts-extra-??.json"):
            stamp = datetime.fromisoformat(json.loads(path.read_bytes())["decision_at"].replace("Z", "+00:00"))
            if now-stamp < 24*HOUR:
                return False
        path = directory / "quota.json"
        if path.exists():
            usage.extend(json.loads(path.read_bytes()))
    reserve = ((len(s.read_panel(s.EXTRA))+9)//10)*(COST["forecast"]+COST["history"])
    for seconds, limit in ((86400, BUDGET), (3600, 4700)):
        if reserve + sum(x["cost"] for x in usage if now.timestamp()-x["time"] < seconds) > limit:
            return False
    return True


def run_panel(root, hours=72, compact=True, pending_history=None, *, expanded=False, core=True):
    """O provedor de previsão tem uma fila. As observações independem da cota dele."""
    from . import ghcnh, ghcnh_fill, inmet_live, cemaden, recover
    failed, pending = [], []
    def record(task, operation, allow_empty=False):
        try:
            m = operation()
            print(task, m["records"], "registros,", m["points"], "locais,", dict(m["quality"]),
                  "erros", len(m["errors"]), flush=True)
            if m["errors"] or not (allow_empty or m["records"]):
                # Só adiar o diagnóstico quando o fluxo exigir a conferência
                # posterior. Na CLI avulsa um lote incompleto segue falhando.
                if pending_history is not None and recover.retriable(m):
                    pending.append(m)
                    print(task, "aguardando recuperação e conferência por ponto e hora", flush=True)
                else:
                    failed.append(task)
                for e in m["errors"][:4]:
                    print("  ", task, e.get("reason","ausente"), e.get("wmo_id", e.get("station_id","")), flush=True)
            return not any(e.get("reason") in ("HTTP 401","HTTP 403","HTTP 429","coleta interrompida")
                           for e in m["errors"])
        except Exception as e:
            failed.append(task)
            print(task, "falhou", type(e).__name__, flush=True)
            return False

    def weather():
        panels = (s.POINTS, s.STATIONS, s.CEMADEN) if core else ()
        for panel in panels:
            if not record("previsões " + panel.name, lambda: collect(root,"forecasts",hours,panel=panel)):
                return
        for panel in panels:
            if not record("WeatherNext histórico " + panel.name,
                          lambda: collect(root, "hindcasts", history_hours(root, panel), panel=panel)):
                return
        if expanded and extra_due(root, s.now()):
            if record("previsões complementares", lambda: collect(root,"forecasts",hours,panel=s.EXTRA)):
                record("WeatherNext histórico complementar", lambda: collect(root,"hindcasts",24,panel=s.EXTRA))

    def gauges():
        if record("Cemaden", lambda: cemaden.capture(root)) and expanded:
            record("Cemaden complementar", lambda: cemaden.capture(root, extra=True))

    def inmet():
        record("INMET por WIS2", lambda: inmet_live.capture(root, s.stations(), recovery_hours(root)))
        record("NOAA para lacunas", lambda: ghcnh_fill.capture(root, s.stations()), allow_empty=True)

    with ThreadPoolExecutor(max_workers=4) as pool:
        jobs = [pool.submit(weather), pool.submit(inmet), pool.submit(gauges)]
        record("Aeroportos", lambda: collect(root,"observations",8,compact=compact))
        record("GHCNh corredores", lambda: ghcnh.capture(root))
        for job in jobs:
            job.result()
    if pending_history is not None:
        atomic(pending_history, encode(pending))
    if failed:
        raise SystemExit("Produtos com lacunas ou falhas: " + ", ".join(sorted(failed)))


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("task", choices=["pilot", "network", "ghcnh", "observations", "forecasts", "hindcasts", "verify", "inmet"])
    cli.add_argument("--data", type=Path, default=Path("lab/data"))
    cli.add_argument("--pending-history", type=Path, help="pendências a conferir em lab.recover no mesmo fluxo")
    cli.add_argument("--compact", action="store_true", help="omitir texto e campos originais do METAR")
    cli.add_argument("--expanded", action="store_true", help="incluir os pluviômetros e o lote diário complementares")
    cli.add_argument("--skip-core", action="store_true", help="dispensar a rodada principal de previsões")
    cli.add_argument("--hours", type=int, choices=range(1, 169), metavar="1..168", default=72)
    cli.add_argument("--recent-days", type=int, help="restringir verificação aos últimos N dias UTC")
    cli.add_argument("--file", type=Path, help="CSV anual oficial de uma estação automática INMET")
    args = cli.parse_args()
    if args.task == "network":
        return run_panel(args.data, args.hours, compact=True, pending_history=args.pending_history,
                         expanded=args.expanded, core=not args.skip_core)
    if args.task == "verify":
        paths = list(args.data.glob("*/*/*/*-*.json"))
        if args.recent_days is not None:
            if args.recent_days < 1:
                cli.error("--recent-days deve ser positivo")
            earliest = (s.now()-timedelta(days=args.recent_days-1)).strftime("%Y/%m/%d")
            paths = [p for p in paths if "/".join(p.parts[-4:-1]) >= earliest]
        if not paths:
            cli.error("nenhum manifesto encontrado")
        for path in paths:
            verify(path)
        print(f"{len(paths)} manifestos validados")
        return
    if args.task == "inmet":
        from .inmet import ingest
        if args.file is None:
            cli.error("informe --file")
        print(ingest(args.file, args.data))
        return
    failed = False
    for name in (["observations", "ghcnh", "forecasts", "hindcasts"] if args.task == "pilot" else [args.task]):
        hours = {"observations": 8, "hindcasts": 6}.get(name, args.hours)
        if name == "ghcnh":
            from .ghcnh import capture
            m = capture(args.data)
        else:
            m = collect(args.data, name, hours, compact=args.compact)
        print(name, m["records"], "registros", m["points"], "locais", dict(m["quality"]), m["errors"], flush=True)
        failed |= bool(m["errors"]) or m["records"] == 0
        if name == "forecasts" and any(error["reason"] in ("HTTP 401", "HTTP 403", "HTTP 429")
                                       for error in m["errors"]):
            print("Consultas Open-Meteo suspensas até a próxima execução.", flush=True)
            break
    if failed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
