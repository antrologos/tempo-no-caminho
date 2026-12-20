"""Comparação prospectiva das fontes abertas na mesma estação, rodada e hora."""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import timedelta
from pathlib import Path

from . import extremes, operational as op, sources as s
from .collect import HOUR, atomic, encode
from .route_eval import measured, probability
from .science.archive import ENSEMBLES, batches, hour_matches, numeric, read_batch, utc
from .science.metrics import Scores, ratio

RAIN = ("path", "point", *ENSEMBLES, "equal")
HEAVY = ("path", *ENSEMBLES, "equal")
VOLUME = ("median", *op.MODELS)
CUTS = (.10, .25, .30, .60)
LABELS = {
    "path": "Caminho aberto", "point": "Ponto · chance", "equal": "Média dos três conjuntos",
    "median": "Mediana do Caminho", "best_match": "Ponto · volume",
    "ensemble_ecmwf_ifs025": "ECMWF · conjunto", "ensemble_gfs_seamless": "GFS · conjunto",
    "ensemble_icon_seamless": "ICON · conjunto", "ecmwf_ifs": "ECMWF",
    "gfs_seamless": "GFS", "icon_seamless": "ICON", "ukmo_seamless": "UKMO",
}


@dataclass(slots=True)
class Pair:
    mm: float
    rain: dict
    heavy: dict
    volume: dict
    code: int | None = None


def provider(batch, sites):
    """Somente o best_match do lote que originou a fotografia. Nunca buscar outra rodada."""
    values = {}
    for row in read_batch(batch, Counter()):
        if row["model"] != "best_match":
            continue
        end = utc(row["valid_at"])
        if not hour_matches(row, end, required=True) or end <= batch[0]:
            continue
        site = sites[row["point_id"]]
        if any(k in row and row[k] != site[k] for k in ("latitude", "longitude")):
            raise ValueError("coordenadas incompatíveis com o local solicitado")
        key = row["point_id"], end
        if key in values:
            raise ValueError("best_match repetido na mesma hora e lote")
        values[key] = row["values"]
    return values


def sample(row, models, mm, best):
    p = probability(best.get("provider_probability"))
    code = numeric(best.get("weather_code"), 0)
    code = int(code) if code is not None and code <= 99 and int(code) == code else None
    app = row["app"]
    if numeric(best.get("precipitation_mm"), 0) != models.get("best_match"):
        raise ValueError("volume best_match incompatível com o lote de origem")
    rain = {key: probability(row["rain"].get(key)) for key in (*ENSEMBLES, "equal")}
    heavy = {key: probability(row["heavy"].get(key)) for key in (*ENSEMBLES, "equal")}
    volumes = {key: numeric(models.get(key), 0) for key in op.MODELS}
    return Pair(mm, dict(rain, path=probability(app.get("pop")), point=p),
                dict(heavy, path=probability(app.get("p6"))),
                dict(volumes, median=numeric(app.get("median"), 0)), code)


def discrimination(groups):
    """AUC-ROC com meio crédito em empate e precisão média sem dividir empates."""
    positives = sum(wet for dry, wet in groups.values())
    negatives = sum(dry for dry, wet in groups.values())
    if not (positives and negatives):
        return dict(roc_auc=None, average_precision=None)
    tp = fp = concordance = precision = 0
    for value in sorted(groups, reverse=True):
        dry, wet = groups[value]
        concordance += dry * (tp + wet / 2)
        tp += wet
        fp += dry
        precision += wet * tp / (tp + fp)
    return dict(roc_auc=concordance / (positives * negatives),
                average_precision=precision / positives)


def confusion(hits, false, wet, n):
    return dict(n=n, alerts=hits + false, hits=hits, false_alarms=false, misses=wet - hits,
                correct_negatives=n - wet - false, detection=ratio(hits, wet),
                false_alarm_ratio=ratio(false, hits + false))


def chances(pairs):
    """Valores já filtrados para uma única amostra com o mesmo alvo observado."""
    grouped = defaultdict(lambda: [0, 0])
    scores = Scores(extremes.ALERT)
    for p, y in pairs:
        scores.add(p, y)
        grouped[p][int(y)] += 1
    n, wet = scores.n, scores.tp + scores.fn
    s0 = scores.summary()
    flags = {}
    for cut in CUTS:
        tp = sum(w for p, (_, w) in grouped.items() if p >= cut)
        fp = sum(d for p, (d, _) in grouped.items() if p >= cut)
        flags[str(int(100 * cut))] = confusion(tp, fp, wet, n)
    rate = ratio(wet, n)
    return dict(n=n, events=wet, event_rate=rate, brier=s0["brier"],
                probability_bias=s0["mean_probability_bias"],
                calibration_gap=s0["absolute_calibration_gap"], bins=s0["reliability"],
                zero=dict(n=sum(grouped.get(0, (0, 0))), events=grouped.get(0, (0, 0))[1]),
                baseline_brier=dict(always_dry=rate, always_wet=ratio(n - wet, n),
                                    sample_rate=rate * (1-rate) if n else None),
                cuts=flags, **discrimination(grouped))


def amounts(pairs):
    score, dry = Scores(), Scores()
    rain, heavy = Scores(.5), Scores(.5)
    for value, mm in pairs:
        score.add(value, mm)
        dry.add(0, mm)
        rain.add(int(value >= .2), int(mm >= .2))
        heavy.add(int(value >= 6), int(mm >= 6))
    result = score.summary()

    def binary(group):
        return confusion(group.tp, group.fp, group.tp + group.fn, group.n)

    return dict(n=score.n, mae=result["mae"], bias=result["bias"],
                always_dry_mae=dry.summary()["mae"], rain=binary(rain), heavy=binary(heavy))


def compare(rows, metric, names):
    """O conjunto completo permite comparação horizontal. Pares isolados têm base própria."""
    def score(view, key):
        if metric == "volume":
            return amounts((r.volume[key], r.mm) for r in view)
        threshold = .2 if metric == "rain" else 6
        return chances((getattr(r, metric)[key], r.mm >= threshold) for r in view)

    reference = names[0]
    complete = [row for row in rows if all(getattr(row, metric).get(k) is not None for k in names)]
    common = {k: score(complete, k) for k in names}
    available, paired = {}, {}
    for k in names:
        usable = [r for r in rows if getattr(r, metric).get(k) is not None]
        available[k] = len(usable)
        if k != reference:
            joint = [r for r in usable if getattr(r, metric).get(reference) is not None]
            paired[k] = {key: score(joint, key) for key in (reference, k)}
    return dict(common=common, common_n=len(complete), available=available, paired=paired)


def audit(rows):
    path = [r for r in rows if r.rain.get("path") is not None]
    point = [r for r in rows if r.rain.get("point") is not None]
    errors = [r for r in path if r.rain["path"] >= extremes.ALERT and r.mm < .2]
    shared = [r for r in errors if r.rain.get("point") is not None]
    overlap = dict(path_false=len(errors), point_available=len(shared),
                   point_alert_30=sum(r.rain["point"] >= .30 for r in shared),
                   point_probable_60=sum(r.rain["point"] >= .60 for r in shared),
                   point_native_wet=sum(r.mm > .1 for r in shared),
                   point_native_false_30=sum(r.rain["point"] >= .30 and r.mm <= .1 for r in shared))
    # Reproduzir apenas a indicação de intensidade pelo volume ou código do Ponto.
    # Não inferir ausência de sinal se faltar um dos dois insumos.
    intensity, path_shared, point_shared = Scores(.5), Scores(extremes.ALERT), Scores(.5)
    for r in rows:
        value = r.volume.get("best_match")
        if value is not None and r.code is not None:
            signal = int(value >= 6 or r.code in (65, 67, 82))
            intensity.add(signal, int(r.mm >= 6))
            if r.heavy.get("path") is not None:
                path_shared.add(r.heavy["path"], int(r.mm >= 6))
                point_shared.add(signal, int(r.mm >= 6))
    native = dict(path=chances((r.rain["path"], r.mm >= .2) for r in path),
                  point=chances((r.rain["point"], r.mm > .1) for r in point),
                  point_intensity=confusion(intensity.tp, intensity.fp, intensity.tp+intensity.fn, intensity.n))
    heavy = compare(rows, "heavy", HEAVY)
    heavy["intensity_pair"] = {k: confusion(g.tp, g.fp, g.tp+g.fn, g.n)
                               for k, g in (("path", path_shared), ("point", point_shared))}
    heavy["path_all"] = chances((r.heavy["path"], r.mm >= 6) for r in rows if r.heavy.get("path") is not None)
    return dict(native=native, overlap=overlap, target_disagreements=sum(.1 < r.mm < .2 for r in rows),
                rain=compare(rows, "rain", RAIN), heavy=heavy,
                volume=compare(rows, "volume", VOLUME))


def evaluate(data, archive, clock=s.now, days=30):
    cutoff = clock()
    since = min(cutoff, max(extremes.LAUNCH, cutoff - timedelta(days=days)))
    counts = Counter()
    files, panels = batches(data, since - 72*HOUR, cutoff, counts)
    sites = {p["point_id"]: dict(p, network=op.NETWORK[panel.name])
             for panel in (s.STATIONS, s.CEMADEN) for p in s.read_panel(panel)}
    obs = op.observations(files, panels, sites, since, cutoff, counts)
    by_signature = {b[2]["sha256"]: b for b in files["forecasts"]}
    previous, values = None, None
    rows, stations, hours = [], set(), set()
    versions, channels = Counter(), Counter()
    for meta, row, end, models in extremes.selected(files, panels, archive, sites, since, cutoff, counts):
        counts["selected"] += 1
        point = row["point"]
        site = sites[point]
        mm, channel = measured(obs, point, site["network"], end, site)
        if mm is None:
            continue
        # selected é ordenado por lote. Manter só um índice de best_match em memória.
        if previous != meta["input"]:
            previous = meta["input"]
            values = provider(by_signature[previous], sites)
        rows.append(sample(row, models, mm, values.get((point, end), {})))
        stations.add(point)
        hours.add(end)
        versions[meta["release"]] += 1
        channels[channel] += 1
    return dict(schema=1, status="descriptive_only", publish_allowed=False,
                since=s.iso(since), as_of=s.iso(cutoff), measured=len(rows),
                stations=len(stations), unique_hours=len(hours), versions=versions, channels=channels,
                selected=counts["selected"], **audit(rows))


def fmt(number, digits=4):
    return "—" if number is None else f"{number:.{digits}f}".replace(".", ",")


def pct(number):
    return "—" if number is None else fmt(100*number, 1) + "%"


def result_row(label, score):
    return (f'| {label} | {score["n"]} | {score["alerts"]} | {score["hits"]} | '
            f'{score["false_alarms"]} | {score["misses"]} | {score["correct_negatives"]} |')


def markdown(report):
    labels = ("| Regra simulada | Pares | Avisos | Acertos com chuva | Falsos avisos | Perdas | Acertos sem chuva |",
              "|---|---:|---:|---:|---:|---:|---:|")
    native, overlap = report["native"], report["overlap"]
    lines = ["# Comparação de chuva nas mesmas estações e horários", "",
             f'De {report["since"]} até {report["as_of"]} em UTC. '
             f'Das {report["selected"]} previsões selecionadas, {report["measured"]} tinham medição válida. '
             f'Foram {report["stations"]} instrumentos e {report["unique_hours"]} horários distintos.', "",
             "Cada par reúne uma previsão arquivada antes da hora e o volume medido na estação. "
             "Os avisos abaixo são simulações. A tela dos aplicativos pode considerar outros riscos e fontes. "
             "As leituras do Cemaden são provisórias.", "",
             "## Quanto os dois cálculos coincidem?", "",
             f'Dos {overlap["path_false"]} falsos avisos simulados do Caminho aberto, '
             f'{overlap["point_available"]} tinham a chance da previsão principal do Ponto. '
             f'Nesse grupo, o Ponto chegou a 30% em {overlap["point_alert_30"]} casos '
             f'e a 60% em {overlap["point_probable_60"]}. '
             f'Pela definição de chuva do Ponto, {overlap["point_native_false_30"]} '
             "também seriam falsos avisos com corte em 30%.", "",
             "## Cada previsão com sua definição de chuva", "",
             "O Caminho aberto considera pelo menos 0,2 mm em uma hora. "
             "A fonte principal do Ponto usa mais de 0,1 mm. "
             f'As definições diferiram em {report["target_disagreements"]} medições. '
             "Os cortes de 25% e 60% delimitam as frases do Ponto sobre a chance. "
             "Os 30% servem de referência para comparação. Os grupos podem ter coberturas diferentes.", "",
             *labels]
    for key, cuts in (("path", (30, 60)), ("point", (25, 30, 60))):
        for cut in cuts:
            lines.append(result_row(f"{LABELS[key]} ≥ {cut}%", native[key]["cuts"][str(cut)]))
    lines += ["", "## Comparação direta com o mesmo critério", "",
              "A partir daqui, usamos pelo menos 0,2 mm para os dois cálculos, incluindo a chance original "
              "do Ponto sem ajuste. A tabela exige as duas chances na mesma rodada e medição.", "", *labels]
    direct = report["rain"]["paired"]["point"]
    intense = report["heavy"]["intensity_pair"]
    zero = report["heavy"]["path_all"]["zero"]
    for cut in ("30", "60"):
        for key in ("path", "point"):
            lines.append(result_row(f"{LABELS[key]} ≥ {cut}%", direct[key]["cuts"][cut]))
    lines += ["", f'Nos {direct["path"]["n"]} pares dessa comparação, o erro de probabilidade '
              f'(Brier) foi {fmt(direct["path"]["brier"])} para o Caminho e '
              f'{fmt(direct["point"]["brier"])} para o Ponto. Prever sempre tempo seco daria '
              f'{fmt(direct["path"]["baseline_brier"]["always_dry"])}.', "",
              "## Chuva forte · pelo menos 6 mm na hora", "",
              "O Caminho calcula uma chance para esse volume. O Ponto pode sinalizar intensidade pelo "
              "volume ou código meteorológico. São critérios distintos. As duas linhas exigem a chance do "
              "Caminho e os dois insumos do Ponto. A contagem de cenários GFS mostrada nos detalhes não dispara esse aviso.", "",
              *labels, result_row("Caminho · chance ≥ 30%", intense["path"]),
              result_row("Ponto · volume ≥ 6 mm ou código 65, 67 ou 82", intense["point"]), "",
              f'Entre todas as horas medidas com previsão do Caminho, {zero["n"]} tiveram chance '
              f'calculada de 0% para esse volume. Em {zero["events"]} delas a chuva atingiu o limite. '
              "Zero nos cenários disponíveis não exclui chuva forte.", "",
              "## Como ler as probabilidades", "",
              "Cada quadro exige todos os cálculos daquela comparação. A primeira coluna numérica mostra "
              "quantos valores a fonte tinha antes desse filtro. Brier menor indica menor erro. "
              "A área sob a curva ROC mede se horas com chuva recebem chances maiores que horas sem chuva. "
              "0,5 equivale à ordenação ao acaso. A precisão média resume a identificação de eventos raros. "
              "Compare-a com a frequência observada. Traço indica ausência de informação suficiente."]
    for metric, title, keys in (("rain", "≥ 0,2 mm", RAIN), ("heavy", "≥ 6 mm", HEAVY)):
        group = report[metric]
        ref = group["common"]["path"]
        bases = ref["baseline_brier"]
        lines += ["", "### " + title + " em uma hora", "",
                  f'{group["common_n"]} pares comuns. Frequência medida de {pct(ref["event_rate"])}. '
                  f'O Brier ao sempre prever tempo seco seria {fmt(bases["always_dry"])}. '
                  f'Usar a frequência da própria amostra resultaria em {fmt(bases["sample_rate"])}. '
                  "Essa última referência só fica conhecida depois das medições.", "",
                  "| Cálculo | Disponíveis | Brier | Área ROC | Precisão média | Falsos a 30% | Perdas a 30% |",
                  "|---|---:|---:|---:|---:|---:|---:|"]
        for k in keys:
            score = group["common"][k]
            flags = score["cuts"]["30"]
            lines.append(f'| {LABELS[k]} | {group["available"][k]} | {fmt(score["brier"])} | '
                         f'{fmt(score["roc_auc"])} | {pct(score["average_precision"])} | '
                         f'{flags["false_alarms"]} | {flags["misses"]} |')
    lines += ["", "## A chance prevista corresponde à frequência observada?", "",
              "Pares dos dois aplicativos com a mesma referência de pelo menos 0,2 mm. "
              "As faixas começam no limite inferior e terminam antes do superior. A última inclui 100%. "
              "Só aparecem faixas com dados. O JSON também detalha os conjuntos e a chuva forte.", "",
              "| Cálculo | Faixa | Pares | Chance média | Choveu em |",
              "|---|---:|---:|---:|---:|"]
    for k in ("path", "point"):
        for band in direct[k]["bins"]:
            low = round(band["lower"]*100)
            lines.append(f'| {LABELS[k]} | {low}–{low+10}% | {band["n"]} | '
                         f'{pct(band["mean_prediction"])} | {pct(band["frequency"])} |')
    volume = report["volume"]
    lines += ["", "## Previsões de volume", "",
              f'{volume["common_n"]} pares comuns com volumes de todas as fontes. '
              'Prever sempre 0 mm daria erro absoluto médio de '
              f'{fmt(volume["common"]["median"]["always_dry_mae"], 3)} mm. '
              "O viés é previsão menos medição. Os cortes físicos são aplicados ao volume. "
              "A mediana dos modelos do Caminho difere do volume condicionado à chuva.", "",
              "| Volume | Disponíveis | Erro absoluto médio em mm | Viés em mm | Falsos ≥ 0,2 | Perdas ≥ 0,2 | Falsos ≥ 6 | Perdas ≥ 6 |",
              "|---|---:|---:|---:|---:|---:|---:|---:|"]
    for k in VOLUME:
        row = volume["common"][k]
        lines.append(f'| {LABELS[k]} | {volume["available"][k]} | {fmt(row["mae"], 3)} | '
                     f'{fmt(row["bias"], 3)} | {row["rain"]["false_alarms"]} | {row["rain"]["misses"]} | '
                     f'{row["heavy"]["false_alarms"]} | {row["heavy"]["misses"]} |')
    base = "https://github.com/antrologos/tempo-no-caminho/blob/main/lab/"
    lines += ["", "Horas próximas podem compartilhar a mesma tempestade. Os aplicativos e as fontes "
              "também compartilham modelos. Os resultados não alteram pesos nem permitem escolher "
              "um vencedor com base em poucos episódios.", "",
              "A [comparação retrospectiva do WeatherNext 3](operational.md) usa volumes com emissão desconhecida. "
              "O [Google Weather](external.md) tem um teste de minutos com alvo próprio. "
              f'Consulte o [protocolo privado]({base}PROSPECTIVO.md) para outras comparações.', "",
              f'[Método e limitações]({base}PARES.md) · [Resultados agregados por fonte em JSON](paired.json) · '
              '[Casos extremos](extremes.md)', ""]
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=Path("lab/data"))
    parser.add_argument("--output", type=Path, default=Path("lab/reports"))
    parser.add_argument("--benchmarks", type=Path)
    parser.add_argument("--as-of", type=utc, help="Corte ISO 8601 com fuso, exclusivo")
    args = parser.parse_args()
    result = evaluate(args.data, args.benchmarks or args.data.parent/"benchmarks",
                      clock=lambda: args.as_of or s.now())
    atomic(args.output/"paired.json", encode(result))
    atomic(args.output/"paired.md", markdown(result).encode("utf8"))
    print(result["overlap"])


if __name__ == "__main__":
    main()
