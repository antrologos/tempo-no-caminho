"""Medições brasileiras para o Tempo no Ponto, sem pedir previsões."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from . import cemaden, collect, ghcnh_fill, inmet_live, sources as s, world, world_metar
from .science.archive import utc


def metar_hours(root, now):
    """Cobrir o atraso desde o último lote válido na mesma consulta ao AWC."""
    panel = s.digest(s.POINTS.read_bytes())
    for day in (now, now - 24 * collect.HOUR):
        folder = root / day.strftime("%Y/%m/%d")
        files = [*folder.glob("observations-??.json"), *folder.glob("observations-recovered-??.json")]
        for path in sorted(files, key=lambda p: p.stem[-2:], reverse=True):
            batch = collect.verify(path)
            if (batch["data_type"] != "observations" or batch["panel_sha256"] != panel
                    or batch["errors"] or not batch["records"]):
                continue
            last = utc(batch["decision_at"])
            if last <= now:
                # 16 aeroportos × 12 h × 2 boletins/h = 384. Com SPECI,
                # awc_records continua recusando respostas de 400 ou mais.
                return min(12, max(8, (now - last) // collect.HOUR + 1))
    return 8


def airports(root):
    """Preservar a cobertura brasileira do antigo painel mundial sem consultar o GFS."""
    start = world.window(s.now())
    path = root.parent / "aeroportos" / start.strftime("%Y/%m/%d/%H.json")
    if path.exists():
        return
    stations, readings, meta = world_metar.snapshot()
    now = utc(meta["generated_at"])
    if world.window(now) != start or abs(now - s.now()) > collect.HOUR / 4:
        raise ValueError("horário do boletim NOAA incompatível")
    samples = []
    for code, (stamp, temp, wind, _) in sorted(readings.items()):
        lat, lon, alt, country = stations[code]
        if (country == "BR" and not stamp % 3600 and 0 <= now.timestamp() - stamp < 3600
                and (temp is not None or wind is not None)):
            samples.append([code, lat, lon, alt, stamp, temp, wind])
    if not samples:
        raise ValueError("nenhuma leitura horária no Brasil")
    collect.atomic(path, collect.encode(dict(metar=meta, readings=samples)))


def capture(root):
    def task(name, fn, *args, **kwargs):
        try:
            result = fn(*args, **kwargs)
        except Exception as exc:
            print(f"::warning::{name} indisponível ({type(exc).__name__})")
            return False
        if result and result["errors"]:
            print(f"::warning::{name} com {len(result['errors'])} falhas parciais")
            return not any(e.get("reason") in ("HTTP 401", "HTTP 403", "HTTP 429", "coleta interrompida")
                           for e in result["errors"])
        return True

    def gauges():
        if task("Cemaden", cemaden.capture, root):
            task("Cemaden complementar", cemaden.capture, root, extra=True)

    def automatic():
        points = s.stations()
        task("INMET", inmet_live.capture, root, points, collect.recovery_hours(root))
        task("NOAA/GHCNh", ghcnh_fill.capture, root, points)

    with ThreadPoolExecutor(max_workers=2) as pool:
        jobs = [pool.submit(fn) for fn in (gauges, automatic)]
        task("METAR", lambda: collect.collect(root, "observations", metar_hours(root, s.now()), compact=True))
        task("METAR Brasil", airports, root)
        for job in jobs:
            job.result()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, required=True)
    capture(parser.parse_args().data)
