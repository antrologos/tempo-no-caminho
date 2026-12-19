"""Gera as sedes brasileiras usando somente a biblioteca padrão do Python 3."""
import argparse
from hashlib import sha256
import io
import json
from pathlib import Path
import sqlite3
import tempfile
from urllib.request import urlopen
from zipfile import ZipFile

SOURCES = {
    "IBGE2022.zip": ("https://geoftp.ibge.gov.br/organizacao_do_territorio/estrutura_territorial/localidades/Localidades_do_Brasil/2022/Localidades_Brasil_gpkg.zip",
                     "1d96d5f0b379972a506d4b18c3696af974fbe59f8f6680557cb3a6dd38a0eb57"),
    "municipios_ibge.json": ("https://servicodados.ibge.gov.br/api/v1/localidades/municipios?orderBy=nome",
                             "9300fe82e0d7677a4ddfe408b5f995647b38d3ea81c014b81e6b434fc81a434e"),
    "pop2025.json": ("https://apisidra.ibge.gov.br/values/t/6579/n6/all/v/9324/p/2025",
                     "3a2be712c79be2c8c50bd16527cd5cfcf14a58b0ab4c80bef379dc0f7c7e262d"),
}


def read(name, cached):
    url, digest = SOURCES[name]
    if cached:
        data = (cached / name).read_bytes()
    else:
        with urlopen(url, timeout=60) as response:
            data = response.read()
    if sha256(data).hexdigest() != digest:
        raise ValueError(f"Fonte alterada: {url}. Revise a atualização antes de substituir o hash.")
    return data


def generate(cached=None):
    names = {int(t["id"]): t["nome"] for t in json.loads(read("municipios_ibge.json", cached))}
    population = {int(t["D1C"]): int(t["V"]) for t in json.loads(read("pop2025.json", cached))[1:]
                  if t["D2C"] == "9324" and t["D3C"] == "2025"}
    with tempfile.TemporaryDirectory() as temp, ZipFile(io.BytesIO(read("IBGE2022.zip", cached))) as z:
        store = Path(temp) / "localidades.gpkg"
        store.write_bytes(z.read("BR_localidades_2022.gpkg"))
        db = sqlite3.connect(store.as_uri() + "?mode=ro", uri=True)
        try:
            cities = db.execute("""
                SELECT CAST(CD_MUN AS INTEGER), SIGLA_UF, LAT_LOCALIDADE, LONG_LOCALIDADE
                  FROM BR_localidades_2022
                 WHERE (CT_LOCALIDADE = 'Cidade' AND SCT_LOCALIDADE IN ('Sede Municipal', 'Capital Federal'))
                    OR CT_LOCALIDADE = 'Distrito Estadual de Fernando de Noronha'
            """).fetchall()
        finally:
            db.close()
    if len(cities) != 5571 or len(names) != len(cities) or names.keys() != population.keys() or names.keys() != {c[0] for c in cities}:
        raise ValueError("As listas e códigos municipais das três fontes não coincidem.")
    if len({c[1] for c in cities}) != 27:
        raise ValueError("Falta uma unidade da Federação.")
    rows = []
    for code, uf, lat, lon in cities:
        if not (-34 < lat < 6 and -74 < lon < -32 and population[code] > 0):
            raise ValueError(f"Registro fora dos limites: {code}")
        rows.append([names[code], uf, round(lat, 4), round(lon, 4), code, population[code]])
    if ["Nova Friburgo", "RJ", -22.288, -42.5318, 3303401, 203417] not in rows:
        raise ValueError("Dados inesperados para Nova Friburgo.")
    return sorted(rows, key=lambda r: (-r[5], r[4]))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, help="Pasta opcional com os três arquivos originais do IBGE.")
    parser.add_argument("-o", "--output", type=Path, default=Path("municipios.json"))
    parser.add_argument("--pop", action="store_true", help="Incluir população estimada em 2025.")
    args = parser.parse_args()
    data = generate(args.cache)
    if not args.pop:
        data = [row[:5] for row in data]
    args.output.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    print(len(data), "sedes em", args.output)
