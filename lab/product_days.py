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


def _overlap(rows, error, correct):
    """Limites conservadores por turno, sem reconstituir resultados por local."""
    n = google = wn3 = lower = upper = 0
    for r in rows:
        g, w = r['scores']['google'], r['scores']['wn3']
        size = g[error] + g[correct]
        a, b = g[error], w[error]
        low, high = max(0, a + b - size), min(a, b)
        # Apenas com total medido exatamente zero, um falso exclusivo
        # garante erro absoluto menor para o outro produto no mesmo par.
        if error == 'false' and r.get('observed_total_mm') == 0:
            low = max(low, a - r['wins']['wn3'], b - r['wins']['google'])
        if low > high:
            raise ValueError('Contagens de sinais e de menores erros incompatíveis')
        n += size
        google += a
        wn3 += b
        lower += low
        upper += high
    return dict(casos=n, google=google, wn3=wn3, em_comum=[lower, upper]) if n else None


def overlap(rows, cutoff):
    """Separar falsos nos pares secos de perdas nos pares com chuva."""
    calendar = _calendar(rows, cutoff)
    complete = [d for d, day in calendar.items() if _complete(day)]

    def bounds(dates):
        scored = [r for d in dates for r in calendar[d].values() if r and r['state'] == 'scored']
        return dict(casos=sum(r['n'] for r in scored),
                    falsos=_overlap(scored, 'false', 'dry'),
                    perdas=_overlap(scored, 'miss', 'hit')) if scored else None

    return dict(serie='coincidencias-v1', corte=trial.s.iso(cutoff),
                todos_os_pares=bounds(calendar), dias_completos=bounds(complete),
                ultima_data=complete[-1].isoformat() if complete else None,
                ultima_data_completa=bounds(complete[-1:]))


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('produtos', type=Path)
    cli.add_argument('--corte', type=utc, required=True)
    mode = cli.add_mutually_exclusive_group()
    mode.add_argument('--sensibilidade', dest='analyze', action='store_const', const=sensitivity,
                      help='Recalcular retirando uma data de cada vez, somente com agregados.')
    mode.add_argument('--coincidencias', dest='analyze', action='store_const', const=overlap,
                      help='Limites para erros em comum nos pares já pontuados.')
    cli.set_defaults(analyze=report)
    args = cli.parse_args()
    rows = [json.loads(p.read_bytes()) for p in sorted((args.produtos/'turnos').glob('*.json'))]
    print(json.dumps(args.analyze(rows, args.corte), ensure_ascii=False, indent=2))
