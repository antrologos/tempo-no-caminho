"""Previsões feitas com antecedência. Nunca restaurar uma emissão depois do início."""
from datetime import timedelta

from . import sources as s
from .science.archive import utc, numeric

MODEL = "reserva-15-v1"
STEP = timedelta(minutes=15)
EXTRA = 3


def starts(start):
    return tuple(start + step*STEP for step in range(1, EXTRA+1))


def pack(rows):
    """O alvo é o acumulado de 15 min. Para a rede nacional guardar também a hora inteira."""
    out = {}
    for point, images in rows.items():
        amounts = {}
        for m in ('15', '60'):
            for method in ('motion', 'persistence'):
                for source in ('radar', 'goes'):
                    value = images[source][method][m]
                    if numeric(value, 0) is not None:
                        amounts[m] = [value, source, method]
                        break
                if m in amounts:
                    break
        if amounts:
            out[point] = amounts
    return out


def collect(index, doc):
    if 'advance' not in doc:
        return
    trial = doc['advance']
    start = utc(doc['start'])
    if trial['model'] != MODEL or set(trial['targets']) != {s.iso(t) for t in starts(start)}:
        raise ValueError('Horizontes incompatíveis na reserva')
    for stamp, points in trial['targets'].items():
        target = utc(stamp)
        lead = int((target-start)/STEP)*15
        if utc(doc['sealed']) > start - timedelta(minutes=1):
            raise ValueError('Reserva fora do prazo')
        for point, values in points.items():
            if point not in doc['rows']:
                raise ValueError('Ponto fora do painel')
            for minutes, (value, source, method) in values.items():
                if (minutes not in ('15', '60') or method not in ('motion', 'persistence')
                        or source not in ('goes', 'radar') or numeric(value, 0) is None or value > 500
                        or doc['sources'][source]['status'] != 'received'):
                    raise ValueError('Projeção antecipada incompatível')
                # Usar a emissão mais próxima com valor, sem observar o desfecho.
                key = (target, point, int(minutes))
                if key not in index or lead < index[key][0]:
                    index[key] = (lead, value, method)


def summarize(index, current, last, now, points, local, measure):
    """Cobertura extra por ponto, somente quando faltou a previsão habitual."""
    values = {"local15": dict(), "national60": dict()}
    for (target, point, minutes), (lead, mm, method) in index.items():
        if target > last:
            continue
        if minutes == 60 and (point in local or target.minute):
            continue
        if minutes == 15 and point not in local:
            continue
        if point in current.get(target, {}).get(str(minutes), set()):
            continue
        name = "local15" if minutes == 15 else "national60"
        row = values[name].setdefault(str(lead), dict(
            extra=0, persistence=0, closed=0, measured=0, hits=0, false=0, misses=0, correct_dry=0))
        row["extra"] += 1
        row["persistence"] += int(method == "persistence")
        end = target + timedelta(minutes=minutes)
        if end > now:
            continue
        row["closed"] += 1
        y = measure(point, end, minutes)
        if numeric(y, 0) is None:
            continue
        row["measured"] += 1
        field = (("hits" if mm >= .2 else "misses") if y >= .2
                 else ("false" if mm >= .2 else "correct_dry"))
        row[field] += 1
    # Separar o período de operação deste ensaio das emissões anteriores à implantação.
    summary = dict(model=MODEL, slots=0, no_issue=0, with_backup=0, expected=0, direct=0,
                   extra=0, persistence=0, scores=values)
    if not current:
        return summary
    start = min(current)
    summary["since"] = s.iso(start)
    while start <= last:
        fresh = current.get(start, {}).get("15", set())
        extra = [index[start, p, 15] for p in points if p not in fresh and (start, p, 15) in index]
        summary["slots"] += 1
        summary["no_issue"] += int(start not in current)
        summary["with_backup"] += int(start not in current and bool(extra))
        summary["expected"] += len(points)
        summary["direct"] += len(fresh)
        summary["extra"] += len(extra)
        summary["persistence"] += sum(row[2] == "persistence" for row in extra)
        start += STEP
    return summary


def markdown(summary):
    if not summary["slots"]:
        return []
    remaining = summary["expected"]-summary["direct"]-summary["extra"]
    lines = ["", "## Previsões antecipadas para atrasos de coleta", "",
             f"Desde {summary['since']}, {summary['no_issue']} de {summary['slots']} janelas ficaram "
             f"sem emissão própria. Em {summary['with_backup']} delas já havia previsão para pelo menos um ponto.",
             "", "| Intervalos de 15 min por ponto | Diretos | Adicionais | Adicionais por persistência | Sem previsão |",
             "|---:|---:|---:|---:|---:|",
             f"| {summary['expected']} | {summary['direct']} | {summary['extra']} | "
             f"{summary['persistence']} | {remaining} |", "",
             "Cada previsão adicional foi registrada antes do início. Persistência mantém a última taxa "
             "medida pelo sensor. O placar original não incorpora os adicionais.", "",
             "| Rede | Antecipação extra | Adicionais | Medições / encerrados | Acertos | Falsos | Perdas |",
             "|---|---:|---:|---:|---:|---:|---:|"]
    for name, label in (("local15", "Blumenau · 15 min"), ("national60", "Brasil · 60 min")):
        for lead, row in sorted(summary["scores"][name].items()):
            results = " | ".join(str(row[k]) if row["measured"] else "—" for k in ("hits", "false", "misses"))
            lines.append(f"| {label} | {lead} min | {row['extra']} | {row['measured']} / {row['closed']} | {results} |")
    if not any(summary["scores"].values()):
        lines.append("| Ainda sem casos adicionais | — | — | — | — | — | — |")
    return lines + ["", "A conferência da rede nacional usa o relatório do laboratório com medições horárias.", ""]
