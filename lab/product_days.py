"""Análise descritiva local de turnos nas mesmas datas, sem novas consultas."""
import argparse
import json
from math import fsum
from pathlib import Path

from . import product_check as trial
from .product_report import BRASILIA, MODELS, SITES, validated_rows
from .science.archive import utc


def _summary(rows):
    if not rows:
        return None
    n = sum(r['n'] for r in rows)
    leads = [int((utc(r['start']) - utc(r['frozen'])).total_seconds() // 60) for r in rows]
    result = dict(casos=n, antecedencia_minutos=[min(leads), max(leads)])
    for key, label in MODELS.items():
        scores = [r['scores'][key] for r in rows]
        result[label] = dict(detectadas=sum(s['hit'] for s in scores),
                             perdas=sum(s['miss'] for s in scores),
                             falsos=sum(s['false'] for s in scores),
                             secos_corretos=sum(s['dry'] for s in scores),
                             erro_absoluto_medio_mm=round(fsum(s['absolute'] for s in scores)/n, 6))
    return result


def report(rows, cutoff):
    if cutoff.utcoffset() is None or cutoff > trial.now():
        raise ValueError('Corte sem fuso horário ou futuro')
    trials, _ = validated_rows(rows, cutoff)
    if not trials:
        raise ValueError('Sem registros do ensaio')
    # A noite pertence à data em que começa, mesmo terminando no dia seguinte.
    calendar = {}
    for start in trial.SHIFTS:
        if start + trial.LAG <= cutoff:
            local = start.astimezone(BRASILIA)
            calendar.setdefault(local.date(), {})[local.hour] = trials.get(start)
    due = [day for day in calendar.values() if 7 in day and 19 in day]
    complete = [day for day in due if all(r and r['state'] == 'scored' and r['n'] == SITES
                                         for r in (day[7], day[19]))]
    return dict(serie='dias-completos-v1', corte=trial.s.iso(cutoff),
                dias_elegiveis=len(due), dias_completos=len(complete),
                dia=_summary([day[7] for day in complete]),
                noite=_summary([day[19] for day in complete]))


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('produtos', type=Path)
    cli.add_argument('--corte', type=utc, required=True)
    args = cli.parse_args()
    rows = [json.loads(p.read_bytes()) for p in sorted((args.produtos/'turnos').glob('*.json'))]
    print(json.dumps(report(rows, args.corte), ensure_ascii=False, indent=2))
