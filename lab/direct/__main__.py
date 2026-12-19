"""Comando manual. Por padrão apenas valida parâmetros, sem acessar a rede."""
import argparse
from pathlib import Path

from .. import sources
from ..collect import atomic, encode
from .adapter import BUCKET, PREFIX, GROUP, FIELDS, check_request, cycle, frequency, open_group, read_points


def main(args=None):
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--init", required=True, help="rodada, por exemplo 2025-01-01T00:00Z")
    cli.add_argument("--cell", action="append", required=True, help="ponto de lab/points.csv e prazo em horas, ex. SE1A:24")
    cli.add_argument("--field", choices=FIELDS, default=FIELDS[0])
    origin = cli.add_mutually_exclusive_group()
    origin.add_argument("--requester-pays", metavar="PROJETO", help="Autoriza cobrança no projeto Google Cloud")
    origin.add_argument("--local", type=Path, help="Pasta local de um Zarr de ensaio ou histórico")
    cli.add_argument("--spatial", action="store_true", help="Subtempos em cópia local do arquivo espacial")
    opt = cli.parse_args(args)
    if opt.spatial and not opt.local:
        cli.error("--spatial só pode ser usado com --local")
    points = {p["point_id"]: p for p in sources.points()}
    try:
        init = cycle(opt.init)
        cells = []
        for spec in opt.cell:
            site, h = spec.split(":")
            cells.append((points[site], int(h)))
        check_request(init, cells, sources.now(), spatial=opt.spatial)
    except (ValueError, KeyError) as exc:
        cli.error(f"Verifique a rodada e os pontos. {exc}")
    if not opt.local and not opt.requester_pays:
        print(f"Simulação sem rede. {len(cells)} seleção(ões), 64 membros, {opt.field}, {GROUP}.")
        print("O GCS cobra operações e transferência do projeto informado em --requester-pays.")
        return
    with open_group(project=opt.requester_pays, local=opt.local, spatial=opt.spatial) as ds:
        rows = read_points(ds, init, cells, opt.field, sources.now(), spatial=opt.spatial)
    retrieved = sources.now()
    check_request(init, cells, retrieved, spatial=opt.spatial)
    for row in rows:
        row["retrieved_at"] = sources.iso(retrieved)
    package = {"schema": 1, "kind": "hindcast", "eligible_for_prospective": False,
               "origin": "local-unverified" if opt.local else f"gs://{BUCKET}/{PREFIX}/{GROUP}",
               "attribution": None if opt.local else "Google DeepMind WeatherNext 3. Recorte e conversão para mm.",
               "license": None if opt.local else "https://creativecommons.org/licenses/by/4.0/",
               "rows": rows, "any_point": frequency([r["values"]["members_mm"] for r in rows])}
    data = encode(package)
    output = Path(__file__).resolve().parents[1] / "data" / "direct" / (sources.digest(data) + ".json")
    atomic(output, data)
    print(output)


if __name__ == "__main__":
    main()
