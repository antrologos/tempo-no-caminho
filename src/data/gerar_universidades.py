"""Siglas de universidades brasileiras. Python 3 sem dependências externas."""
import argparse
import csv
from hashlib import sha256
import io
import json
from pathlib import Path
import re
import unicodedata
from urllib.request import urlopen

SOURCES = {
    "ies1.csv": ("https://dadosabertos.capes.gov.br/dataset/414275c0-2056-4a12-b1a6-b525b74850d5/resource/76ccbd76-7f3a-40c3-a4dc-7d6f65858db8/download/br-capes-colsucup-prog-2024-2025-12-01.csv",
                 "9402aec8b2bfbf1d0b4d690511ba86f477f649e6f56f477ff747119a7dc67476", "latin-1"),
    "ies0.csv": ("https://dadosabertos.capes.gov.br/dataset/5746bb2c-0e27-4667-9896-972aaa6dc466/resource/2ded324a-a816-4047-a18d-75095eca4c2a/download/br-capes-concessao-bolsas-ies-2025-2026-04-01.csv",
                 "91d51cd5aad65d14ba529f8d312f333806e18d5da5c0163c8617f91825752c4c", "utf-8-sig"),
}


def read(name, cached):
    url, digest, encoding = SOURCES[name]
    if cached:
        data = (cached / name).read_bytes()
    else:
        with urlopen(url, timeout=60) as response:
            data = response.read()
    if sha256(data).hexdigest() != digest:
        raise ValueError(f"Fonte alterada: {url}. Revise antes de substituir o hash.")
    return csv.DictReader(io.StringIO(data.decode(encoding)), delimiter=";")


def clean(name):
    return re.sub("[^a-z0-9]", "", unicodedata.normalize("NFD", name.lower()))


def title(name):
    return " ".join(t.lower() if t in {"DA", "DE", "DO", "DOS", "DAS", "E"} else t if t in {"SENAI", "CIMATEC", "FUMEC", "II"} else t.title() for t in name.split())


def generate(cities, cache=None):
    codes = {(clean(t[0]), t[1]): t[4] for t in json.loads(cities.read_text(encoding="utf-8"))}
    universities = {}
    for r in read("ies1.csv", cache):
        if r["DS_ORGANIZACAO_ACADEMICA"] != "UNIVERSIDADE":
            continue
        name = r["NM_ENTIDADE_ENSINO"]
        if " - " not in name and "CAMPUS" not in name:
            universities[r["CD_ENTIDADE_CAPES"]] = name
        # Na base de programas a UFPB está desmembrada em quatro campi.
        # A concessão de bolsas inclui o registro da instituição principal.
        if r["SG_ENTIDADE_ENSINO"] == "UFPB-JOÃO PESSOA":
            universities["24013013"] = name.split(" - ")[0]
    found = {}
    for r in read("ies0.csv", cache):
        key = r["CD_IES_CAPES"]
        if key not in universities:
            continue
        name = universities[key]
        if "UNIVERSIDADE" not in name:
            name = r["NM_IES_CAPES"]
        if "UNIVERSIDADE" not in name:
            continue
        code = codes[clean(r["NM_MUNICIPIO_IES_CAPES"]), r["SG_UF_IES_CAPES"]]
        row = [r["SG_IES_CAPES"], title(name), code]
        if found.setdefault(key, row) != row:
            raise ValueError(f"Instituição ambígua: {key}")
    result = sorted(found.values())
    examples = dict(USP=3550308, UFRJ=3304557, UERJ=3304557, UFAM=1302603, UNICAMP=3509502, UNESP=3550308, UFPB=2507507)
    for acronym, code in examples.items():
        if [(a, c) for a, _, c in result if a == acronym] != [(acronym, code)]:
            raise ValueError(f"Município inesperado: {acronym}")
    if len({r[2] // 100000 for r in result}) != 27 or sum(r[0] == 'UVA' for r in result) != 2:
        raise ValueError("Revise a abrangência e as siglas homônimas.")
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("municipios", type=Path, help="Arquivo gerado pelo script de municípios do IBGE")
    parser.add_argument("--cache", type=Path, help="Pasta com ies0.csv e ies1.csv da CAPES")
    parser.add_argument("-o", "--output", type=Path, default=Path("universidades.json"))
    args = parser.parse_args()
    rows = generate(args.municipios, args.cache)
    args.output.write_text(json.dumps(rows, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    print(len(rows), "instituições em", args.output)
