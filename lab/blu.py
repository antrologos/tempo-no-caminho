"""Acumulados nativos do mapa público de monitoramento da Defesa Civil de Blumenau."""
from datetime import datetime, timedelta
import json
from zoneinfo import ZoneInfo

from . import sources as s
from .science.archive import numeric

URL = 'https://defesacivil.blumenau.sc.gov.br/static/data/chuva.json'
# O mapa também contém outras redes e sensores. Fixar os IDs dos oito
# pluviômetros AlertaBlu e conferir os nomes e regiões do painel original.
STATIONS = {
    'Nova Esperança': 82, 'Vorstadt': 87, 'Itoupava Central': 90,
    'Itoupavazinha': 86, 'Vila Itoupava': 104, 'Passo Manso': 89,
    'Velha Grande': 83, 'Glória': 105,
}
FIELDS = (('15', 'm15'), ('30', 'm30'), ('60', 'h01'))
STAMP = '%d/%m/%Y - %H:%M'


def _unique(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError('Campo municipal duplicado')
    return result


def parse(raw, received, neighborhoods):
    """Mesma seleção e janela da tabela. null indica ausência daquela duração."""
    data = json.loads(raw.decode(), object_pairs_hook=_unique)
    if not isinstance(data, list) or not all(isinstance(row, dict) for row in data):
        raise ValueError('Mapa municipal incompatível')
    rows, seen = {}, set()
    for row in data:
        if row.get('tipo') != 'alertablu' or row.get('tipo_estacao') != 'plv':
            continue
        name = row.get('estacao')
        if not isinstance(name, str) or name not in STATIONS or name not in neighborhoods:
            continue
        if name in seen:
            raise ValueError('Pluviômetro duplicado')
        seen.add(name)
        code = row.get('estacao_id')
        if (type(code) is not int or code != STATIONS[name]
                or row.get('regiao') != neighborhoods[name][0]):
            continue
        try:
            date = datetime.strptime(row['horaLeitura'], STAMP)
            if date.strftime(STAMP) != row['horaLeitura'] or date.minute % 5:
                continue
            end = date.replace(tzinfo=ZoneInfo('America/Sao_Paulo')).astimezone(s.UTC)
            if not received-timedelta(minutes=15) <= end <= received:
                continue
            amounts = row['dados']['Variance']
            mm = {key: amounts[field] for key, field in FIELDS if amounts[field] is not None}
            if (mm and all(numeric(v, 0) is not None and v <= 500 for v in mm.values())
                    and list(mm.values()) == sorted(mm.values())):
                rows[name] = dict(end=s.iso(end), mm=mm)
        except (KeyError, ValueError, TypeError, OverflowError):
            continue
    return rows
