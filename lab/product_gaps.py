"""Chuva medida em turnos de 12 h excluídos. Auditoria local sem escores.

Use as raízes das cópias públicas de lab-open-data e lab-google no mesmo corte.
As medições provisórias podem ter chegado depois da conferência original.
"""
import argparse
from collections import Counter
from datetime import timedelta
import json
from math import fsum
from pathlib import Path

from . import cemaden, product_check as trial, product_rain as rain, sources
from .coverage import _rain
from .product_report import STATUS
from .science.archive import batches, hour_matches, read_batch, utc


def _calendar(folder, cutoff):
    if not any(folder.glob('*.json')):
        raise ValueError('Arquivo de turnos ausente ou vazio')
    for start in trial.SHIFTS:
        if start + trial.LAG > cutoff:
            break
        path = folder / (trial.name(start) + '.json')
        if not path.exists():
            yield start, 'sem_registro'
            continue
        row = json.loads(path.read_bytes())
        state = row['state']
        stamps = [row['created']] + [row[k] for k in ('began', 'frozen', 'checked') if row.get(k)]
        if (utc(row['start']) != start or row['smoke'] or any(utc(t) > cutoff for t in stamps)
                or state not in STATUS or state == 'readiness'):
            raise ValueError('Calendário ou corte incompatível')
        trial.check_expiry(row, cutoff)
        if state == 'scored' and row['n'] < len(rain.IDS):
            state = 'scored_partial'
        yield start, state


def _measurements(root, cutoff, ends):
    """Última revisão recebida no corte, inclusive se retirar a leitura anterior."""
    if not root.is_dir():
        raise ValueError('Arquivo de medições ausente')
    if not ends:
        return {}
    counts = Counter()
    files, panels = batches(root, min(ends), cutoff + timedelta(microseconds=1), counts)
    sites = {site['point_id']: site for site in rain.panel()}
    series = {}
    for batch in files['cemaden']:
        decision, path, info = batch
        if path.name.startswith('cemaden-extra-'):
            continue
        if panels[info['panel_sha256']] != cemaden.PANEL.name:
            raise ValueError('Painel do Cemaden incompatível')
        for row in read_batch(batch, counts):
            pid, end = row['point_id'], utc(row['valid_at'])
            if pid not in sites or end not in ends:
                continue
            site = sites[pid]
            if (any(row[k] != site[k] for k in ('station_id', 'latitude', 'longitude', 'uf', 'region'))
                    or row['station_lat'] != site['latitude'] or row['station_lon'] != site['longitude']):
                raise ValueError('Estação incompatível com o painel')
            received = utc(row['retrieved_at'])
            valid = (hour_matches(row, end, required=True) and utc(row['observed_at']) == end
                     and received >= end + cemaden.DELAY and row['quality'] == 'ok')
            value = _rain(row['values']) if valid else None
            key, stamp = (pid, end), (decision, received)
            if key in series and series[key][0] == stamp and series[key][1] != value:
                raise ValueError('Revisões simultâneas discordantes')
            if key not in series or series[key][0] < stamp:
                series[key] = stamp, value
    return {key: value for key, (_, value) in series.items()}


def _empty():
    return dict(casos_excluidos=0, horas_validas=0, completos=0, chuva_12h=0,
                horas_fortes_em_completos=0, completos_com_hora_forte=0)


def _count(group, obs, start):
    for site in rain.IDS:
        hours = [obs.get((site, end)) for end in rain._ends(start)]
        group['casos_excluidos'] += 1
        group['horas_validas'] += sum(x is not None for x in hours)
        if None in hours:
            continue
        group['completos'] += 1
        group['chuva_12h'] += int(round(fsum(hours), 6) >= trial.RAIN)
        strong = sum(x >= 6 for x in hours)
        group['horas_fortes_em_completos'] += strong
        group['completos_com_hora_forte'] += int(strong > 0)


def audit(snapshot, products, cutoff):
    if cutoff > trial.now():
        raise ValueError('Corte futuro')
    shifts = list(_calendar(products / 'turnos', cutoff))
    excluded = {'sem_registro', 'failed', 'expired'}
    ends = {end for t, state in shifts if state in excluded for end in rain._ends(t)}
    obs = _measurements(snapshot / 'data', cutoff, ends)
    totals = {k: dict(estados=Counter(), **_empty()) for k in ('dia', 'noite')}
    expired = {k: _empty() for k in totals}
    for start, state in shifts:
        period = 'dia' if start.hour == trial.FIRST.hour else 'noite'
        totals[period]['estados'][state] += 1
        if state in excluded:
            # O indicador original continua restrito à falta ou falha de coleta.
            group = expired[period] if state == 'expired' else totals[period]
            _count(group, obs, start)
    for group in (*totals.values(), *expired.values()):
        if not group['completos']:
            group.update(chuva_12h=None, horas_fortes_em_completos=None, completos_com_hora_forte=None)
    return dict(corte=sources.iso(cutoff), origem='Cemaden/MCTI, dados provisórios',
                criterio='Sem registro e falhas de coleta. Expirados em separado, nos cinco locais '
                         'do painel. Chuva ≥0,2 mm/12h. Hora forte ≥6 mm/h.',
                expirados=expired, **totals)


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('observacoes', type=Path)
    cli.add_argument('produtos', type=Path)
    cli.add_argument('--corte', type=utc, required=True)
    args = cli.parse_args()
    print(json.dumps(audit(args.observacoes, args.produtos, args.corte), ensure_ascii=False, indent=2))
