"""Comparação retrospectiva de volumes arquivados. Sem rede, reprodução ou ajuste."""
from collections import Counter
from datetime import timedelta

from . import extremes, operational as op, paired_sources as paired, sources as s
from .collect import HOUR
from .route_eval import measured
from .science.archive import batches, hour_matches, numeric, read_batch, utc
from .science.metrics import ratio

LABELS = {"path": "Caminho aberto · mediana", "point": "Ponto aberto · best_match",
          "wn3_p50": "WeatherNext 3 · mediana (P50)", "wn3_mean": "WeatherNext 3 · média"}


def _history(files, panels, sites, counts):
    """Usar a mesma primeira resposta elegível para a mediana e a média."""
    batches_wn = [b for b in files["hindcasts"] if panels[b[2]["panel_sha256"]] in op.NETWORK]
    quantiles = op.historical(batches_wn, counts)
    result = {}
    for batch in batches_wn:
        network = op.NETWORK[panels[batch[2]["panel_sha256"]]]
        seen = set()
        for row in read_batch(batch, Counter()):
            point, end = row["point_id"], utc(row["valid_at"])
            key = point, end
            if utc(row["retrieved_at"])-end < HOUR or not hour_matches(row, end, required=True):
                continue
            if (key in seen or point not in sites or sites[point]["network"] != network
                    or any(k in row and row[k] != sites[point][k] for k in ("latitude", "longitude"))):
                raise ValueError("Identidade ou hora duplicada no histórico WeatherNext 3")
            seen.add(key)
            if key not in quantiles or key in result:
                continue
            values = row["values"]
            if [numeric(values.get(f"p{q}_mm"), 0) for q in (10, 25, 50, 75, 90)] == quantiles[key]:
                result[key] = quantiles[key][2], numeric(values.get("precipitation_mm"), 0)
    return result


def _events(mm):
    return dict(rain=sum(v >= .2 for v in mm), heavy=sum(v >= 6 for v in mm))


def _scores(rows):
    return {name: paired.amounts((r[name], r["mm"]) for r in rows)
            for name in LABELS if name != "wn3_mean" or (rows and all(r[name] is not None for r in rows))}


def report(data, cut):
    """Até 30 dias. Uma fotografia elegível por estação e hora, sem olhar o desfecho."""
    if cut.utcoffset() is None:
        raise ValueError("Corte sem fuso horário")
    cut = cut.astimezone(s.UTC)
    since = min(cut, max(extremes.LAUNCH, cut-timedelta(days=30)))
    counts = Counter()
    files, panels = batches(data, since-72*HOUR, cut, counts)
    sites = {p["point_id"]: dict(p, network=op.NETWORK[panel.name])
             for panel in (s.STATIONS, s.CEMADEN) for p in s.read_panel(panel)}
    obs = op.observations(files, panels, sites, since, cut, counts)
    history = _history(files, panels, sites, counts)
    available = {(point, end) for point, _, end in obs if point in sites and since <= end-HOUR and end < cut}
    gauges = {}
    for point, end in sorted(available):
        site = sites[point]
        mm, channel = measured(obs, point, site["network"], end, site)
        if mm is not None:
            gauges[point, end] = mm, channel

    selected = 0
    missing, channels, versions = Counter(), Counter(), Counter()
    rows, outside = [], []
    seen = set()
    for meta, row, end, models in extremes.selected(
            files, panels, data.parent/"benchmarks", sites, since, cut, counts):
        selected += 1
        key = row["point"], end
        if key not in gauges:
            continue
        mm, channel = gauges[key]
        seen.add(key)
        p50, mean = history.get(key, (None, None))
        point = numeric(models.get("best_match"), 0)
        if "volumes" in row and numeric(row["volumes"].get("best_match"), 0) != point:
            raise ValueError("Volume do Ponto divergente do lote original")
        values = dict(path=numeric(row["app"].get("median"), 0), point=point,
                      wn3_p50=p50, wn3_mean=mean)
        missing.update(k for k, v in values.items() if v is None)
        if any(values[k] is None for k in ("path", "point", "wn3_p50")):
            outside.append(mm)
            continue
        rows.append(dict(site=key[0], end=end, mm=mm, **values))
        channels[channel] += 1
        versions[meta["release"]] += 1

    first = since.replace(minute=0, second=0, microsecond=0)
    if first < since:
        first += HOUR
    hours = max(0, (cut-timedelta(microseconds=1)-first)//HOUR)
    n = len(rows)
    calendar = len(sites)*hours
    with_mean = [r for r in rows if r["wn3_mean"] is not None]
    return dict(schema=1, status="retrospective_only", publish_allowed=False,
                since=s.iso(since), as_of=s.iso(cut), counts=counts,
                calendar=calendar, calendar_coverage=ratio(n, calendar), measured_calendar=len(gauges),
                selected=selected, measured=len(seen), unmeasured=selected-len(seen),
                without_snapshot=len(gauges)-len(seen),
                events_without_snapshot=_events([v[0] for k, v in gauges.items() if k not in seen]),
                missing={name:missing[name] for name in LABELS}, events_outside_common=_events(outside),
                common_n=n, coverage=ratio(n, len(seen)), events=_events([r["mm"] for r in rows]),
                sites=len({r["site"] for r in rows}), hours=len({r["end"] for r in rows}),
                channels=channels, versions=versions, scores=_scores(rows),
                mean_n=len(with_mean), subset_with_mean=_scores(with_mean) if 0 < len(with_mean) < n else None)


def markdown(result):
    n = result["common_n"]
    lines = ["## WeatherNext 3 · comparação retrospectiva de chuva", "",
             "Comparamos volumes em milímetros para os mesmos pontos e intervalos de uma hora. "
             "Os dois aplicativos usam registros abertos anteriores à hora avaliada. "
             "O WeatherNext 3 veio do histórico do Open-Meteo pelo menos uma hora após o fim do intervalo. "
             "A emissão é desconhecida. Este teste não demonstra desempenho futuro.", "",
             f'De {result["calendar"]} combinações de estação e hora, {result["selected"]} tinham previsão '
             f'arquivada a tempo e {result["measured"]} dessas tinham medição válida. '
             f'Faltou o P50 em {result["missing"]["wn3_p50"]} dessas medições. '
             f'Os volumes do Caminho, do Ponto e o P50 permitem comparar **{n}** casos '
             f'({paired.pct(result["calendar_coverage"])} do calendário) em {result["sites"]} estações '
             f'e {result["hours"]} horas distintas. '
             'O Cemaden fornece leituras provisórias. O arquivo GHCNh pode complementar o INMET.', ""]
    if not n:
        return "\n".join(lines + ["Ainda sem pares completos para comparar erros ou sinais de chuva.", ""])
    lines += [f'Nos pares comuns houve {result["events"]["rain"]} ocorrências de pelo menos 0,2 mm, '
              f'das quais {result["events"]["heavy"]} atingiram 6 mm. '
              "O P50 é o volume mediano. Aplicamos os mesmos limites aos volumes, sem converter "
              "percentis em chances. Um falso sinal excede ou iguala o limite sem ocorrência medida. "
              "Uma perda é uma ocorrência medida sem sinal no volume.", "",
              "| Fonte | Erro absoluto médio (mm) | Falsos ≥ 0,2 | Perdas ≥ 0,2 | Falsos ≥ 6 | Perdas ≥ 6 |",
              "|---|---:|---:|---:|---:|---:|"]
    for name, score in result["scores"].items():
        rain, heavy = score["rain"], score["heavy"]
        lines.append(f'| {LABELS[name]} | {paired.fmt(score["mae"], 3)} | {rain["false_alarms"]} | '
                     f'{rain["misses"]} | {heavy["false_alarms"]} | {heavy["misses"]} |')
    dry = paired.fmt(result["scores"]["path"]["always_dry_mae"], 3)
    lines += ["", f'Prever sempre zero daria erro médio absoluto de {dry} mm e perderia '
              f'todas as {result["events"]["rain"]} chuvas. Julgar apenas pelo erro médio pode favorecer '
              "uma previsão seca quando chove em poucas horas. Os sinais da tabela usam só os volumes. "
              "Os aplicativos também consideram outros dados ao emitir alertas."]
    if result["mean_n"] < n:
        lines += ["", f'A média do WeatherNext 3 estava disponível em {result["mean_n"]} dos {n} pares. '
                  "A tabela usa somente séries completas nas mesmas horas."]
    return "\n".join(lines) + "\n"
