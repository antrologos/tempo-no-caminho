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

    def stamp(iso):
        return f"{iso[8:10]}/{iso[5:7]} {iso[11:13]}h"

    def fraction(group, key):
        return f'{group[key]}/{group["scheduled"]}' if group["scheduled"] else "—"

    regular = [("10 originais", report), ("14 adicionais", report["expanded"])]
    grids = [(f"{name} · regulares", panel) for name, panel in regular]
    grids += [("10 originais · outras", report["other_hours"]["original"]),
              ("14 adicionais · outras", report["other_hours"]["expanded"])]
    events = (("rain", "≥ 0,2"), ("heavy", "≥ 6"))
    lines = ["# Chuva em passagens simuladas", "",
             f'De {report["since"]} até {report["as_of"]}. Horários em UTC. '
             'As saídas regulares são às 00h, 06h, 12h e 18h. As outras usam as 20 horas restantes.', "",
             "## Houve previsão e medição em todo o percurso?", "",
             "Chuva de pelo menos 0,2 mm na hora. Contamos saídas encerradas. "
             "A disponibilidade de dados, por si só, não diz se a previsão acertou.", "",
             "| Percursos e saídas | Encerradas | Com previsão | Com medição | Com ambas | Parciais | Sem par |",
             "|---|---:|---:|---:|---:|---:|---:|"]
    for label, panel in grids:
        r = panel["totals"]["rain"]
        lines.append(f'| {label} | {r["scheduled"]} | {r["forecast_complete"]} | '
                     f'{r["observation_complete"]} | {r["complete"]} | {r["partial"]} | {r["no_pairs"]} |')
    lines += ["", "Uma saída parcial tem ao menos uma passagem com previsão e medição, "
              "mas falta algum dado para avaliar o percurso inteiro. Os adicionais têm só dois pontos "
              "e foram escolhidos pela disponibilidade de medições. Compare cada grupo com ele próprio.", "",
              "## Desde quando há previsões calculadas a tempo?", "",
              f'Os primeiros lotes elegíveis foram gerados em {report["operational_since"]}. '
              'As saídas anteriores permanecem na tabela inicial. '
              f'O acompanhamento após a definição das regras começa em {report["prospective_since"]} '
              f'para as regulares e em {report["other_hours_prospective_since"]} para as demais.', "",
              "| Percursos e saídas | Previsão desde o primeiro lote | Medição desde o primeiro lote | Ambas desde o primeiro lote | Ambas após definir regras |",
              "|---|---:|---:|---:|---:|"]
    for label, panel in grids:
        active, prospective = panel["operational"]["rain"], panel["prospective"]["rain"]
        live = " | ".join(fraction(active, k) for k in ("forecast_complete", "observation_complete", "complete"))
        lines.append(f'| {label} | {live} | {fraction(prospective, "complete")} |')
    lines += ["", "### Últimos horários regulares com percursos encerrados", "",
              "Em cada grupo, a primeira coluna conta as saídas com previsão em todo o percurso. "
              "A segunda conta as que têm medições em todos os pontos. O JSON inclui todos os horários.", "",
              "| Saída UTC | Originais · previsão | Originais · medição | Adicionais · previsão | Adicionais · medição |",
              "|---|---:|---:|---:|---:|"]
    histories = [{r["departure"]: r for r in panel["timeline"]} for _, panel in regular]
    for t in sorted(set(histories[0]) | set(histories[1]))[-8:]:
        cells = [fraction(h[t], key) if t in h else "—" for h in histories
                 for key in ("rain_forecast_complete", "observation_complete")]
        lines.append(f'| {stamp(t)} | {" | ".join(cells)} |')
    lines += ["", "## Avisos em viagens completas", "",
              "Um aviso exige pelo menos 30% de probabilidade em algum ponto. "
              "A chuva pode ter ocorrido em outro ponto da mesma viagem. "
              "O restante do placar usa toda a janela, inclusive as simulações exploratórias.", "",
              "| Percursos e saídas | mm em 1 h | Completas / encerradas | Aviso e chuva | Falsos avisos | Perdas | Sem aviso e abaixo do limiar |",
              "|---|---|---:|---:|---:|---:|---:|"]
    for label, panel in grids:
        for event, amount in events:
            t = panel["totals"][event]
            lines.append(f'| {label} | {amount} | {t["complete"]}/{t["scheduled"]} | {outcomes(t)} |')
    lines += ["", "## Passagens verificadas individualmente", "",
              "Cada par compara previsão e medição na mesma estação e hora. "
              "As passagens das parciais já estão no total. As duas faixas de chuva usam as mesmas medições. "
              "Não some essas linhas. Um traço indica ausência de casos avaliáveis. "
              "A última coluna mostra quantas vezes choveu no limiar indicado entre os pares previstos com 0%.", "",
              "| Percursos e saídas | mm em 1 h | Passagens | Pares / possíveis | Aviso e chuva | Falsos avisos | Perdas | Sem aviso e abaixo do limiar | Perdas / previsões de 0% |",
              "|---|---|---|---:|---:|---:|---:|---:|---:|"]
    for label, panel in grids:
        for event, amount in events:
            for key, subset in (("checkpoints", "Todas"), ("partial_checkpoints", "Das parciais")):
                p = panel["totals"][event][key]
                zeros = f'{p["zero_misses"]}/{p["zero_probability"]}' if p["zero_probability"] else "—"
                lines.append(f'| {label} | {amount} | {subset} | {p["n"]}/{p["opportunities"]} | '
                             f'{outcomes(p, "n")} | {zeros} |')
    errors = [(e["start"], e["point"], label, e) for label, panel in grids for e in panel["heavy_errors"]]
    if errors:
        lines += ["", "### Erros recentes para pelo menos 6 mm em uma hora", "",
                  "Até oito casos, pelo início da hora medida. A lista completa está no JSON.", "",
                  "| Hora UTC | Estação | Percursos e saídas | Trajeto | Previsão | Medição | Resultado |",
                  "|---|---|---|---|---:|---:|---|"]
        for t, point, label, e in sorted(errors, reverse=True)[:8]:
            status = "Parcial" if e["partial"] else "Completo"
            result = "Perda" if e["outcome"] == "miss" else "Falso aviso"
            chance = fmt(100*e["probability"]) + "%"
            if 0 < e["probability"] < .0001:
                chance = "< 0,01%"
            lines.append(f'| {stamp(t)} | {point} | {label} | {status} | {chance} | {fmt(e["mm"])} mm | {result} |')
    lines += ["", "## Onde faltou previsão?", "",
              "Passagens sem probabilidade para pelo menos 0,2 mm. A reserva usa previsões de até 12 horas "
              "da mesma versão para o ponto e hora exatos. A última coluna mostra quantas saídas "
              "completas dependem dessa reserva.", "",
              "| Percursos e saídas | Sem lote elegível | Versões incompatíveis | Ponto ou hora ausente | Probabilidade ausente ou inválida | Saídas recuperadas |",
              "|---|---:|---:|---:|---:|---:|"]
    for label, panel in grids:
        reasons = panel["forecast_gaps"]["rain"]
        versions = reasons.get("mixed_versions", 0) + reasons.get("incompatible_version", 0)
        lines.append(f'| {label} | {reasons.get("no_eligible_batch", 0)} | {versions} | '
                     f'{reasons.get("unavailable_hour", 0)} | {reasons.get("missing_probability", 0)} | '
                     f'{panel["recovered"]["rain"]["complete"]} |')
    for label, panel in regular:
        t = panel["totals"]["rain"]
        prior = panel["strict_totals"]["rain"]
        p, first = t["checkpoints"], t["first_encounter"]
        lines += ["", "<details>", f"<summary>{label} · saídas regulares por região, rede e percurso</summary>", "",
                  f'Saídas completas sem reserva · {prior["complete"]}. Com reserva · {t["complete"]}. '
                  f'Pares válidos · {prior["checkpoints"]["n"]} sem reserva e {p["n"]} com reserva. '
                  f'Passagens com chuva medida e sem previsão · {t["unforecast_wet_points"]}.', ""]
        if first["n"]:
            lines += [f'Viagens com aviso e chuva · {first["n"]}. Sem coincidência de ponto · {t["hits_without_shared_stop"]}. '
                      f'Diferença absoluta média entre primeiro aviso e primeira chuva · {fmt(first["mae_h"])} h.', ""]
        lines += ["| Região ou rede | Passagens | Com previsão | Dessas, de reserva | Com medição | Pares válidos |",
                  "|---|---:|---:|---:|---:|---:|"]
        for dim in ("region", "network"):
            for row in panel["coverage"].get(dim, []):
                lines.append(f'| {row[dim]} | {row["opportunities"]} | {row["forecasts"]} | '
                             f'{row["fallback"]} | {row["observations"]} | {row["n"]} |')
        lines += ["", "### Por que faltam medições?", ""]
        lines += [f"- {label_text} · {count}" for reason, label_text in LABELS.items()
                  if (count := panel["missing_reasons"].get(reason))]
        if not panel["missing_reasons"]:
            lines.append("Nenhuma lacuna nas passagens avaliadas." if p["opportunities"] else "Ainda sem passagens encerradas.")
        lines += ["", "### Chuva de pelo menos 0,2 mm por percurso", "",
                  "| Região | Percurso | Completas / encerradas | Parciais | Falsos avisos | Perdas | Pares / passagens |",
                  "|---|---|---:|---:|---:|---:|---:|"]
        for route in panel["routes"]:
            r = route["rain"]
            p = r["checkpoints"]
            fp, fn = (r["false_alarms"], r["misses"]) if r["complete"] else ("—", "—")
            lines.append(f'| {route["region"]} | {route["name"]} | {r["complete"]}/{r["scheduled"]} | '
                         f'{r["partial"]} | {fp} | {fn} | {p["n"]}/{p["opportunities"]} |')
        lines += ["", "</details>"]
    lines += ["", "Os dados do Cemaden são provisórios. Uma tempestade pode afetar vários pontos e horas. "
              "A simulação não mede o que ocorreu entre os pontos nem a precisão da navegação. "
              "Não há GPS de usuários ou alteração de pesos.", "",
              "[Saídas regulares (CSV)](routes-audit.csv) · [Demais horários (CSV comprimido)](routes-hourly.csv.gz) · "
              "[Métricas e cronologia (JSON)](routes.json) · "
              "[Método](https://github.com/antrologos/tempo-no-caminho/blob/main/lab/ROTA.md)", ""]
    return "\n".join(lines)


def audit_csv(rows):
    buf = StringIO()
    writer = csv.DictWriter(buf, fieldnames=("panel", "route", "departure", "prospective",
        "point", "region", "network", "start", "end", "mm", "channel", "missing", "event",
        "probability", "fallback", "mixed_versions", "decision", "generated", "age_h", "release", "engine",
        "schedule", "operational", "forecast_gap", "outcome"))
    writer.writeheader()
    writer.writerows(rows)
    return buf.getvalue().encode("utf8")
