"""Reprodução exclusivamente local das duas horas de chuva forte com o GOES-19."""
import argparse
import hashlib
from pathlib import Path

from . import goes_rain, nowcast, shadow, short_storm as model
from .collect import HOUR, atomic, encode
from .goes_check import FIRST, CUT
from .short_storm_reference import MARGIN, reference


def local_frames(folder, decision, digest):
    """O ensaio de dezembro preservou o catálogo da hora em que há três varreduras."""
    path = folder / decision.strftime("%Y%m%dT%H%M")

    def read(name, limit):
        with (path / name).open("rb") as stream:
            raw = stream.read(limit + 1)
        if len(raw) > limit:
            raise ValueError("Arquivo GOES acima do limite")
        digest.update(hashlib.sha256(raw).digest())
        return raw

    catalog = read("enterprise.xml", goes_rain.MAX_CATALOG)
    entries = goes_rain._catalog(catalog, goes_rain._enterprise_prefix(decision), decision)
    return goes_rain._read(entries, decision, shadow.SITES,
                           lambda key: read(Path(key).name, goes_rain.MAX_FILE))


def simulate(folder, start, digest):
    decision = start - MARGIN
    frames = local_frames(folder, decision, digest)
    meta = dict(goes=dict(status="received", ends=[t.isoformat() for t, _ in frames]),
                radar=dict(status="disabled"), glm=dict(status="unavailable"), blu=dict(rows={}))
    rows = {point: dict(goes=nowcast.projections(frames, point, (start,))[0])
            for point in shadow.SITES}
    return model.issue(meta, rows, decision)["rows"]


def replay(data, folder):
    digest = hashlib.sha256()
    windows = model.windows()
    cycles = 0
    # Manter as previsões independentes das medições e das versões do aplicativo.
    issued = {}
    start = FIRST
    while start + HOUR < CUT:
        issued[start] = simulate(folder, start, digest)
        cycles += 1
        start += HOUR
    obs, baseline = reference(data, FIRST, CUT)
    for start, rows in issued.items():
        for h in model.HOURS:
            end = start + h*HOUR
            if end >= CUT:
                continue
            for point, row in rows.items():
                measured = shadow.observation(obs, point, end)
                p6 = baseline.get((point, start, h))
                model.add(windows[str(h)], row[str(h)], measured,
                          previous=shadow.observation(obs, point, end-HOUR),
                          caminho=None if p6 is None else p6 >= .30)
    return dict(model=model.MODEL, status="retrospective", publish_allowed=False,
                first=FIRST.isoformat(), cutoff=CUT.isoformat(), cycles=cycles,
                product=goes_rain.PRODUCT, archive_sha256=digest.hexdigest(), hours=windows)


def table(result):
    lines = ["| Hora | Comparação | Pares | Acertos | Falsos | Perdas |",
             "|---|---|---:|---:|---:|---:|"]
    for h, entry in result["hours"].items():
        for name, label in (("caminho", "Caminho a 30%"), ("persistence", "Última taxa"),
                            ("without_motion", "Sem advecção")):
            group = entry["comparisons"].get(name)
            if group:
                def pair(k):
                    return f"{group['candidate'][k]} / {group['reference'][k]}"
                lines.append(f"| {h} | {label} | {group['pairs']} | {pair('hits')} | "
                             f"{pair('false')} | {pair('misses')} |")
    lines += ["", "| Hora | Medição na hora anterior | Pares | Fortes | Acertos | Falsos | Perdas |",
              "|---|---|---:|---:|---:|---:|---:|"]
    for h, entry in result["hours"].items():
        for key, label in (("wet", "≥ 0,2 mm"), ("below", "< 0,2 mm"), ("missing", "Ausente")):
            group = entry["by_previous_hour"][key]
            score = group["candidate"]
            lines.append(f"| {h} | {label} | {group['evaluated']} | {score['hits'] + score['misses']} "
                         f"| {score['hits']} | {score['false']} | {score['misses']} |")
    return "\n".join(lines)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--data", type=Path, required=True)
    cli.add_argument("--archive", type=Path, required=True)
    cli.add_argument("--output", type=Path)
    args = cli.parse_args()
    result = replay(args.data, args.archive)
    if args.output:
        atomic(args.output, encode(result))
    print(table(result))
