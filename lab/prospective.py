"""Ensaio local e privado de chuva horária. Não integrar à publicação do laboratório."""
import argparse
from collections import Counter
from datetime import date, timedelta
import json
import os
from pathlib import Path
import stat
from urllib.parse import urlencode

from . import coverage, sources as s
from .collect import BUDGET, COST, HOUR, encode
from .science.archive import numeric, utc

PRIVATE = Path.home() / ".tempo-no-caminho-piloto"
REGIONS = ("Norte", "Nordeste", "Centro-Oeste", "Sudeste", "Sul")
LEVELS = (10, 25, 50, 75, 90)
FIELDS = ("precipitation", *(f"precipitation_p{p}" for p in LEVELS))
PILOT_COST = COST["history"] + COST["forecast"]
NOTICE = (
    "INMET. Open-Meteo (https://open-meteo.com/), horários alinhados e erros agregados. "
    "Dados históricos sob CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). "
    "Google DeepMind WeatherNext 3 via Open-Meteo. © 2024-6 Google LLC, whose machine learning "
    "models were used to create the experimental data made available under the following licence terms "
    "https://storage.googleapis.com/weathernext-public/terms-of-use.pdf. This data is intended "
    "for experimental modelling only and is not intended, validated, or approved for real world use."
)


def directory(root, day=None):
    path = PRIVATE.resolve()
    if (PRIVATE.is_symlink() or path.is_relative_to(Path(__file__).resolve().parents[1])
            or path.is_relative_to(root.resolve()) or any((d / ".git").exists() for d in (path, *path.parents))):
        raise ValueError("diretório privado deve ficar fora do repositório e do acervo")
    if day is not None and date.fromisoformat(day).isoformat() != day:
        raise ValueError("data inválida")
    for folder in ((path, path/day) if day else (path,)):
        folder.mkdir(mode=0o700, exist_ok=True)
        info = folder.lstat()
        if (not stat.S_ISDIR(info.st_mode) or info.st_uid != os.getuid()
                or stat.S_IMODE(info.st_mode) != 0o700):
            raise PermissionError("diretório do piloto precisa pertencer ao usuário com modo 0700")
    return path/day if day else path


def create(path, record):
    with os.fdopen(os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY | os.O_NOFOLLOW, 0o600), "wb") as f:
        f.write(encode(record))
        f.flush()
        os.fsync(f.fileno())


def load(path):
    info = path.lstat()
    if (not stat.S_ISREG(info.st_mode) or info.st_uid != os.getuid()
            or stat.S_IMODE(info.st_mode) != 0o600 or info.st_nlink != 1):
        raise PermissionError("arquivo privado inválido")
    return json.loads(path.read_bytes())


def check_budget(root, now):
    # O diário público é somente para leitura. Deixar espaço para uma rodada inteira.
    history = []
    for day in (now, now-24*HOUR):
        history.extend(json.loads((root / day.strftime("%Y/%m/%d/quota.json")).read_bytes()))
    if (not history or any(numeric(r["cost"], 0) is None or numeric(r["time"], 0) is None
                           or r["time"] > now.timestamp() for r in history)
            or max(r["time"] for r in history) < (now-6*HOUR).timestamp()):
        raise ValueError("diário de consumo ausente, inválido ou desatualizado")
    batches = sum((len(s.read_panel(p))+9)//10 for p in (s.POINTS, s.STATIONS, s.CEMADEN))
    reserve = batches * sum(COST[k] for k in ("forecast", "ensemble", "history"))
    for seconds, limit in ((60, 500), (3600, 4700), (86400, BUDGET-reserve)):
        used = sum(r["cost"] for r in history if now.timestamp()-r["time"] < seconds)
        if used + PILOT_COST > limit:
            raise RuntimeError("cota insuficiente para o piloto e a rodada normal")
    return {"reserved_at": s.iso(now), "used_24h": used, "reserve": reserve, "cost": PILOT_COST}


def rain(values):
    mm = numeric(values.get("precipitation_mm"), 0)
    if mm is not None and mm <= 500 and not values.get("from_archive") and not values.get("gap"):
        return mm


def select(root, now):
    sites = coverage.panel()
    data = coverage.readings(root, sites, now, now, Counter())
    scores = Counter()
    for pid, series in data.items():
        if sites[pid]["network"] == "INMET":
            scores[pid] = sum(now-24*HOUR < t <= now and rain(v) is not None for t, v in series.items())
    points = []
    for region in REGIONS:
        options = [pid for pid, n in scores.items() if n and sites[pid]["region"] == region]
        if options:
            points.append(sites[min(options, key=lambda pid: (-scores[pid], pid))])
    if not points:
        raise ValueError("sem chuva horária válida de estação INMET nas últimas 24 horas")
    return points


def request(points, model, ends):
    fields = FIELDS if model == s.WN3 else FIELDS[:1]
    url = s.ENSEMBLE if model == s.WN3 else s.OM
    params = {k: ",".join(str(p[k]) for p in points) for k in ("latitude", "longitude")}
    params.update(models=model, hourly=",".join(fields), timezone="GMT", timeformat="unixtime",
                  start_date=ends[0].date(), end_date=ends[-1].date())
    result, digest, at = s.get(url + "?" + urlencode(params, safe=","))
    items = result if isinstance(result, list) else [result]
    if len(items) != len(points):
        raise ValueError("número incorreto de locais")
    first = ends[0].replace(hour=0)
    n = 24 * ((ends[-1].date()-first.date()).days + 1)
    hours = [int((first + j*HOUR).timestamp()) for j in range(n)]
    series = {}
    for i, (point, item) in enumerate(zip(points, items)):
        lat, lon = numeric(item["latitude"]), numeric(item["longitude"])
        if (lat is None or lon is None or abs(lat) > 90 or abs(lon) > 180
                or s.distance(point, lat, lon) > (25 if model == s.WN3 else 60)
                or item.get("location_id", i) != i or item["utc_offset_seconds"] != 0):
            raise ValueError("célula ou fuso incompatível")
        h, units = item["hourly"], item["hourly_units"]
        if (units["time"] != "unixtime" or h["time"] != hours
                or any(units.get(k) != "mm" or not isinstance(h.get(k), list)
                       or len(h[k]) != n for k in fields)):
            raise ValueError("horas ou unidades incompatíveis")
        for j, end in enumerate(ends, ends[0].hour):
            values = [numeric(h[key][j], 0) for key in fields]
            if None not in values and values[1:] == sorted(values[1:]):
                series[point["point_id"], end] = values
    return series, at, digest


def reserve(root, path, start, day):
    """Uma tentativa em 24 h, inclusive entre rodadas em pastas distintas."""
    import fcntl
    base = directory(root)
    lock = os.open(base, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        fcntl.flock(lock, fcntl.LOCK_EX)
        if day and day != start.date().isoformat():
            raise ValueError("a data deve ser a de hoje em UTC")
        entries = [base, *base.glob("????-??-??")]
        for folder in entries:
            if folder.is_symlink():
                raise PermissionError("pasta de reserva inválida")
            attempt = folder / "reservation.json"
            if attempt.exists() and start - utc(load(attempt)["reserved_at"]) <= 24*HOUR:
                raise RuntimeError("já houve uma tentativa nas últimas 24 horas")
        reservation = check_budget(root, start)
        create(path / "reservation.json", reservation)
        return reservation
    finally:
        os.close(lock)


def freeze(root, day=None):
    path = directory(root, day)
    if (path / "reservation.json").exists():
        raise FileExistsError("tentativa já registrada")
    points = select(root, s.now())
    start = s.now()
    reservation = reserve(root, path, start, day)
    # Não incluir a hora em andamento. A chuva do provedor é rotulada pelo fim.
    ends = [start.replace(minute=0, second=0) + i*HOUR for i in range(2, 26)]
    wn, first, sha_wn = request(points, s.WN3, ends)
    bm, second, sha_bm = request(points, "best_match", ends)
    if not start <= first <= second <= first + timedelta(minutes=5):
        raise ValueError("horários de consulta incompatíveis")
    rows = [{"id": pid, "end": s.iso(t), "wn": wn[pid, t], "best": bm[pid, t][0]}
            for pid, t in sorted(wn.keys() & bm.keys()) if t-HOUR > second]
    if not rows:
        raise ValueError("nenhum par futuro completo")
    record = {"notice": NOTICE, "panel": s.digest(s.STATIONS.read_bytes()), "rows": rows,
              "wn": [s.WN3, s.iso(first), sha_wn], "best": ["best_match", s.iso(second), sha_bm]}
    create(path / "forecast.json", record)
    # Só contam alvos cujo início é posterior à gravação durável dos dois modelos.
    sealed = s.now()
    if sealed < second:
        raise ValueError("relógio incoerente")
    create(path / "seal.json", {"sha256": s.digest(encode(record)), "at": s.iso(sealed)})
    return {"stations": len(points), "expected": 24*len(points),
            "pairs": sum(utc(row["end"])-HOUR > sealed for row in rows),
            "budget": reservation, "notice": NOTICE}


def sealed_forecasts(root, now, day=None):
    """Ler somente o piloto original, antes de consultar as medições."""
    path = directory(root, day)
    seal, record = load(path / "seal.json"), load(path / "forecast.json")
    sealed = utc(seal["at"])
    first, second = utc(record["wn"][1]), utc(record["best"][1])
    if (s.digest(encode(record)) != seal["sha256"] or record["panel"] != s.digest(s.STATIONS.read_bytes())
            or record["wn"][0] != s.WN3 or record["best"][0] != "best_match"
            or not first <= second <= sealed <= now or second-first > timedelta(minutes=5)):
        raise ValueError("captura ou identificação das estações inconsistente")
    sites = {p["point_id"]: p for p in s.stations()}
    points, seen = {}, set()
    rows = []
    for row in record["rows"]:
        pid, end = row["id"], utc(row["end"])
        region = sites[pid]["region"]
        wn = row["wn"]
        if ((pid, end) in seen or end.minute or end.second or end.microsecond
                or end > first + 25*HOUR or end-HOUR <= second
                or region not in REGIONS or points.setdefault(region, pid) != pid
                or len(wn) != 1 + len(LEVELS)
                or any(numeric(mm, 0) is None for mm in (*wn, row["best"]))
                or wn[1:] != sorted(wn[1:])):
            raise ValueError("linha de previsão inválida ou repetida")
        seen.add((pid, end))
        if sealed < end-HOUR:
            rows.append(row)
    return rows, first, sealed


def report(root, day=None):
    now = s.now()
    rows, _, _ = sealed_forecasts(root, now, day)
    eligible = [r for r in rows if utc(r["end"]) <= now-HOUR]
    out = {"notice": NOTICE, "pending": len(rows)-len(eligible), "paired": 0, "missing_inmet": 0}
    if not eligible:
        return out
    sites = coverage.panel()
    data = coverage.readings(root, sites, max(utc(r["end"]) for r in eligible), now, Counter())
    losses = Counter()
    regions = set()
    for row in eligible:
        pid = row["id"]
        y = rain(data.get(pid, {}).get(utc(row["end"]), {}))
        if y is None:
            out["missing_inmet"] += 1
            continue
        regions.add(sites[pid]["region"])
        out["paired"] += 1
        mean, *qs = row["wn"]
        losses["mae_wn3_mean_mm"] += abs(y-mean)
        losses["mae_best_match_mm"] += abs(y-row["best"])
        losses["coverage_p10_p90"] += qs[0] <= y <= qs[-1]
        for p, q in zip(LEVELS, qs):
            losses[f"pinball_p{p}_mm"] += (p/100-(y < q))*(y-q)
    out["regions"] = len(regions)
    if out["paired"] >= 2:
        out["metrics"] = {k: round(v/out["paired"], 6) for k, v in losses.items()}
    return out


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action", choices=("freeze", "report"))
    cli.add_argument("--data", required=True, type=Path)
    cli.add_argument("--round", help="Rodada privada AAAA-MM-DD, em UTC. Sem a opção, usa o piloto inicial.")
    args = cli.parse_args()
    try:
        print(json.dumps((freeze if args.action == "freeze" else report)(args.data, args.round), ensure_ascii=False, indent=2))
    except (ValueError, RuntimeError, OSError, KeyError, TypeError) as exc:
        cli.exit(1, f"Piloto interrompido ({type(exc).__name__}). Confira o acervo, a cota e a pasta privada.\n")
