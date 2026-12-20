"""Extrato brasileiro de até 30 dias para o Tempo no Ponto, sem novas consultas."""
import argparse
from collections import Counter, defaultdict
from datetime import timedelta
import gzip
import json
from pathlib import Path

from . import coverage, sources as s, world
from .collect import HOUR, atomic, encode
from .inmet_live import LIMITS
from .science.archive import batches, numeric, read_batch, utc

FIELDS = {"temp": "temperature_c", "dew": "dew_point_c", "humid": "relative_humidity_pct",
          "wind": "wind_speed_kmh", "gust": "gust_kmh", "rain": "precipitation_mm"}
MAX_BYTES = 3_000_000


def series(values):
    """Hora Unix inicial seguida de amostras horárias. null preserva cada lacuna."""
    first = min(values)
    return [first, *(values.get(h) for h in range(first, max(values) + 1))]


def add(samples, station, hour, field, value):
    lo, hi = LIMITS[FIELDS[field]]
    if numeric(value, lo) is not None and value <= hi:
        samples[station][field][hour] = int(value) if int(value) == value else value


def gauges(root, now, samples):
    # Reusar as mesmas revisões, vetos e prioridade do SYNOP direto sobre o GHCNh.
    sites = coverage.panel()
    end = now.replace(minute=0, second=0, microsecond=0)
    readings = coverage.readings(root, sites, end, now, Counter())
    for key, rows in readings.items():
        site = sites[key]
        network = site["network"]
        code = site["inmet_id"] or site.get("wmo_id") or site["station_id"]
        # O cadastro atual do instrumento tem precedência sobre a posição antiga
        # do GHCNh. No Cemaden a altitude é a estimativa do terreno.
        location = (f'{site["name"]} ({code})', site["latitude"], site["longitude"], site["altitude_m"])
        for stamp, values in rows.items():
            hour = int(stamp.timestamp()) // 3600
            for field, name in FIELDS.items():
                if field != "rain" and network != "INMET":
                    continue
                origin = "INMET via NOAA/GHCNh" if field == "rain" and values.get("from_archive") else network
                # Chuva e rajada máxima cobrem a hora encerrada no boletim.
                t = hour - 1 if field in ("rain", "gust") else hour
                add(samples, (origin, *location), t, field, values.get(name))


def airports(root, now, samples):
    """METAR/SPECI na hora exata. Temperatura, orvalho e vento, sem inferir chuva."""
    end = int(now.timestamp()) // 3600
    latest = {}

    def record(known, icao, lat, lon, alt, seconds, **values):
        hour, extra = divmod(seconds, 3600)
        if extra or not end-720 < hour <= end or known > now:
            return
        if not icao or numeric(alt, -500) is None or alt > 6000:
            return
        for field, value in values.items():
            key = (icao, hour, field)
            if key not in latest or known >= latest[key][0]:
                latest[key] = known, ("NOAA/AWC", icao, lat, lon, alt), value

    # O extrato mundial já inclui medições separadas dos valores previstos do GFS.
    for i in range(61):
        window = world.window(now) - i*12*HOUR
        # O coletor de medições guarda somente os campos observados no Brasil.
        local = root.parent / "aeroportos" / window.strftime("%Y/%m/%d/%H.json")
        if local.is_file():
            batch = json.loads(local.read_bytes())
            known = utc(batch["metar"]["generated_at"])
            for icao, lat, lon, alt, seconds, temp, wind in batch["readings"]:
                if seconds <= known.timestamp():
                    record(known, icao, lat, lon, alt, seconds, temp=temp, wind=wind)
        path = root.parent / "world" / window.strftime("%Y/%m/%d/%H.json.gz")
        if not path.is_file():
            continue
        batch = world.load(path)
        known = utc(batch["metar"]["generated_at"])
        for icao, country, lat, lon, alt, seconds, temp, wind, *_ in batch["pairs"]:
            if country == "BR":
                record(known, icao, lat, lon, alt, seconds, temp=temp, wind=wind)

    # Nos aeródromos dos corredores o laboratório recolhe mais horas por rodada.
    points = {p["point_id"]: p for p in s.points() if p["station_id"]}
    counts = Counter()
    files, panels = batches(root, now - 720*HOUR, now + timedelta(microseconds=1), counts)
    for batch in files["observations"]:
        if panels[batch[2]["panel_sha256"]] != s.POINTS.name:
            continue
        for row in read_batch(batch, counts, keep_rejected_metar=True):
            p = points.get(row["point_id"])
            if row["source"] != "NOAA-AWC" or not p or row["station_id"] != p["station_id"]:
                continue
            t = utc(row["observed_at"])
            lat, lon, alt = row["station_lat"], row["station_lon"], row["station_altitude_m"]
            if (t != utc(row["valid_at"]) or t > utc(row["retrieved_at"]) or t.microsecond
                    or numeric(lat, -90) is None or lat > 90 or numeric(lon, -180) is None or lon > 180
                    or numeric(alt) is None or abs(p["altitude_m"] - alt) > 100 or s.distance(p, lat, lon) > 5):
                continue
            values = row["values"] if not row.get("qc") else {}
            record(batch[0], row["station_id"], lat, lon, alt, int(t.timestamp()),
                   temp=values.get("temperature_c"), wind=values.get("wind_speed_kmh"),
                   dew=values.get("dew_point_c"))

    for (_, hour, field), (_, station, value) in latest.items():
        add(samples, station, hour, field, value)


def report(root, now):
    samples = defaultdict(lambda: defaultdict(dict))
    gauges(root, now, samples)
    airports(root, now, samples)
    stations = [dict(network=network, station=name, lat=lat, lon=lon, elevation=alt,
                     series={key: series(values) for key, values in fields.items()})
                for (network, name, lat, lon, alt), fields in sorted(samples.items())]
    return dict(schema=1, generated_at=s.iso(now), stations=stations)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=Path("lab/data"))
    parser.add_argument("--output", type=Path, default=Path("lab/reports/point-observations.json"))
    args = parser.parse_args()
    result = report(args.data, s.now())
    payload = encode(result)
    size = len(gzip.compress(payload, compresslevel=6))
    if not 0 < len(result["stations"]) <= 600 or len(payload) > MAX_BYTES or size > 1_000_000:
        raise ValueError("extrato vazio ou grande demais para o aplicativo")
    atomic(args.output, payload)
    print(f'{len(result["stations"])} séries por estação e origem, {len(payload)} bytes ({size} com gzip)')


if __name__ == "__main__":
    main()
