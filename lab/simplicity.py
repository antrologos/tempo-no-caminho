"""Compara conjuntos e revisões da chuva em estações públicas, só na exploração."""
from __future__ import annotations

import argparse
from collections import defaultdict
from pathlib import Path
from statistics import median

from . import extremes as ex, paired_sources as paired, shadow, sources as s
from .collect import HOUR, atomic, encode
from .science.archive import ENSEMBLES, utc
from .science.metrics import Scores

NAMES = {k: paired.LABELS[k].split(" ·")[0] for k in ENSEMBLES}
LABELS = {"app": "Previsão original", "dry": "Sempre seco", "equal": "Média dos três",
          **NAMES, **{"without_"+k: "Média sem "+name for k, name in NAMES.items()}}


def variants(p, members):
    """Retirar uma família da média simples, mantendo o conjunto completo de casos."""
    if p is None or members is None or len(members) != 3 or None in members:
        return {}
    values = dict(zip(ENSEMBLES, members))
    return dict(app=p, dry=0, equal=sum(members)/3, **values,
                **{"without_"+k: sum(v for name, v in values.items() if name != k)/2
                   for k in ENSEMBLES})


def history(data, since, cutoff):
    files, panels, obs, counts = shadow.records(data, since, cutoff)
    series = defaultdict(list)
    # Uma chamada por lote preserva as rodadas anteriores sem abrir mão das
    # verificações de manifesto, instante de geração, origem e membros.
    for batch in files["forecasts"]:
        native = None
        for meta, row, end, _ in ex.selected({"forecasts": [batch]}, panels,
                data.parent/"benchmarks", shadow.SITES, since, cutoff, counts):
            point = row["point"]
            site = shadow.SITES[point]
            mm, _ = paired.measured(obs, point, site["network"], end, site)
            if mm is None:
                continue
            if native is None:
                native = shadow.native(batch, counts)
            pp = native.get((point, row["end"]))
            values = {}
            for task in shadow.TASKS:
                info = shadow.features(row, task, pp, batch[0])
                values[task] = (info["p"], info["members"]) if info else (None, None)
            series[point, end, mm].append((batch[0], utc(meta["generated_at"]), meta["engine"], values))
    # Nunca substituir por outra rodada se a primeira ou a última tiver lacuna.
    for records in series.values():
        records.sort(key=lambda r: r[0])
        if len({r[0] for r in records}) != len(records):
            raise ValueError("Rodadas duplicadas na mesma estação, hora e instante de decisão")
    return series


def compare(series, task, *, common=False):
    scores = {key: Scores(ex.ALERT) for key in LABELS}
    first, last = Scores(ex.ALERT), Scores(ex.ALERT)
    changes = dict(false_removed=0, false_added=0, recovered=0, lost=0)
    lead0, lead1, gaps = [], [], []
    hours, points = set(), set()
    revised = engine_changes = 0
    for (point, end, mm), records in series.items():
        observed = shadow.outcome("rain" if common else task, mm)
        initial, final = records[0], records[-1]
        p, members = final[3][task]
        if not common:
            for label, v in variants(p, members).items():
                scores[label].add(v, observed)
        if len(records) < 2:
            continue
        revised += 1
        q = initial[3][task][0]
        if p is None or q is None or final[1] <= initial[1]:
            continue
        if common and any(r[3][app][0] is None for r in (initial, final) for app in ("rain", "point")):
            continue
        first.add(q, observed)
        last.add(p, observed)
        points.add(point)
        hours.add(end)
        engine_changes += initial[2] != final[2]
        lead0.append((end-HOUR-initial[1])/HOUR)
        lead1.append((end-HOUR-final[1])/HOUR)
        gaps.append((final[1]-initial[1])/HOUR)
        if q < ex.ALERT <= p:
            changes["recovered" if observed else "false_added"] += 1
        if p < ex.ALERT <= q:
            changes["lost" if observed else "false_removed"] += 1
    updates = dict(repeated=revised, n=first.n, stations=len(points), hours=len(hours),
                   events=first.tp+first.fn, engine_changes=engine_changes,
                   first=ex.metrics(first), latest=ex.metrics(last), changes=changes,
                   first_lead_median_h=median(lead0) if gaps else None,
                   latest_lead_median_h=median(lead1) if gaps else None,
                   min_gap_h=min(gaps, default=None), within_3h=sum(t <= 3 for t in gaps))
    if common:
        return updates
    return dict(ablation={k: ex.metrics(v) for k, v in scores.items()}, updates=updates)


def evaluate(data, clock=s.now):
    cutoff = min(clock(), shadow.LOCK)
    since = min(cutoff, max(ex.LAUNCH, cutoff-30*24*HOUR))
    series = history(data, since, cutoff)
    stable = {k: v for k, v in series.items() if len(v) >= 2 and v[0][2] == v[-1][2]}
    recent = {k: v[-2:] for k, v in series.items()
              if len(v) >= 2 and 0 < (v[-1][1]-v[-2][1])/HOUR <= 3}
    return dict(schema=1, publish_allowed=False, status="exploratory_only", since=s.iso(since),
                as_of=s.iso(cutoff), lock=s.iso(shadow.LOCK), measured=len(series),
                tasks={k: compare(series, k) for k in shadow.TASKS},
                same_engine={k: compare(stable, k, common=True) for k in ("rain", "point")},
                recent_updates={k: compare(recent, k, common=True) for k in ("rain", "point")},
                common_updates={k: compare(series, k, common=True) for k in ("rain", "point")})


def markdown(result):
    def line(label, stats):
        return (f'| {label} | {stats["n"]} | {paired.fmt(stats["brier"], 5)} | {stats["hits"]} | '
                f'{stats["false_alarms"]} | {stats["misses"]} | {stats["correct_negatives"]} |')

    header = ["| Previsão | Pares | Brier | Acertos de chuva | Falsos | Perdas | Seco correto |",
              "|---|---:|---:|---:|---:|---:|---:|"]
    lines = ["# Chuva por hora · modelos e atualizações", "",
             f'De {result["since"]} até {result["as_of"]}. Foram {result["measured"]} pares de '
             "estação e hora com medição. Ensaio exploratório com as fontes abertas. "
             "Os avisos simulados usam chance de pelo menos 30%. Brier menor indica erro menor.", "",
             "## O que muda ao atualizar?", "",
             "A primeira e a última rodada precisam ter chances dos dois aplicativos nos mesmos "
             "locais e horas. Aqui usamos chuva de pelo menos 0,2 mm para ambos os aplicativos. "
             "A comparação usa a chance original do Ponto sem ajuste.", "", *header]
    for key, app in (("rain", "Caminho"), ("point", "Ponto")):
        row = result["common_updates"][key]
        lines += [line(app+" · primeira", row["first"]), line(app+" · última", row["latest"])]
    row = result["common_updates"]["rain"]
    stable = result["same_engine"]["rain"]
    recent = result["recent_updates"]["rain"]
    lines += ["", f'{row["events"]} ocorrências em {row["stations"]} instrumentos e {row["hours"]} '
              f'horários distintos. Em {row["engine_changes"]} pares também mudou a assinatura do '
              f'código do Caminho. Só {stable["n"]} pares mantiveram a mesma assinatura. '
              "Não podemos atribuir toda diferença à chegada de dados mais recentes.", "",
              f'Antecedência mediana de {paired.fmt(row["first_lead_median_h"], 2)} h na primeira '
              f'rodada e de {paired.fmt(row["latest_lead_median_h"], 2)} h na última. '
              f'Em {recent["n"]} pares, as duas últimas rodadas ficaram a até três horas de distância. '
              "O teste não determina com que frequência consultar uma API.", "",
              "## Comparação dentro de cada aplicativo", "",
              "Cada tabela usa a última rodada e exige as três famílias completas. "
              "A retirada de uma família altera só a média simples dos conjuntos. "
              "O cálculo original fica intacto. Abaixo de cada tabela, a comparação entre "
              "rodadas exige duas chances do aplicativo e pode ter outra cobertura."]
    for key, title in shadow.TASKS.items():
        task = result["tasks"][key]
        r = task["updates"]
        change = r["changes"]
        lines += ["", "### "+title, "", *header,
                  *(line(name, task["ablation"][k]) for k, name in LABELS.items()), "",
                  f'Em {r["n"]} pares com duas chances, a última rodada removeu '
                  f'{change["false_removed"]} sinais falsos e criou {change["false_added"]}. '
                  f'Recuperou {change["recovered"]} ocorrências e perdeu {change["lost"]} '
                  "que a primeira já indicava."]
    lines += ["", "Horas e estações próximas podem representar a mesma tempestade. "
              "Os resultados não autorizam alterar a previsão. Os dados do Cemaden são provisórios.", "",
              "[Detalhes por rodada](simplicity.json) · [Método e limitações]"
              "(https://github.com/antrologos/tempo-no-caminho/blob/main/lab/SIMPLICIDADE.md)", ""]
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=Path("lab/data"))
    parser.add_argument("--output", type=Path, default=Path("lab/reports"))
    parser.add_argument("--as-of", type=utc)
    args = parser.parse_args()
    result = evaluate(args.data, lambda: args.as_of or s.now())
    atomic(args.output/"simplicity.json", encode(result))
    atomic(args.output/"simplicity.md", markdown(result).encode("utf8"))
    print(result["measured"], "pares medidos")


if __name__ == "__main__":
    main()
