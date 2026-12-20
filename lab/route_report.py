"""Placar público e trilha de auditoria das passagens por estação."""
import csv
from io import StringIO

from .route_observations import LABELS


def markdown(report):
    def fmt(value):
        return "—" if value is None else f"{value:.2f}".replace(".", ",")

    def outcomes(t, denominator="complete"):
        return " | ".join(str(t[key]) if t[denominator] else "—"
                          for key in ("hits", "false_alarms", "misses", "correct_negatives"))

    panels = [("10 percursos originais", report), ("14 percursos adicionais", report["expanded"])]
    lines = ["# Chuva em passagens simuladas", "",
             f'De {report["since"]} até {report["as_of"]}. Horários em UTC. '
             'Cada percurso tem saídas programadas a cada seis horas.', "",
             "## Quantas saídas pudemos verificar?", "",
             "Uma saída completa tem previsão e medição em todos os pontos. "
             "Uma parcial tem pelo menos um par válido. Qualquer lacuna impede pontuar a viagem inteira.", "",
             "| Percursos | Programadas e encerradas | Completas com a regra anterior | Completas com reserva | Parciais | Sem nenhum par |",
             "|---|---:|---:|---:|---:|---:|"]
    for label, panel in panels:
        r = panel["totals"]["rain"]
        lines.append(f'| {label} | {r["scheduled"]} | {panel["strict_totals"]["rain"]["complete"]} | '
                     f'{r["complete"]} | {r["partial"]} | {r["no_pairs"]} |')
    lines += ["", "A regra anterior usa o último lote de cada rede nas seis horas antes da saída. "
              "Na falta de previsão, o laboratório aceita uma anterior de até 12 horas, "
              "da mesma versão, para o mesmo ponto e a mesma hora. Isso não muda a navegação.", "",
              "Os percursos adicionais têm dois pontos e foram escolhidos pela disponibilidade de medições. "
              "O histórico é exploratório. Compare cada grupo com ele próprio.", "",
              "## Avisos em viagens completas", "",
              "Um aviso exige probabilidade de pelo menos 30% em algum ponto. "
              "Basta uma medição atingir o volume indicado em uma hora para contar como chuva na viagem. "
              "Aviso e chuva podem ocorrer em pontos diferentes.", "",
              "| Percursos | Chuva na hora | Completas / encerradas | Aviso e chuva | Falsos avisos | Chuvas perdidas | Sem aviso e sem chuva |",
              "|---|---|---:|---:|---:|---:|---:|"]
    for label, panel in panels:
        for event, amount in (("rain", "≥ 0,2 mm"), ("heavy", "≥ 6 mm")):
            t = panel["totals"][event]
            lines.append(f'| {label} | {amount} | {t["complete"]}/{t["scheduled"]} | {outcomes(t)} |')
    lines += ["", "## Passagens verificadas individualmente", "",
              "Chuva de pelo menos 0,2 mm em uma hora. Cada par compara o aviso com a medição no ponto e no horário exatos. "
              "A segunda linha de cada grupo mostra só a parte verificável das viagens parciais.", "",
              "| Percursos | Passagens | Pares / possíveis | Aviso e chuva | Falsos avisos | Chuvas perdidas | Sem aviso e sem chuva |",
              "|---|---|---:|---:|---:|---:|---:|"]
    for label, panel in panels:
        for key, subset in (("checkpoints", "Todas"), ("partial_checkpoints", "Só das parciais")):
            p = panel["totals"]["rain"][key]
            lines.append(f'| {label} | {subset} | {p["n"]}/{p["opportunities"]} | {outcomes(p, "n")} |')
    lines += ["", "## O que a reserva acrescentou?", "",
              "Somente viagens que passaram a ter dados completos por causa de uma previsão de reserva. "
              "A disponibilidade dos dados pode influenciar os resultados.", "",
              "| Percursos | Viagens recuperadas | Aviso e chuva | Falsos avisos | Chuvas perdidas | Sem aviso e sem chuva |",
              "|---|---:|---:|---:|---:|---:|"]
    for label, panel in panels:
        r = panel["recovered"]["rain"]
        lines.append(f'| {label} | {r["complete"]} | {outcomes(r)} |')
    lines += ["", f'## Acompanhamento a partir de {report["prospective_since"]}', "",
              "Este recorte inclui apenas saídas posteriores à definição dos percursos e das regras, dentro da janela acima. "
              "Ainda pode haver lacunas e episódios de chuva compartilhados.", "",
              "| Percursos | Completas / encerradas | Aviso e chuva | Falsos avisos | Chuvas perdidas | Sem aviso e sem chuva |",
              "|---|---:|---:|---:|---:|---:|"]
    for label, panel in panels:
        r = panel["prospective"]["rain"]
        lines.append(f'| {label} | {r["complete"]}/{r["scheduled"]} | {outcomes(r)} |')
    for label, panel in panels:
        t = panel["totals"]["rain"]
        prior = panel["strict_totals"]["rain"]["checkpoints"]
        p, first = t["checkpoints"], t["first_encounter"]
        lines += ["", "## " + label, "",
                  f'Pares de previsão e medição · {prior["n"]}/{p["opportunities"]} pela regra anterior '
                  f'e {p["n"]}/{p["opportunities"]} com a reserva. '
                  f'Passagens com chuva medida e sem previsão · {t["unforecast_wet_points"]}.', "",
                  f'Saídas com lacunas · somente previsão {t["only_missing_forecast"]} · '
                  f'somente medição {t["only_missing_observation"]} · ambas {t["missing_both"]}.', "",
                  (f'Viagens com aviso e chuva · {first["n"]}. Sem coincidência de ponto · {t["hits_without_shared_stop"]}. '
                   f'A diferença absoluta média entre o primeiro aviso e a primeira passagem com chuva '
                   f'foi de {fmt(first["mae_h"])} h.'
                   if first["n"] else "Ainda não há viagens completas com aviso e chuva para comparar horários."), "",
                  "### Cobertura por ponto e hora", "",
                  "| Região ou rede | Passagens | Com previsão | Dessas, de reserva | Com medição | Pares válidos |",
                  "|---|---:|---:|---:|---:|---:|"]
        for dim in ("region", "network"):
            for row in panel["coverage"].get(dim, []):
                lines.append(f'| {row[dim]} | {row["opportunities"]} | {row["forecasts"]} | '
                             f'{row["fallback"]} | {row["observations"]} | {row["n"]} |')
        lines += ["", "Medições do INMET recuperadas pela NOAA na mesma estação e hora "
                  f'· {panel["counts"].get("NOAA-GHCNh", 0)}.', "",
                  "### Por que faltam medições?", ""]
        lines += [f"- {label_text} · {count}" for reason, label_text in LABELS.items()
                  if (count := panel["missing_reasons"].get(reason))]
        if not panel["missing_reasons"]:
            lines.append("Nenhuma lacuna nas passagens avaliadas.")
        lines += ["", "### Chuva de pelo menos 0,2 mm por percurso", "",
                  "| Região | Percurso | Completas / encerradas | Parciais | Falsos avisos | Chuvas perdidas | Pares / passagens |",
                  "|---|---|---:|---:|---:|---:|---:|"]
        for route in panel["routes"]:
            r = route["rain"]
            p = r["checkpoints"]
            fp, fn = (r["false_alarms"], r["misses"]) if r["complete"] else ("—", "—")
            lines.append(f'| {route["region"]} | {route["name"]} | {r["complete"]}/{r["scheduled"]} | '
                         f'{r["partial"]} | {fp} | {fn} | {p["n"]}/{p["opportunities"]} |')
    lines += ["", "As leituras do Cemaden são provisórias. A simulação usa previsões abertas e estações públicas. "
              "Ela não mede o que ocorreu entre os pontos nem a precisão da navegação. Não há GPS dos usuários. "
              "Nenhum resultado altera os pesos.", "",
              "[Passagens e horários (CSV)](routes-audit.csv) · [Métricas completas](routes.json) · "
              "[Método e fontes](https://github.com/antrologos/tempo-no-caminho/blob/main/lab/ROTA.md)", ""]
    return "\n".join(lines)


def audit_csv(rows):
    buf = StringIO()
    writer = csv.DictWriter(buf, fieldnames=("panel", "route", "departure", "prospective",
        "point", "region", "network", "start", "end", "mm", "channel", "missing", "event",
        "probability", "fallback", "mixed_versions", "decision", "generated", "age_h", "release", "engine"))
    writer.writeheader()
    writer.writerows(rows)
    return buf.getvalue().encode("utf8")
