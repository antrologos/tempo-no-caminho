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


def _calendar(rows, cutoff):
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
    return calendar


def _complete(day):
    return all(day.get(hour) and day[hour]['state'] == 'scored' and day[hour]['n'] == SITES
               for hour in (7, 19))


def report(rows, cutoff):
    calendar = _calendar(rows, cutoff)
    due = [day for day in calendar.values() if 7 in day and 19 in day]
    complete = [day for day in due if _complete(day)]
    return dict(serie='dias-completos-v1', corte=trial.s.iso(cutoff),
                dias_elegiveis=len(due), dias_completos=len(complete),
                dia=_summary([day[7] for day in complete]),
                noite=_summary([day[19] for day in complete]))


def _omit_dates(days):
    """Recalcular por par, sem dar a um turno parcial o peso de um turno cheio."""
    def summarize(skip=None):
        rows = [r for date, shifts in days.items() if date != skip for r in shifts]
        result = _summary(rows)
        if result and all('observed_total_mm' in r for r in rows):
            result['erro_medio_sempre_zero_mm'] = round(
                fsum(r['observed_total_mm'] for r in rows) / result['casos'], 6)
        return result

    return dict(datas=len(days), conjunto=summarize(),
                sem_a_data={date.isoformat(): summarize(date) for date in days} if len(days) > 1 else {})


def sensitivity(rows, cutoff):
    """Influência de cada data de início. Não é um intervalo de confiança."""
    calendar = _calendar(rows, cutoff)
    scored = {date: [r for r in day.values() if r and r['state'] == 'scored']
              for date, day in calendar.items()}
    return dict(serie='sensibilidade-por-data-v1', corte=trial.s.iso(cutoff),
                todos_os_pares=_omit_dates({d: rs for d, rs in scored.items() if rs}),
                dias_completos=_omit_dates({d: scored[d] for d in calendar if _complete(calendar[d])}))


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('produtos', type=Path)
    cli.add_argument('--corte', type=utc, required=True)
    cli.add_argument('--sensibilidade', action='store_true',
                     help='Recalcular retirando uma data de cada vez, somente com agregados.')
    args = cli.parse_args()
    rows = [json.loads(p.read_bytes()) for p in sorted((args.produtos/'turnos').glob('*.json'))]
    analyze = sensitivity if args.sensibilidade else report
    print(json.dumps(analyze(rows, args.corte), ensure_ascii=False, indent=2))
