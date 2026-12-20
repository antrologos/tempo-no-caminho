"""Idade das observações e cobertura imediata nas emissões validadas por nowcast.issued."""
from statistics import median

from .science.archive import numeric, utc


SOURCES = {"goes": "GOES-19 RRQPE", "glm": "GOES-19 GLM", "radar": "Radar"}


def _stats(values):
    if not values:
        return None
    return dict(min=min(values), median=median(values), max=max(values))


def _end(key, source):
    # Um boletim vencido pode conservar a hora de observação no registro.
    if source.get("status") != "received":
        return None
    if key == "glm":
        stamp = source.get("latest")
    else:
        ends = source.get("ends", ())
        stamp = ends[-1] if len(ends) == 3 else None
    return utc(stamp) if stamp else None


class Audit:
    def __init__(self, durations):
        self.points = None
        self.leads = []
        self.ages = {key: [] for key in SOURCES}
        self.coverage = {str(m): dict(available=0, empty_issues=0) for m in durations}

    def add(self, doc):
        rows = doc["rows"]
        if self.points is None:
            self.points = len(rows)
        if len(rows) != self.points:
            raise ValueError("Painel imediato mudou dentro da série")
        decision, sealed, immediate, start = map(utc, (
            doc["decision"], doc["sealed"], doc["immediate"], doc["start"]))
        self.leads.append((immediate-sealed).total_seconds())
        for key, ages in self.ages.items():
            end = _end(key, doc["sources"][key])
            if end is not None and end <= decision:
                ages.append(tuple((t-end).total_seconds() for t in (sealed, immediate, start)))
        for duration, counts in self.coverage.items():
            n = sum(numeric(row["immediate"].get(duration), 0) is not None for row in rows.values())
            counts["available"] += n
            counts["empty_issues"] += int(n == 0)

    def summary(self, slots):
        issues = len(self.leads)
        if slots < issues:
            raise ValueError("Há mais emissões que janelas")
        sources = {}
        for key, ages in self.ages.items():
            # Cada fonte contribui uma vez por emissão, ainda que cubra muitos pontos.
            sources[key] = dict(
                available=len(ages), missing=issues-len(ages),
                age_at_close_s=_stats([a for a, _, _ in ages]),
                age_at_immediate_s=_stats([b for _, b, _ in ages]),
                age_at_start_s=_stats([c for _, _, c in ages]),
                age_at_immediate_end_s={m: _stats([b + 60*int(m) for _, b, _ in ages])
                                        for m in self.coverage})
        points = self.points or 0
        immediate = {m: dict(counts, missing_in_issues=issues*points-counts["available"],
                             not_issued=(slots-issues)*points, expected=slots*points)
                     for m, counts in self.coverage.items()}
        return dict(issues=issues, slots=slots, missing_slots=slots-issues, points_per_issue=points,
                    lead_to_immediate_s=_stats(self.leads), sources=sources, immediate=immediate)


def _minutes(stats, key="median"):
    if stats is None:
        return "—"
    return f"{stats[key]/60:.1f}".replace(".", ",")


def markdown(result):
    lines = ["", "## Idade dos dados e cobertura imediata", "",
             "As idades em minutos contam desde o fim da última imagem ou da janela observada "
             "pelo GLM. Esses intervalos não permitem medir a demora da rede. "
             "Cada emissão com fonte disponível conta uma vez.", "",
             "| Fonte | Disponíveis / emissões | Idade mediana no fechamento | Máxima no fechamento | "
             "Mediana no início imediato | Mediana no início para verificação |",
             "|---|---:|---:|---:|---:|---:|"]
    for key, label in SOURCES.items():
        source = result["sources"][key]
        closed = source["age_at_close_s"]
        lines.append(f"| {label} | {source['available']} / {result['issues']} | "
                     f"{_minutes(closed)} | {_minutes(closed, 'max')} | "
                     f"{_minutes(source['age_at_immediate_s'])} | {_minutes(source['age_at_start_s'])} |")
    lines += ["", "Para obter a idade ao fim da janela imediata, some a duração à idade no início. "
              "O [JSON](nowcast.json) mostra os tempos em segundos em `latency`.", ""]
    if result["issues"]:
        lines += ["O tempo mediano entre o fechamento e o início imediato foi de "
                  f"{_minutes(result['lead_to_immediate_s'])} min. "
                  "Cada ponto conta uma vez por janela agendada. Zero mm é uma previsão válida.",
                  "", "| Duração | Com previsão / total de oportunidades | Sem valor nas emissões | "
                  "Sem emissão | Emissões sem nenhum ponto |", "|---:|---:|---:|---:|---:|"]
        for duration in sorted(result["immediate"], key=int):
            values = result["immediate"][duration]
            lines.append(f"| {duration} min | {values['available']} / {values['expected']} | "
                         f"{values['missing_in_issues']} | {values['not_issued']} | {values['empty_issues']} |")
    return lines + [""]
