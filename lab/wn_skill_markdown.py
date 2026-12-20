"""Apresentação pública do diagnóstico de percentis e sinais incrementais."""
from . import paired_sources as paired, wn_reference, wn_verified
from .paired_sources import fmt, pct
from .science.archive import CORE, ENSEMBLES
from .wn_skill_scores import LEVELS

LABELS = {**paired.LABELS, **wn_reference.LABELS, "wn": "WeatherNext 3", "equal": "Três conjuntos",
          "app30": "Caminho ≥ 30%", "either_app": "Caminho ou Ponto", "any_member": "Qualquer membro"}
EVENTS = {"rain": "≥ 0,2", "heavy": "≥ 6"}


def _volume(r):
    g = r["intensity_support"]
    if not g["n"]:
        return ["Não houve pares completos de intensidade com todas as fontes.", ""]
    lines = ["### Qual foi o erro de volume?", "",
             f'As oito séries têm {g["n"]} pares em comum, com {g["rain"]} chuvas e {g["heavy"]} fortes. '
             "O erro absoluto médio (MAE) e o viés (previsão menos medição) estão em mm. "
             "As colunas de chuva e de chuva forte usam apenas horas com esse volume medido.", "",
             "| Série | MAE geral | Viés geral | MAE com chuva | MAE nas fortes | Viés nas fortes |",
             "|---|---:|---:|---:|---:|---:|"]
    for name in ("path", "point", *CORE, "wn3_p50", "wn3_mean"):
        m = r["intensity"][name]
        lines.append(f'| {LABELS[name]} | {fmt(m["mae"], 3)} | {fmt(m["bias"], 3)} | '
                     f'{fmt(m["rain"]["mae"], 3)} | {fmt(m["heavy"]["mae"], 3)} | '
                     f'{fmt(m["heavy"]["bias"], 3)} |')
    dry = fmt(r["intensity"]["path"]["always_dry_mae"], 3)
    return lines + ["", f'Prever sempre zero daria MAE de {dry} mm e perderia todas as chuvas. '
                    "A frequência de horas secas afeta muito o erro geral.", ""]


def _signals(r):
    lines = ["### O que mudaria ao acrescentar ou trocar um sinal?", "",
             "Resgates são ocorrências sinalizadas só pelo WeatherNext 3. Falsos extras são os novos "
             "falsos avisos ao aceitar qualquer um dos dois sinais. Ao trocar a referência pelo WeatherNext 3, "
             "perdem-se os acertos exclusivos da referência e evitam-se seus falsos exclusivos. "
             "A coluna Nenhum conta ocorrências perdidas pelos dois.", "",
             "| mm em 1 h | WN3 | Referência | Pares | Ocorrências | Resgates | Falsos extras | "
             "Perdas na troca | Falsos evitados | Nenhum |",
             "|---|---|---|---:|---:|---:|---:|---:|---:|---:|"]
    for event, label in EVENTS.items():
        groups = r["events"][event]["contrasts"]
        for source, title in (("wn3_p50", "P50"), ("wn3_p75", "P75"), ("wn3_p90", "P90")):
            bases = ["app30", "point", "either_app", "equal", "any_member"] if source == "wn3_p90" else ["app30"]
            for base in bases:
                m = groups[source].get(base)
                if not m:
                    continue
                ref = "P90 dos três conjuntos" if base == "equal" else LABELS[base]
                lines.append(f'| {label} | {title} | {ref} | {m["n"]} | {m["events"]} | {m["rescued"]} | '
                             f'{m["extra_false"]} | {m["lost"]} | {m["avoided_false"]} | {m["neither"]} |')
    return lines + ["", "Cada linha compara a mesma estação e hora. O Caminho usa a chance arquivada "
                    "para cada evento. O Ponto usa o volume best_match. Caminho ou Ponto aceita um sinal de "
                    "qualquer dos dois. Os percentis e cada membro são "
                    "comparados com o limite em mm. Qualquer membro considera o máximo dos três conjuntos "
                    "completos. As regras de aviso no celular podem diferir.", ""]


def _ranges(r):
    lines = ["### Em que faixas os eventos apareceram?", "",
             "Os cinco percentis só delimitam faixas nominais de excedência. Por exemplo, se P75 fica "
             "abaixo do limite e P90 o alcança, a faixa é de 10% a 25% sob quantis exatos. Arredondamento e "
             "interpolação podem afetar esses limites. A frequência é a fração efetivamente medida no grupo.", "",
             "| mm em 1 h | Faixa nominal WN3 | Pares | Ocorrências | Frequência medida |", "|---|---|---:|---:|---:|"]
    for event, label in EVENTS.items():
        for b in r["events"][event]["bounds"]:
            lines.append(f'| {label} | {b["low_pct"]}–{b["high_pct"]}% | {b["n"]} | {b["events"]} | '
                         f'{pct(b["frequency"])} |')
    return lines + [""]


def _distribution(r):
    g = r["ensemble_support"]
    a = r["wn3"]["p10_p90"]
    lines = ["### Como se distribuem os volumes?", "",
             f'Nos {r["common_n"]} pares, P10–P90 do WeatherNext 3 incluiu {pct(a["coverage"])} '
             f'das medições e {a["heavy_inside"]} de {a["heavy_n"]} fortes. '
             "O P90 pode sinalizar 6 mm e ainda ficar abaixo do volume medido. "
             "Faixas largas e zeros repetidos podem elevar a cobertura.", "",
             f'Os três conjuntos completos coincidiram com os cinco percentis em {g["n"]} pares, '
             f'com {g["rain"]} chuvas e {g["heavy"]} fortes.']
    if not g["n"]:
        return lines + [""]
    lines += ["", "A tabela usa apenas essa interseção. Os valores P10 a P90 são perdas quantílicas "
              "médias em mm, menores quando o quantil descreve melhor os dados. A faixa P10–P90 inclui "
              "os extremos. A mistura atribui um terço a cada família e divide sua parcela entre seus membros.", "",
              "| Família | P10 | P25 | P50 | P75 | P90 | Cobertura P10–P90 | Largura média (mm) | Fortes dentro |",
              "|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for name in ("wn", "equal", *ENSEMBLES):
        m = r["distributions"][name]
        a = m["p10_p90"]
        heavy = f'{a["heavy_inside"]}/{a["heavy_n"]}' if a["heavy_n"] else "—"
        losses = " | ".join(fmt(m["pinball_mm"][f"p{q}"], 3) for q in LEVELS)
        lines.append(f'| {LABELS[name]} | {losses} | {pct(a["coverage"])} | {fmt(a["width_mm"], 3)} | {heavy} |')
    return lines + [""]


def _cases(r):
    cases = r["heavy_cases"]
    if not cases:
        return []
    lines = ["### Chuvas fortes mais recentes", "",
             "Sinais para 6 mm em uma hora. O traço indica dado ausente. Horas vizinhas podem ser do mesmo episódio.", "",
             "| Fim UTC | Estação | Medido (mm) | Caminho ≥ 30% | Ponto | Algum membro | WN3 P90 |",
             "|---|---|---:|---:|---:|---:|---:|"]
    for case in reversed(cases[-12:]):
        flags = " | ".join({True: "sim", False: "não", None: "—"}[case[k]]
                           for k in ("app30", "point", "any_member", "wn3_p90"))
        lines.append(f'| {case["end"][:13].replace("T", " ")}h | {case["site"]} | '
                     f'{fmt(case["observed_mm"], 2)} | {flags} |')
    return lines + [""]


def _section(r):
    g, a = r["common"], r["measured"]
    if not a["n"]:
        return ["Ainda sem medições elegíveis. O desempenho continua indeterminado.", ""]
    lines = [f'Desde {r["since"]}, {g["n"]} de {a["n"]} medições entraram com os dois volumes abertos '
             f'e os cinco percentis. Foram {r["sites"]} estações e {r["hours"]} horas distintas. '
             f'A amostra inclui {g["rain"]} de {a["rain"]} chuvas e **{g["heavy"]} de {a["heavy"]} fortes**.', ""]
    if not g["n"]:
        return lines + ["Ainda sem pares completos. O desempenho continua indeterminado.", ""]
    return lines + _signals(r) + _volume(r) + _distribution(r) + _ranges(r) + _cases(r)


def _overview(r, label):
    c = r["events"]["heavy"]["contrasts"].get("wn3_p90", {}).get("app30")
    if not c:
        return f'| {label} | — | — | — | — | — |'
    return (f'| {label} | {c["n"]} | {c["events"]} | {c["rescued"]} | '
            f'{c["extra_false"]} | {c["neither"]} |')


def _transfer(t):
    lines = [f'**Somar GFS Seamless ajuda?** Janelas completas em {t["complete_windows"]["n"]} pares. '
             f'Faltou pelo menos uma hora do GFS em {t["missing_windows"]}.']
    if not t["rain"]["n"] and not t["heavy5"]["n"]:
        return lines + ["Ainda sem pares para comparar as três previsões.", ""]
    lines += ["", "Cada grupo usa as mesmas estações e horas para as três previsões. Quanto menor o escore "
              "de Brier, menor o erro quadrático médio das probabilidades.", "",
              "| Evento | Previsão | Corte | Pares | Eventos | Acertos de chuva | Falsos | Perdas | Brier |",
              "|---|---|---:|---:|---:|---:|---:|---:|---:|"]
    for key, label in (("rain", "Chuva"), ("heavy5", "Forte · 5%"), ("heavy30", "Forte · 30%")):
        z = t[key]
        if not z["n"]:
            continue
        for source, title, metrics, cutoff in (
                ("path", "Caminho", z["vs_path"]["reference"], z["vs_path"]["reference_cutoff"]),
                ("wn3", "WN3", z["vs_wn3"]["reference"], z["vs_wn3"]["reference_cutoff"]),
                ("combined", "GFS Seamless + WN3", z["vs_wn3"]["combined"], z["vs_wn3"]["cutoff"])):
            lines.append(f'| {label} | {title} | {pct(cutoff)} | {z["n"]} | {z["events"]} | '
                         f'{metrics["hits"]} | {metrics["false_alarms"]} | {metrics["misses"]} | '
                         f'{fmt(z["brier"][source], 6)} |')
    return lines + [""]


def _direct(d):
    lines = ["#### Os cinco métodos nas mesmas estações e horas", "",
             f'Esta comparação exige recibo e fotografia aberta registrados a partir de {d["start"]}. '
             'Aplicamos ao GFS Seamless o ajuste treinado com o GFS da NOAA, usando o volume da hora e '
             'o pico de cinco horas. A combinação acrescenta a média do WeatherNext 3.', ""]
    if not d["opportunities"]:
        cuts = d["scores"]
        return lines + [f'Ainda sem recibos com prazo vencido neste período. Os cortes são '
                        f'{pct(cuts["path"]["cutoff"])} para os dois aplicativos, '
                        f'{pct(cuts["gfs"]["cutoff"])} para o GFS, {pct(cuts["wn3"]["cutoff"])} '
                        f'para o WeatherNext 3 e {pct(cuts["combined"]["cutoff"])} para a combinação.', ""]
    lines += [f'As cinco previsões e a medição estavam disponíveis em {d["n"]} de '
              f'{d["opportunities"]} pares de estação e hora com recibo já verificável.', ""]
    if d["opportunities"] > d["n"]:
        labels = (("not_confirmed", "recibo sem confirmação"), ("no_snapshot", "sem fotografia"),
                  ("before_start", "fotografia anterior ao marco"), ("no_gauge", "sem medição"),
                  ("no_path_probability", "sem chance do Caminho"),
                  ("no_point_probability", "sem chance do Ponto"),
                  ("no_gfs_window", "janela do GFS incompleta"))
        lines += ["Exclusões por primeira causa · " + " · ".join(
            f'{label} ({d["excluded"][key]})' for key, label in labels if d["excluded"].get(key)), ""]
    if not d["n"]:
        return lines + ["Ainda sem pares para comparar os cinco métodos.", ""]
    stations = "uma estação" if d["stations"] == 1 else f'{d["stations"]} estações'
    hours = "uma hora" if d["hours"] == 1 else f'{d["hours"]} horas distintas'
    lines += [f'A amostra abrange {stations} e {hours}. Em {d["events"]} de {d["n"]} pares choveu '
              'pelo menos 0,2 mm. A linha do Ponto aplica a chance original, sem recalibração, '
              'a esse mesmo desfecho.', "",
              "| Método | Corte | Acertos de chuva | Falsos | Perdas | Brier |",
              "|---|---:|---:|---:|---:|---:|"]
    for source, label in (("path", "Caminho aberto"), ("point", "Ponto · transferência"),
                          ("gfs", "GFS Seamless · ajuste NOAA"), ("wn3", "WeatherNext 3 calibrado"),
                          ("combined", "GFS Seamless + WeatherNext 3")):
        row = d["scores"][source]
        lines.append(f'| {label} | {pct(row["cutoff"])} | {row["hits"]} | {row["false_alarms"]} | '
                     f'{row["misses"]} | {fmt(row["brier"], 6)} |')
    p = d["point_native"]
    return lines + ["", f'**Ponto no critério original de mais de 0,1 mm.** Na mesma amostra, '
                    f'as definições de chuva discordaram em {p["different_labels"]} de {p["n"]}. '
                    f'O corte de {pct(p["cutoff"])} resultou nas seguintes contagens de acertos de chuva '
                    f'({p["hits"]}), falsos ({p["false_alarms"]}) e perdas ({p["misses"]}). '
                    f'O Brier para esse desfecho foi {fmt(p["brier"], 6)}.', ""]


def _shadow(r):
    lines = ["### O ajuste congelado do WeatherNext 3 reduziria os dois erros?", "",
             f'O teste exige que as duas previsões tenham sido registradas a partir de {r["start"]}. '
             "O piloto anterior fica separado. O WeatherNext 3 isolado usa a média e o percentil 90 de chuva. "
             "Os coeficientes foram estimados com dados de 2024–2025. Os cortes para chuva, escolhidos com dados "
             f'do primeiro semestre de 2026, são {pct(r["cutoff"])} para WN3 isolado e '
             f'{pct(r["transfer"]["cutoff"])} para a combinação.', "",
             "**Transferência exploratória.** O ajuste treinado com GFS da NOAA recebe aqui outro produto, "
             "o GFS Seamless do Open-Meteo. Combinamos a média do WN3 com o volume do GFS na hora e seu máximo "
             "entre duas horas antes e duas depois. As cinco previsões precisam estar completas no mesmo lote e "
             "estação. Exigimos que as cinco horas comecem depois da coleta, o que pode excluir os primeiros "
             "horários. O recibo não identifica o ciclo de emissão. A janela de até seis horas após a coleta "
             "difere dos prazos do treino.", "",
             "A chance de chuva forte é a chance de chuva multiplicada pela chance de atingir 6 mm se chover. "
             "Testamos o risco de chuva forte a 5% e 30% separadamente.", ""]
    if r["confirmed"]:
        lines += [f'De {r["confirmed"]} casos confirmados por estação e hora, {r["without_snapshot"]} '
                  f'ficaram sem previsão contemporânea dos apps. Em outros {r["without_gauge"]} faltou medição. '
                  "Cada comparação usa somente as horas com os dois sinais disponíveis.", ""]
    names = {"rain_vs_path30": "Chuva · Caminho a 30%"}
    for threshold in (5, 30):
        for source, label in (("path6", "Caminho a 30%"), ("path", "Caminho"), ("point", "Ponto")):
            names[f"heavy{threshold}_vs_{source}"] = f"Forte · {label}"
    for phase, title in (("forward", "Avaliação após a fixação da regra"), ("pilot", "Piloto anterior")):
        a = r[phase]
        if not a["n"]:
            if phase == "forward":
                lines += ["**Ainda sem pares após a fixação da regra.** O efeito nos avisos continua indeterminado.", ""]
            continue
        lines += [f'#### {title}', "",
                  f'{a["n"]} pares em {a["stations"]} estações e {a["hours"]} horas distintas, '
                  f'com {a["rain"]} chuvas, das quais {a["heavy"]} fortes.', "", *_transfer(a["transfer"]),
                  "**WeatherNext 3 isolado e sinais dos aplicativos.** Esta comparação também inclui horas sem "
                  "a janela completa do GFS.", "",
                  "| Referência | Corte WN3 | Pares | Eventos | Falsos da referência | Falsos WN3 | "
                  "Perdas da referência | Perdas WN3 |",
                  "|---|---:|---:|---:|---:|---:|---:|---:|"]
        for name, label in names.items():
            c = a["comparisons"][name]
            if not c["n"]:
                lines.append(f'| {label} | {pct(c["cutoff"])} | 0 | — | — | — | — | — |')
                continue
            old, new = c["reference"], c["wn3"]
            lines.append(f'| {label} | {pct(c["cutoff"])} | {c["n"]} | {c["events"]} | '
                         f'{old["false_alarms"]} | {new["false_alarms"]} | {old["misses"]} | {new["misses"]} |')
        lines.append("")
    if "direct" in r:
        lines += _direct(r["direct"])
    region = r["regional"]
    lines += ["#### O ajuste regional melhora a previsão de chuva?", "",
              f'Previsões novas desde {region["start"]}. Cada linha usa os mesmos locais e horas '
              'para as duas regras. As diferenças são do regional menos o nacional. '
              'O JSON mostra também as cinco regiões quando há medições.', "",
              "| Fonte | Pares | Chuvas | Δ falsos | Δ perdas | Δ Brier |",
              "|---|---:|---:|---:|---:|---:|"]
    for k, label in (("wn3", "WeatherNext 3"), ("mean", "WeatherNext 3 e GFS Seamless")):
        row = region["all"][k]
        if row["n"]:
            lines.append(f'| {label} | {row["n"]} | {row["events"]} | {row["delta_false"]:+d} | '
                         f'{row["delta_misses"]:+d} | {fmt(row["delta_brier"],6)} |')
        else:
            lines.append(f"| {label} | 0 | — | — | — | — |")
    lines.append("")
    return lines + ["Caminho a 30% usa a probabilidade arquivada de cada evento. As outras referências reproduzem "
                    "os sinais de intensidade dos dois apps com fontes abertas na estação. Uma pancada breve pode "
                    "gerar um sinal forte e acumular menos de 6 mm na hora. O ensaio não inclui Google Weather, GPS "
                    "ou sons da navegação. O JSON separa a combinação por horário de início do intervalo "
                    "(faixas de seis horas em UTC) e pela antecedência entre a disponibilidade das duas previsões "
                    "e o início da hora avaliada.", ""]


def markdown(result):
    v, h = result["verified"], result["retrospective"]
    b = v["blocks"]
    receipts = (f'Recibos com prazo vencido ({b["mature_receipts"]}) distribuídos por blocos '
                f'idênticos ({b["verified"]}), alterados ({b["changed"]}), incompletos ({b["incomplete"]}) '
                f'e sem histórico ({b["missing_history"]}).' if b["mature_receipts"]
                else "Nenhum recibo atingiu o prazo de verificação.")
    return "\n".join([
        "# O que o WeatherNext 3 acrescenta à detecção de chuva?", "",
        f'Corte exclusivo em {result["as_of"]}. Chuva significa pelo menos 0,2 mm na hora e chuva forte, '
        "pelo menos 6 mm. As duas análises podem conter as mesmas estações e horas. Não some seus totais. "
        "São diagnósticos exploratórios, sem treinamento, escolha de pesos ou alteração de avisos.", "",
        "**Chuva forte.** O que mudaria se aceitássemos um sinal do P90 a partir de 6 mm, além dos avisos "
        "simulados do Caminho a partir de 30%? O traço indica ausência de pares.", "",
        "| Origem do WeatherNext 3 | Pares | Fortes medidas | Novos acertos | Novos falsos | Ainda perdidas |",
        "|---|---:|---:|---:|---:|---:|",
        _overview(v, "Consulta antecipada confirmada"), _overview(h, "Histórico posterior"), "",
        "## Consulta antecipada com recibo confirmado", "",
        f'{receipts} Há {b["pending"]} recibos pendentes e {b["missing_receipt"]} tentativas sem recibo. '
        f'As tentativas maduras abrangem {v["opportunities"]} combinações de estação e hora.', "",
        *wn_verified.history_status(b, result["counts"]),
        "**Risco de viés de seleção.** A mudança de um único campo em uma das dez estações elimina o bloco. "
        "Isso pode favorecer tempo estável. O relógio do coletor não certifica a emissão do fornecedor. "
        "A decisão aberta precisa estar a até 30 minutos do recibo.", "",
        *(_shadow(v["shadow"]) if "shadow" in v else []),
        *(_section(v) if v["measured"]["n"] else []),
        "## Histórico retrospectivo", "",
        "**Emissão desconhecida.** O histórico chegou pelo menos uma hora após o fim do intervalo. "
        "A comparação com previsões abertas anteriores à hora não demonstra ganho em tempo real.", "",
        *_section(h),
        "[Dados, recortes por rede, região, antecedência e versão](wn_skill.json) · "
        "[Método](https://github.com/antrologos/tempo-no-caminho/blob/main/lab/CONTRIBUICAO.md) · "
        "[Recibos e comparação de volumes](external.md)", "",
        "Medições provisórias do Cemaden e complemento NOAA GHCNh. " + result["notice"], ""])
