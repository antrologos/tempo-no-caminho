"""INMET, SYNOP horário do nó br-inmet via WIS2 (Met Office / NOAA).

https://registry.opendata.aws/wis2-global-cache/ permite uso sem restrições e
solicita atribuição à origem. A retenção anunciada é de 24 h. Horas anteriores
podem faltar. A consulta usa os objetos públicos canônicos, sem credenciais.
"""
from __future__ import annotations

from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta
from math import isfinite
import re
from threading import Event
from time import monotonic, sleep
from urllib.error import HTTPError

from . import sources as s
from .collect import read, save, verify

BASE = ("https://wis2globalcache.s3.us-east-1.amazonaws.com/data/br-inmet/"
        "data/core/weather/surface-based-observations/synop/")
LICENSE = ("INMET, estações automáticas SYNOP. WMO WIS2 Core, via Met Office e NOAA. "
           "Uso sem restrições, atribuição solicitada. https://registry.opendata.aws/wis2-global-cache/")
HOUR = timedelta(hours=1)
WORKERS = 6
RETRY = (1, 5, 15)
TRANSIENT = (500, 502, 503, 504)
RECOVERABLE = {"TimeoutError", "URLError", "OSError", *(f"HTTP {code}" for code in TRANSIENT)}
BUDGET_SECONDS = 540  # mais uma requisição em voo (timeout de 40 s)

# Nome ecCodes, descritor BUFR e unidade esperada. Os dois primeiros campos
# referem-se à hora que termina no boletim. Temperatura e umidade são pontuais.
MEASUREMENTS = {
    "totalPrecipitationOrTotalWaterEquivalent": ("013011", "kg m-2", "precipitation_mm", 60),
    "maximumWindGustSpeed": ("011041", "m/s", "gust_kmh", 60),
    "windSpeed": ("011002", "m/s", "wind_speed_kmh", 10),
    "airTemperature": ("012101", "K", "temperature_c", None),
    "dewpointTemperature": ("012103", "K", "dew_point_c", None),
    "relativeHumidity": ("013003", "%", "relative_humidity_pct", None),
}
LIMITS = {"precipitation_mm": (0, 500), "gust_kmh": (0, 450), "wind_speed_kmh": (0, 450),
          "temperature_c": (-60, 60), "dew_point_c": (-85, 55), "relative_humidity_pct": (0, 100)}


def _station(point):
    code = str(point["wmo_id"])
    if not re.fullmatch(r"[0-9]{5}", code):
        raise ValueError("estação sem código WMO de cinco dígitos")
    return code


def _utc(t):
    if t.utcoffset() is None:
        raise ValueError("horário sem fuso")
    return t.astimezone(s.UTC)


def url(point, end):
    end = _utc(end)
    if end != end.replace(minute=0, second=0, microsecond=0):
        raise ValueError("fim de intervalo fora da hora cheia")
    return f"{BASE}WIGOS_0-20000-0-{_station(point)}_{end:%Y%m%dT%H0000}.bufr4"


def _observations(ec, msg):
    values = {m[2]: None for m in MEASUREMENTS.values()}
    period = None
    it = ec.codes_bufr_keys_iterator_new(msg)
    try:
        while ec.codes_bufr_keys_iterator_next(it):
            key = ec.codes_bufr_keys_iterator_get_name(it)
            name = key.rsplit("#", 1)[-1]
            if name == "timePeriod":
                # 004024 em horas ou 004025 em minutos antes da observação.
                unit = ec.codes_get(msg, key + "->units")
                multiplier = {"h": 60, "min": 1}.get(unit)
                period = None if not multiplier or ec.codes_is_missing(msg, key) else -multiplier * ec.codes_get(msg, key)
            elif name in MEASUREMENTS:
                code, unit, target, duration = MEASUREMENTS[name]
                # A mesma variável também aparece em estatísticas posteriores.
                if name != "maximumWindGustSpeed" and not key.startswith("#1#"):
                    continue
                if duration is not None and period != duration:
                    continue
                if ec.codes_get(msg, key + "->code") != code or ec.codes_get(msg, key + "->units") != unit:
                    raise ValueError("unidade ou descritor BUFR inesperado")
                if ec.codes_is_missing(msg, key):
                    continue
                raw = ec.codes_get(msg, key)
                # 1 kg de água por m² equivale a 1 mm. Traços e erros nunca viram zero.
                v = raw - 273.15 if unit == "K" else raw * 3.6 if unit == "m/s" else raw
                lo, hi = LIMITS[target]
                if isfinite(v) and lo <= v <= hi:
                    values[target] = round(v, 3)
    finally:
        ec.codes_bufr_keys_iterator_delete(it)
    return values


def parse(payload, point, end, received):
    """Decodifica um boletim da estação e hora requisitadas. Sem estimar lacunas."""
    import eccodes as ec

    end = _utc(end)
    if end > _utc(received) or end != end.replace(minute=0, second=0, microsecond=0):
        raise ValueError("observação futura ou fora da hora cheia")
    if (not 48 <= len(payload) <= 16384 or payload[:4] != b"BUFR" or payload[7] != 4
            or int.from_bytes(payload[4:7], "big") != len(payload) or payload[-4:] != b"7777"):
        raise ValueError("boletim BUFR4 inválido")
    msg = ec.codes_new_from_message(payload)
    try:
        def get(key):
            return ec.codes_get(msg, key)

        # Centro WMO 43, Brasília. O nome externo usa o código WMO legado.
        if get("bufrHeaderCentre") != 43:
            raise ValueError("centro de origem BUFR divergente")
        if (get("numberOfSubsets") != 1 or not get("observedData") or get("dataCategory") != 0
                or list(ec.codes_get_array(msg, "unexpandedDescriptors")) != [301150, 307091]):
            raise ValueError("modelo de estação automática não reconhecido")
        ec.codes_set(msg, "unpack", 1)
        wmo = f'{get("blockNumber"):02d}{get("stationNumber"):03d}'
        wigos_keys = ("wigosIdentifierSeries", "wigosIssuerOfIdentifier",
                      "wigosIssueNumber", "wigosLocalIdentifierCharacter")
        wigos = None if any(ec.codes_is_missing(msg, k) for k in wigos_keys) else "-".join(
            str(get(k)).strip() for k in wigos_keys)
        if point.get("wigos_id") and point["wigos_id"] != wigos:
            raise ValueError("identificador WIGOS divergente")
        dt = datetime(*(get(k) for k in ("year", "month", "day", "hour", "minute")), tzinfo=s.UTC)
        if wmo != _station(point) or dt != end:
            raise ValueError("código WMO ou horário divergente")
        lat, lon = (round(get(k), 6) for k in ("latitude", "longitude"))
        alt = get("heightOfStationGroundAboveMeanSeaLevel")
        if not (-90 <= lat <= 90 and -180 <= lon <= 180 and -500 <= alt <= 9000):
            raise ValueError("posição ou altitude inválida")
        row = s.station_record(point, "INMET", point.get("inmet_id") or wmo, lat, lon, alt, dt, received)
        if row["distance_km"] > 5 or abs(row["elevation_delta_m"]) > 100:
            raise ValueError("estação fora da tolerância espacial")
        values = _observations(ec, msg)
        flags = {k: get(k) for k in ("qualityInformationAwsData", "internalMeasurementStatusInformationAws")
                 if ec.codes_is_defined(msg, k) and not ec.codes_is_missing(msg, k)}
        count = sum(v is not None for v in values.values())
        quality = "ok" if count == len(values) else "partial" if count else "missing"
        if any(flags.values()):
            # Flags ainda não interpretadas ficam fora da verificação.
            values = {key: None for key in values}
            quality = "missing"
        return {**row, "wmo_id": wmo, "model": "automatic", "dataset": "urn:wmo:md:br-inmet:synop",
                "wigos_id": wigos, "distribution": "WIS2", "data_policy": "core",
                "bufr_edition": 4, "bufr_update_sequence": get("updateSequenceNumber"),
                "bufr_centre": get("bufrHeaderCentre"), "bufr_wmo_table": get("masterTablesVersionNumber"),
                "station_name": get("stationOrSiteName").strip(), "values": values,
                "interval_start": s.iso(dt - HOUR), "duration_minutes": 60, "wind_average_minutes": 10,
                "quality": quality, "quality_flags": flags}
    finally:
        ec.codes_release(msg)


def _retrieve(fetch, link, pause, stopped, deadline):
    """Não repetir proibição de acesso, cota ou boletim ausente."""
    for attempt in range(1, len(RETRY) + 2):
        if monotonic() >= deadline:
            raise TimeoutError("limite da coleta")
        try:
            return fetch(link), attempt
        except HTTPError as exc:
            if exc.code in (401, 403, 429):
                stopped.set()
            if exc.code not in TRANSIENT or attempt > len(RETRY) or stopped.is_set():
                raise
            exc.close()
        except OSError:
            if attempt > len(RETRY) or stopped.is_set():
                raise
        if monotonic() + RETRY[attempt - 1] >= deadline:
            raise TimeoutError("limite da coleta")
        pause(RETRY[attempt - 1])
        if stopped.is_set():
            raise OSError("coleta suspensa")


def _jobs(root, pts, hours, last, started):
    """Trocar revisitas redundantes por lacunas sem aumentar o número de consultas."""
    regular = [(point, last - i * HOUR) for i in range(hours) for point in pts]
    if not 2 < hours < 24:
        return regular
    panel = s.digest(s.STATIONS.read_bytes())
    # Retenção anunciada de 24 h. Alguns arquivos ainda existem nos dois
    # dias UTC anteriores. Só tentar horários antigos com vagas de revisita.
    first = (started - 48 * HOUR).replace(hour=0, minute=0, second=0, microsecond=0)
    seen, tried, latest = {}, {}, {}
    attempts, received = Counter(), Counter()
    blocked = set()
    for day in (first, first + 24 * HOUR, started):
        for path in sorted((root / day.strftime("%Y/%m/%d")).glob("inmet-wis2-??.json")):
            info = verify(path)
            at = info["decision_at"]
            if info["panel_sha256"] != panel or info["data_type"] != "inmet" or at > s.iso(started):
                continue
            for error in info["errors"]:
                if error.get("wmo_id") and error["reason"] not in RECOVERABLE:
                    blocked.add((error["wmo_id"], error["valid_at"]))
            for req in info["requests"]:
                key = req["wmo_id"], req["valid_at"]
                tried[key] = at
                attempts[key] += 1
                latest[key[0]] = max(latest.get(key[0], ""), key[1])
            for row in read(path.with_suffix(".jsonl.gz")):
                key = row["wmo_id"], row["valid_at"]
                seen[key] = row
                received[key] += 1
    if not tried:
        return regular
    earliest = min(stamp for _, stamp in tried)
    before = s.iso(started - 4 * HOUR)
    history = earliest <= s.iso(last - 24 * HOUR)
    gaps = {}
    for point in pts:
        code = _station(point)
        candidates = []
        for i in range(hours, (last - first)//HOUR + 1):
            end = last - i * HOUR
            key = code, s.iso(end)
            if key in blocked or tried.get(key, "") > before:
                continue
            row = seen.get(key)
            if not row:
                # Priorizar interrupções inclusive quando o arquivo nem chegou
                # a ser solicitado. Não insistir em 404 após a retenção nominal.
                if key in tried and (started - end >= 24 * HOUR or attempts[key] >= 2):
                    continue
                # Antes da implantação, aguardar um dia de histórico local.
                if key[1] < earliest and not history:
                    continue
                priority = 0 if key[1] >= earliest else 1
            elif (started - end < 24 * HOUR and received[key] < 2 and row["quality"] in {"missing", "partial"}
                  and row["values"].get("precipitation_mm") is None
                  and not any(row.get("quality_flags", {}).values())):
                priority = 2
            else:
                continue
            candidates.append((priority, -i if priority == 2 else i, end))
        gaps[code] = sorted(candidates, reverse=True)
    jobs, recovery = [], []
    # Ceder primeiro as revisitas mais antigas. As consultas preservadas
    # voltam à ordem original antes de enviar qualquer busca tardia.
    for point, end in reversed(regular):
        code, stamp = _station(point), s.iso(end)
        prior = seen.get((code, stamp))
        # Duas horas recentes, a última coletada e a primeira revisão de
        # boletins incompletos ficam protegidas, inclusive depois de atrasos.
        if (gaps[code] and end <= last - 2 * HOUR and stamp < latest.get(code, "")
                and prior and not any(prior.get("quality_flags", {}).values())
                and (prior["quality"] == "ok" or (
                    prior["quality"] in {"missing", "partial"} and received[code, stamp] >= 2))):
            recovery.append((point, gaps[code].pop()[2]))
        else:
            jobs.append((point, end))
    jobs.reverse()
    return jobs + recovery


def capture(root, pts, hours=8, *, fetch=s.download, clock=s.now, pause=sleep):
    """Uma execução por hora UTC. Baixa em lotes pequenos e decodifica em série."""
    import eccodes as ec

    if not pts or not isinstance(hours, int) or not 1 <= hours <= 72:
        raise ValueError("painel vazio ou janela fora de 1 a 72 horas")
    if len({_station(p) for p in pts}) != len(pts):
        raise ValueError("estações WMO repetidas")
    deadline = monotonic() + BUDGET_SECONDS
    started = _utc(clock())
    path = root / started.strftime("%Y/%m/%d/inmet-wis2-%H.json")
    if path.exists():
        return verify(path)
    # A publicação costuma levar cerca de 20 minutos. Sobrepor as últimas
    # horas na próxima execução permite recuperar atrasos e acompanhar revisões.
    last = (started - timedelta(minutes=25)).replace(minute=0, second=0, microsecond=0)
    jobs = _jobs(root, pts, hours, last, started)
    rows, requests, errors = [], [], []
    stopped = Event()
    with ThreadPoolExecutor(max_workers=WORKERS) as pool:
        for k in range(0, len(jobs), WORKERS):
            if monotonic() >= deadline:
                errors.append({"reason": "limite da coleta", "pending": len(jobs) - k})
                break
            group = jobs[k:k + WORKERS]
            transient = 0
            batch = [(point, end, pool.submit(_retrieve, fetch, url(point, end), pause, stopped, deadline))
                     for point, end in group]
            for point, end, task in batch:
                req = {"url": url(point, end), "wmo_id": _station(point), "valid_at": s.iso(end)}
                if end <= last - hours * HOUR:
                    req["recovery"] = True
                try:
                    (payload, sha, received), attempts = task.result()
                    if attempts > 1:
                        req["attempts"] = attempts
                    row = parse(payload, point, end, received)
                    rows.append(row)
                    requests.append({**req, "sha256": sha, "retrieved_at": s.iso(received), "records": 1})
                except HTTPError as exc:
                    exc.close()
                    if exc.code == 404:
                        requests.append({**req, "status": 404, "records": 0})
                    else:
                        errors.append({**req, "reason": f"HTTP {exc.code}"})
                        transient += exc.code in TRANSIENT
                except (OSError, ValueError, KeyError, TypeError, OverflowError, ec.CodesInternalError) as exc:
                    transient += isinstance(exc, OSError)
                    errors.append({**req, "reason": str(exc) if type(exc) is ValueError else type(exc).__name__})
            # A indisponibilidade persistente de todo o lote suspende a coleta.
            if stopped.is_set() or transient == len(batch):
                break
    return save(path, "inmet", rows, requests, errors, clock(), panel=s.STATIONS, license_text=LICENSE)
