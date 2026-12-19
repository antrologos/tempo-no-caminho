"""Catálogo e observações privadas do ZIP anual ou CSV de estação do INMET.

python3 -m lab.inmet_archive --download --points lab/stations.csv
python3 -m lab.inmet_archive --file /caminho/2025.zip --year 2025 --catalog-only

Sem --year, o download tenta o ano UTC atual e o anterior se indisponível.
Só use arquivos com acesso autorizado. Não redistribui nem extrai os originais.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
from pathlib import Path, PurePosixPath
import stat
from tempfile import TemporaryDirectory
from urllib.error import HTTPError
from urllib.request import Request, urlopen
import zipfile

from . import collect, inmet, sources as s

BASE = "https://portal.inmet.gov.br/uploads/dadoshistoricos/"
MAX_ZIP = 350_000_000
MAX_TOTAL = 1_500_000_000
MAX_FILES = 1500


def download(target, year=None):
    now = s.now().year
    if year is not None and not 2000 <= year <= now:
        raise ValueError("ano fora do período do INMET")
    failures = []
    for candidate in ([year] if year else [now, now - 1]):
        for prefix in ("", "Ano-"):
            url = f"{BASE}{prefix}{candidate}.zip"
            req = Request(url, headers={"User-Agent": "TempoNoCaminho/1.0"})
            try:
                with urlopen(req, timeout=90) as response:
                    if not response.geturl().startswith(BASE) or response.status != 200:
                        raise ValueError("resposta inesperada do portal INMET")
                    with target.open("wb") as output:
                        while block := response.read(1024 * 1024):
                            if output.tell() + len(block) > MAX_ZIP:
                                raise ValueError("ZIP grande demais")
                            output.write(block)
            except HTTPError as exc:
                if exc.code not in (404, 410, 502, 503, 504):
                    raise
                failures.append(f"{url} HTTP {exc.code}")
                continue
            if not zipfile.is_zipfile(target):
                raise ValueError("o portal não forneceu um ZIP")
            return candidate, url
    raise RuntimeError("Não foi possível baixar o pacote INMET. " + " / ".join(failures))


def _members(archive):
    """Verifica todo o diretório antes de abrir o primeiro CSV. Nunca extrai."""
    files = []
    seen = set()
    total = 0
    if len(archive.infolist()) > MAX_FILES:
        raise ValueError("excesso de entradas no ZIP")
    for item in archive.infolist():
        path = PurePosixPath(item.filename)
        mode = stat.S_IFMT(item.external_attr >> 16)
        key = str(path).casefold()
        if (not path.parts or path.is_absolute() or ".." in path.parts or "\\" in item.filename
                or ":" in item.filename or item.filename != item.orig_filename
                or mode not in (0, stat.S_IFDIR if item.is_dir() else stat.S_IFREG)
                or item.flag_bits & 1 or key in seen):
            raise ValueError("caminho, tipo ou duplicata insegura no ZIP")
        seen.add(key)
        total += item.file_size
        if (total > MAX_TOTAL or item.file_size > inmet.MAX_CSV
                or item.file_size > max(1, item.compress_size) * 250
                or item.compress_type not in (zipfile.ZIP_STORED, zipfile.ZIP_DEFLATED)):
            raise ValueError("tamanho ou compressão insegura no ZIP")
        if not item.is_dir() and path.suffix.lower() == ".csv":
            files.append(item)
    if not files:
        raise ValueError("ZIP sem arquivos CSV")
    return files


def payloads(path):
    if path.suffix.lower() == ".csv":
        with path.open("rb") as src:
            yield 1, src.read(inmet.MAX_CSV + 1)
        return
    with zipfile.ZipFile(path) as archive:
        for index, item in enumerate(_members(archive), 1):
            with archive.open(item) as src:
                payload = src.read(inmet.MAX_CSV + 1)
            if len(payload) != item.file_size:
                raise ValueError("tamanho do CSV divergente")
            yield index, payload


def _station(payload, points, received, year, catalog_only):
    meta, fields, lines = inmet.header(payload)
    try:
        point = inmet.match(meta, points)
    except ValueError as exc:
        meta["unmatched"] = str(exc)
        point = None
    if point:
        meta["point_id"] = point["point_id"]
    hours = []
    rain = []
    rows = []
    for dt, values in inmet.hourly(fields, lines, received, year):
        hours.append(dt)
        if values["precipitation_mm"] is not None:
            rain.append(dt)
        if point and not catalog_only:
            rows.append(inmet.observation(meta, point, dt, values, received))
    span = int((max(hours) - min(hours)).total_seconds() / 3600) + 1
    return {**meta, "sha256": s.digest(payload), "hours": len(hours),
            "first_utc": s.iso(min(hours)), "last_utc": s.iso(max(hours)),
            "rain_hours": len(rain), "gaps": span - len(hours),
            "rain_coverage": round(len(rain) / span, 5),
            "first_rain_utc": s.iso(min(rain)) if rain else None,
            "last_rain_utc": s.iso(max(rain)) if rain else None}, rows


def ingest(path, root, *, panel=s.POINTS, year=None, url=None, catalog_only=False):
    if path.stat().st_size > (inmet.MAX_CSV if path.suffix.lower() == ".csv" else MAX_ZIP):
        raise ValueError("arquivo grande demais")
    with path.open("rb") as stream:
        digest = hashlib.sha256()
        while block := stream.read(1024 * 1024):
            digest.update(block)
    source = digest.hexdigest()
    received = s.now()
    points = s.read_panel(panel)
    if "inmet_id" not in points[0]:
        raise ValueError("painel sem coluna inmet_id")
    panel_sha = s.digest(panel.read_bytes())
    private = inmet.private_directory(root)
    stations = {}
    errors = []
    total = 0
    # Uma estação por vez. Só há resultados visíveis após validar a estrutura
    # inteira do ZIP, inclusive CRC, ano dos dados e códigos repetidos.
    with TemporaryDirectory() as tmp:
        stage = Path(tmp)
        for index, payload in payloads(path):
            try:
                meta, rows = _station(payload, points, received, year, catalog_only)
            except (ValueError, csv.Error) as exc:
                errors.append({"entry": index, "error": str(exc)[:160]})
                continue
            code = meta["inmet_id"]
            if code in stations:
                raise ValueError(f"estação repetida no pacote anual {code}")
            stations[code] = meta
            if year is None:
                year = int(meta["first_utc"][:4])
            if rows:
                request = {"url": url, "archive_sha256": source, "sha256": meta["sha256"], "records": len(rows)}
                revision = s.digest((meta["sha256"] + panel_sha).encode())
                dest = Path(code) / f"observations-{revision}.json"
                collect.save(stage / dest, "inmet", rows, [request], [], s.now(), panel=panel)
                total += len(rows)
        if not stations:
            raise ValueError(f"nenhum CSV válido no pacote. {errors[:3]}")
        for manifest in stage.glob("*/*.json"):
            dest = private / manifest.relative_to(stage)
            if dest.exists():
                collect.verify(dest)
                continue
            collect.atomic(dest.with_suffix(".jsonl.gz"), manifest.with_suffix(".jsonl.gz").read_bytes())
            collect.atomic(dest, manifest.read_bytes())
    result = {"year": year, "source": "INMET", "url": url, "archive_sha256": source,
              "retrieved_at": s.iso(received), "panel_sha256": panel_sha, "license": collect.LICENSE["inmet"],
              "stations": stations, "matched": sum("point_id" in m for m in stations.values()),
              "errors": errors, "catalog_only": catalog_only, "records": total}
    key = s.digest(f"{source}/{panel_sha}/{catalog_only}".encode())
    catalog = private / "catalog" / key / "catalog.json"
    collect.atomic(catalog, collect.encode(result))
    return result, catalog


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    src = parser.add_mutually_exclusive_group(required=True)
    src.add_argument("--file", type=Path, help="CSV horário ou ZIP anual autorizado")
    src.add_argument("--download", action="store_true", help="consultar portal oficial INMET")
    parser.add_argument("--year", type=int, help="exigir o ano informado")
    parser.add_argument("--catalog-only", action="store_true", help="medir cobertura sem importar observações")
    parser.add_argument("--points", type=Path, default=s.POINTS, help="points.csv ou lab/stations.csv")
    parser.add_argument("--data", type=Path, default=Path(__file__).with_name("data"))
    args = parser.parse_args()
    try:
        with TemporaryDirectory() as tmp:
            path = args.file or Path(tmp) / "inmet.zip"
            year, url = download(path, args.year) if args.download else (args.year, None)
            result, catalog = ingest(path, args.data, panel=args.points, year=year,
                                     url=url, catalog_only=args.catalog_only)
    except (ValueError, OSError, RuntimeError, KeyError, zipfile.BadZipFile) as exc:
        parser.error(str(exc))
    print(f"{result['year']} UTC. Estações válidas {len(result['stations'])}, "
          f"compatíveis {result['matched']}, registros importados {result['records']}, "
          f"arquivos rejeitados {len(result['errors'])}. Catálogo {catalog}")
    if result["errors"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
