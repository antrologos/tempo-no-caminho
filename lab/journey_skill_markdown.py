"""Leitura pública das comparações de viagens simuladas."""
from .paired_sources import fmt, pct

METHODS = {"equal": "Três conjuntos, pesos iguais", "gfs": "GFS Seamless calibrado",
           "wn3": "WeatherNext 3 calibrado", "combined": "GFS Seamless + WeatherNext 3"}
EVENTS = {"rain": "Chuva", "heavy": "Forte"}


def _baseline(section):
    lines = ["| Evento | Saídas | Medição completa | Previsão completa | Ambas | Com evento | Acertos | "
             "Falsos | Perdas | Evento sem aviso¹ |", "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for event, title in EVENTS.items():
        group = section[event]["total"]
        row = group["path"]
        estimates = (f'{row["events"]} | {row["hits"]} | {row["false_alarms"]} | {row["misses"]} | '
                     f'{pct(row["risk_without_alert"])}' if row["n"] else "— | — | — | — | —")
        lines.append(f'| {title} | {group["scheduled"]} | {group["observed"]} | {group["forecasts"]["path"]} '
                     f'| {row["n"]} | {estimates} |')
    rain = section["rain"]["total"]["path"]
    lines += ["", "¹ Frequência medida entre as saídas completas **sem aviso**. "
              "O denominador exclui todas as viagens com aviso.", ""]
    if rain["hits"]:
        lines += [f'Dos {rain["hits"]} acertos de chuva na viagem, {rain["hits_without_shared_stop"]} '
                  'não tiveram uma única parada com aviso e chuva juntos.', ""]
    return lines + value(rain)


def value(rain):
    """Faixa de custo/perda em que usar o aviso vence as duas políticas fixas."""
    warned = rain["hits"] + rain["false_alarms"]
    silent = rain["n"] - warned
    if not warned or not silent:
        return []
    low, high = rain["misses"]/silent, rain["hits"]/warned
    assumption = ("O cálculo hipotético pressupõe uma só decisão de proteção por viagem, "
                  "custo fixo e prevenção de todo o prejuízo de pegar chuva.")
    if low >= high:
        return ["Neste recorte, agir conforme os avisos não superou ao mesmo tempo agir sempre "
                "e nunca agir para nenhuma relação entre custo e perda. " + assumption, ""]
    return [f"Choveu em {pct(high)} das viagens com aviso e em {pct(low)} das viagens sem aviso. "
            f"Neste recorte, agir conforme o aviso superou agir sempre e nunca agir quando "
            f"o custo da proteção ficou entre {pct(low)} e {pct(high)} do prejuízo evitável. "
            + assumption, ""]


def _pairs(section):
    lines = ["| Evento | Candidato | Viagens comuns | Com evento | Falsos · Caminho → candidato | "
             "Perdas · Caminho → candidato | Evento sem aviso · Caminho → candidato |",
             "|---|---|---:|---:|---:|---:|---:|"]
    for event, label in EVENTS.items():
        for name, title in METHODS.items():
            pair = section[event]["total"]["paired"][name]
            a, b = pair["reference"], pair["candidate"]
            values = (f'{a["events"]} | {a["false_alarms"]} → {b["false_alarms"]} | '
                      f'{a["misses"]} → {b["misses"]} | '
                      f'{pct(a["risk_without_alert"])} → {pct(b["risk_without_alert"])}'
                      if pair["n"] else "— | — | — | —")
            lines.append(f'| {label} | {title} | {pair["n"]} | {values} |')
    return lines + [""]


def _blocks(section):
    lines = []
    count = 0
    for event, label in EVENTS.items():
        for name, title in METHODS.items():
            score = section[event]["total"]["paired"][name]
            u = score["uncertainty"]
            count = max(count, u["blocks"])
            if u["false_per_1000"] is None and u["misses_per_1000"] is None:
                continue
            def interval(k):
                bounds = u[k]
                return "—" if bounds is None else f'{fmt(bounds[0],2)} a {fmt(bounds[1],2)}'
            lines.append(f'| {label} | {title} | {u["blocks"]} | {interval("false_per_1000")} | '
                         f'{interval("misses_per_1000")} |')
    if not lines:
        return [f'Maior número de blocos de 14 dias com pares em uma comparação · {count}. '
                'Ainda não há suporte para intervalos de incerteza.', ""]
    return ["Intervalos descritivos de 97,5% por mil viagens, candidato menos Caminho. "
            "Valores negativos favorecem o candidato.", "",
            "| Evento | Candidato | Blocos | Δ falsos | Δ perdas |", "|---|---|---:|---:|---:|", *lines, ""]


def _coverage(section):
    lines = ["#### Cobertura de viagens completas para chuva", "",
             "Cada coluna de candidato inclui somente viagens completas também para o Caminho. "
             "As cinco regiões e os 24 trajetos descrevem as mesmas saídas.", ""]
    for key, title in (("by_region", "Região"), ("by_route", "Trajeto")):
        lines += [f"| {title} | Saídas | Caminho | Pesos iguais | GFS | WN3 | GFS + WN3 |",
                  "|---|---:|---:|---:|---:|---:|---:|"]
        for name, score in sorted(section["rain"][key].items()):
            n = " | ".join(str(score["paired"][k]["n"]) for k in METHODS)
            lines.append(f'| {name} | {score["scheduled"]} | {score["path"]["n"]} | {n} |')
        lines.append("")
    return lines


def markdown(result):
    lines = ["# Avisos de chuva antes de sair para uma viagem", "",
             f'Corte exclusivo em {result["as_of"]}. Simulamos saídas a cada hora em '
             f'{result["route_count"]} percursos com {result["sites"]} instrumentos. '
             'Um aviso exige pelo menos uma parada acima do corte ou no corte. '
             'A chuva é o acumulado de pelo menos 0,2 mm na hora de uma passagem e a chuva forte, '
             'de pelo menos 6 mm. Não observamos o espaço entre os instrumentos.', "",
             "Cada linha compara o Caminho aberto com um candidato nas **mesmas viagens completas**. "
             "Os conjuntos de viagens podem mudar de uma linha para outra. O traço indica falta de dados.", ""]
    for key, title, start in (("forward", "Acompanhamento após a definição das regras", result["forward_since"]),
                              ("pilot", "Piloto exploratório anterior", result["pilot_since"])):
        section = result[key]
        lines += [f"## {title}", ""]
        if not section["rain"]["total"]["scheduled"]:
            lines += [f'Sem viagens encerradas neste período, que começa em {start}.', ""]
            continue
        engine = result["current"]["engine"]
        current = section["rain"]["by_engine"].get(engine, {}).get("path", {}).get("n", 0)
        lines += [f'Saídas desde {start}. Usamos a versão aberta arquivada antes da partida. '
                  f'Viagens completas com a mesma assinatura do motor atual ({engine[:8]}) · {current}.',
                  "", "### Caminho aberto", "", *_baseline(section),
                  "### O que mudaria com outro método?", "", *_pairs(section), *_blocks(section), *_coverage(section)]
    replay = result["current_replay"]
    if replay["rain"]["total"]["scheduled"]:
        lines += [f'## Reexecução do piloto com o Caminho {result["current"]["release"]}', "",
                  'Aplicamos retrospectivamente o código atual aos mesmos lotes que o Caminho tinha antes '
                  'de sair. As comparações abaixo reutilizam viagens do piloto. Não some os dois resultados. '
                  'A reexecução não comprova que o aplicativo já emitia esses avisos.', "",
                  *_baseline(replay), *_pairs(replay), *_blocks(replay)]
    return "\n".join([*lines, "## Como ler este teste", "",
        "Para chuva, os cortes são 30% para o Caminho e para a média de três conjuntos, 33% para o GFS, "
        "45% para o WeatherNext 3 e 46% para a combinação. Para chuva forte todos usam 30% do risco específico. "
        "As regras simuladas não representam todas as notificações do celular.", "",
        "O GFS exige uma janela completa de cinco previsões. O WeatherNext 3 exige recibo anterior à partida, "
        "confirmado pelo primeiro histórico elegível. Uma revisão pode excluir dez estações. "
        "Restringir a comparação às viagens completas pode favorecer certos trajetos e tipos de tempo.", "",
        "A incerteza usa blocos pareados de 14 dias, com mínimo de seis blocos e quatro mil réplicas. "
        "O teste é descritivo. Os dados do Cemaden são provisórios. Fontes abertas do INMET, Cemaden, NOAA, "
        "Open-Meteo e Google DeepMind WeatherNext 3.", "",
        "[Detalhes por rota, região e versão](journey-skill.json) · "
        "[Método](https://github.com/antrologos/tempo-no-caminho/blob/main/lab/VIAGENS.md)", ""])
