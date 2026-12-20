"""Leitura das métricas prospectivas da previsão principal do Tempo no Ponto."""
from collections import defaultdict

from . import surface


POINT_PROBABILITY = "provider_gt_0.1mm"
VARIABLES = {
    "rain_mm": "Precipitação (mm)",
    "dew_point_c": "Ponto de orvalho (°C)",
    "temperature_c": "Temperatura (°C)",
    "wind_speed_kmh": "Vento (km/h)",
    "wind_speed_10min_kmh": "Vento · 10 min (km/h)",
    "gust_kmh": "Rajada (km/h)",
}
ALARMS = {
    POINT_PROBABILITY: "Chance ≥ 30%",
    "provider_high_zero": "0 mm com chance ≥ 50%",
    "rain_ge_6mm": "Volume ≥ 6 mm",
    "gust_ge_45kmh": "Rajada ≥ 45 km/h",
}


def number(value, places=2, multiplier=1):
    return "—" if value is None else f"{multiplier*value:.{places}f}".replace(".", ",")


def order(row):
    lead = int(row["lead"].partition("-")[0].rstrip("h+"))
    return row["region"], lead


def context(row):
    return f'| {row["region"]} | {row["lead"]} |'


def section(rows):
    """Manter a cobertura de cada variável, inclusive quando não houve pares."""
    lines = []
    chance = [r for r in rows if r["target"] == POINT_PROBABILITY]
    if chance:
        lines += ["### Chance de precipitação acima de 0,1 mm em uma hora", "",
                  "| Região | Antecedência | Previsões | Medições | Pares / oportunidades | "
                  "Cobertura | Brier | Viés (p.p.) | Desvio de calibração (p.p.) |",
                  "|---|---|---:|---:|---:|---:|---:|---:|---:|"]
        for r in sorted(chance, key=order):
            lines.append(f'{context(r)} {r["forecasts"]} | {r["observations"]} | '
                         f'{r["n"]}/{r["opportunities"]} | {number(r["coverage"], 1, 100)}% | '
                         f'{number(r["brier"], 4)} | {number(r["mean_probability_bias"], 2, 100)} | '
                         f'{number(r["absolute_calibration_gap"], 2, 100)} |')
        lines.append("")
    continuous = [r for r in rows if r["target"] in VARIABLES]
    if continuous:
        lines += ["### Erros na unidade da variável", "",
                  "| Região | Antecedência | Variável | Pares / oportunidades | "
                  "Cobertura | Erro absoluto médio | Viés |",
                  "|---|---|---|---:|---:|---:|---:|"]
        for r in sorted(continuous, key=lambda r: (*order(r), r["target"])):
            lines.append(f'{context(r)} {VARIABLES[r["target"]]} | {r["n"]}/{r["opportunities"]} | '
                         f'{number(r["coverage"], 1, 100)}% | {number(r["mae"])} | {number(r["bias"])} |')
        lines.append("")
    alarms = [r for r in rows if r["target"] in ALARMS]
    if alarms:
        lines += ["### Testes de alarme", "",
                  "O recorte de 0 mm com chance ≥ 50% está incluído na série de chance. "
                  "Nele contamos em quantas horas pareadas choveu mais de 0,1 mm. "
                  "Como todas já têm aviso, só os acertos e falsos alarmes são informativos.", "",
                  "| Região | Antecedência | Critério | Pares | Acertos | Falsos alarmes | "
                  "Perdas | Negativos corretos | Detecção (%) | Falsos entre avisos (%) |",
                  "|---|---|---|---:|---:|---:|---:|---:|---:|---:|"]
        for r in sorted(alarms, key=lambda r: (*order(r), r["target"])):
            cells = [r[k] if r["n"] else "—" for k in ("hits", "false_alarms", "misses",
                                                       "correct_negatives")]
            lines.append(f'{context(r)} {ALARMS[r["target"]]} | {r["n"]} | '
                         + " | ".join(map(str, cells))
                         + f' | {number(r["pod"], 1, 100)} | {number(r["far"], 1, 100)} |')
        lines.append("")
    return lines


def markdown(report, filename):
    groups = defaultdict(list)
    for row in report["scores"]:
        if row["model"] == "best_match" and (row["target"] in VARIABLES or row["target"] in ALARMS):
            groups[row["source"], row["panel"]].append(row)
    lines = ["# Tempo no Ponto · avaliação da previsão principal", "",
             f'Decisões desde {report["since"] or "o início do arquivo"} até {report["as_of"]} '
             "(corte exclusivo). Previsões do Open-Meteo `best_match` coletadas antes dos eventos "
             "em locais públicos fixos.", "",
             f"[Métricas completas]({filename}) · "
             "[Método e limites](https://github.com/antrologos/tempo-no-caminho/blob/main/lab/PONTO.md)",
             "", "## Cobertura por rede e painel", "",
             "Cada grupo corresponde a uma região e uma faixa de antecedência nessa rede e painel. "
             "A tabela conta grupos com ao menos um par válido entre os grupos com oportunidades.",
             "", "| Rede | Painel | Chance | Volume | Temperatura | Vento | Rajada |",
             "|---|---|---:|---:|---:|---:|---:|"]
    if not groups:
        lines += ["", "Ainda não há oportunidades vencidas para este diagnóstico."]
    for (source, panel), rows in sorted(groups.items()):
        cells = []
        for target in (POINT_PROBABILITY, "rain_mm", "temperature_c",
                       "wind_speed_10min_kmh" if source == "INMET" else "wind_speed_kmh", "gust_kmh"):
            counts = [r["n"] for r in rows if r["target"] == target]
            cells.append(f"{sum(n>0 for n in counts)}/{len(counts)}" if counts else "—")
        lines.append(f"| {source} | {panel} | " + " | ".join(cells) + " |")
    lines += surface.markdown(report.get("surface"))
    lines += ["", "## Como ler", "",
              "- A chance se refere a **mais de 0,1 mm na hora**. Brier menor indica menor erro "
              "quadrático. O desvio de calibração compara chances e frequências em faixas de dez "
              "pontos percentuais, ponderadas pelo número de pares.",
              "- O viés é previsão menos observação. Na chance, o viés está em pontos percentuais. "
              "Um valor positivo indica superestimativa. A cobertura conta pares válidos entre "
              "oportunidades registradas. Traço indica medida indisponível ou sem denominador.",
              "- Os testes simulam avisos. O corte de 30% usa a chance para o evento acima de "
              "0,1 mm. Os demais cortes usam os valores de volume e rajada. Detecção mede a fração "
              "dos eventos observados com aviso. Os testes não acionam alertas no aplicativo.",
              "- As amostras podem ser pequenas e compartilhar estações, horas e tempestades. "
              "Leia cada rede e painel separadamente. O Cemaden é provisório. A velocidade no "
              "INMET é uma média de dez minutos comparada ao vento previsto na hora cheia.", ""]
    for (source, panel), rows in sorted(groups.items()):
        note = " · provisório" if source == "CEMADEN" else ""
        lines += [f"## {source} · {panel}{note}", "", "<details>", "",
                  "<summary>Ver resultados por região e antecedência</summary>", ""]
        lines += section(rows)
        lines += ["</details>", ""]
    return "\n".join(lines)
