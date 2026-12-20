"""Contribuição descritiva do WeatherNext 3 no acervo público, sem rede ou ajuste."""
import argparse
from collections import Counter, defaultdict
from datetime import timedelta
from pathlib import Path

from . import extremes, operational as op, sources as s, wn_commit, wn_reference, wn_shadow
from . import wn_verified as receipts, wn_skill_scores as scores
from .collect import HOUR, atomic, encode
from .prospective import NOTICE
from .route_eval import measured, probability
from .science.archive import CORE, ENSEMBLES, batches, numeric, read_batch, utc
from .science.metrics import ratio
from .science.report import horizon
from .wn_skill_markdown import markdown


def _confirmed(history, sites, issued, since):
    """Reler os percentis apenas do retorno exato que passou pelo verificador de blocos."""
    first = receipts._first(history, sites, issued, since) if issued else {}
    counts = Counter()
    matched = {}
    for key in issued:
        if key not in first:
            counts["missing_history"] += 1
            continue
        rank, signature, values = first[key]
        if values is None:
            counts["incomplete" if signature is None else "changed"] += 1
            continue
        matched[key] = rank, signature

    # _first retorna P50 e média. O acervo pode conter vários retornos para
    # a mesma hora, inclusive um anterior aos demais com decisão posterior.
    batches_needed = {(rank[1], rank[2]) for rank, _ in matched.values()}
    confirmed = {}
    for batch in history:
        decision, path, info = batch
        if (decision, path.name) not in batches_needed:
            continue
        groups = defaultdict(list)
        for row in read_batch(batch, Counter()):
            site = sites.get(row["point_id"])
            if site is None or site["block"][0] != info["panel_sha256"]:
                continue
            key = site["block"], utc(row["valid_at"])
            if key in matched and matched[key][0] == (utc(row["retrieved_at"]), decision, path.name):
                groups[key].append(row)
        for key, rows in groups.items():
            if wn_commit.digest(rows) != matched[key][1]:
                raise ValueError("Bloco divergente na leitura dos percentis confirmados")
            for row in rows:
                index = row["point_id"], key[1]
                if index in confirmed:
                    raise ValueError("Retorno ambíguo do recibo WeatherNext 3")
                v = row["values"]
                confirmed[index] = tuple(v[f"p{q}_mm"] for q in scores.LEVELS), v["precipitation_mm"]
    if len(confirmed) != wn_commit.N*len(matched):
        raise ValueError("Não foi possível recuperar todos os blocos confirmados")
    return confirmed, dict(verified=len(matched), verified_rate=ratio(len(matched), len(issued)),
                           **{k: counts[k] for k in ("missing_history", "incomplete", "changed")})


def _prospective(data, history, sites, urls, since, cut, counts):
    window = [b for b in history if b[0] >= since-8*HOUR]
    attempts = receipts._select(receipts._issues(data, window, since, cut), urls, since, counts)
    ready = {k: v for k, v in attempts.items() if k[1]+HOUR < cut}
    issued = {k: v for k, v in ready.items() if v[1] is not None}
    pending = sum(sig is not None and key not in ready for key, (_, sig) in attempts.items())
    confirmed, stats = _confirmed(window, sites, issued, since)
    blocks = dict(attempts=len(attempts), ready=len(ready), mature_receipts=len(issued),
                  issued=pending+len(issued), pending=pending,
                  missing_receipt=sum(sig is None for _, sig in attempts.values()), **stats)
    return ready, confirmed, blocks


def _retrospective(history, panels, sites, counts):
    # Mesmo P50 e média da referência, inclusive na presença de revisões.
    chosen = wn_reference._history({"hindcasts": history}, panels, sites, counts)
    quantiles = op.historical(history, Counter())
    return {key: (tuple(quantiles[key]), mean) for key, (_, mean) in chosen.items()}


def _app(meta, row, end, models):
    point = numeric(models.get("best_match"), 0)
    if "volumes" in row and numeric(row["volumes"].get("best_match"), 0) != point:
        raise ValueError("Volume do Ponto divergente do lote original")
    app = row["app"]
    families = [models.get(k) for k in ENSEMBLES]
    equal = scores.quantiles(*families)
    individual = {k: scores.quantiles(models[k]) for k in ENSEMBLES} if equal else {}
    return dict(path=numeric(app.get("median"), 0), point=point, release=meta["release"],
                lead=horizon((end-HOUR-utc(meta["generated_at"]))/HOUR),
                rain=probability(app.get("pop")), heavy=probability(app.get("p6")),
                equal=equal, maximum=max(map(max, families)) if equal else None,
                **individual, **{k: models.get(k) for k in CORE})


def _applications(data, files, panels, sites, ready, since, cut, counts):
    """Última fotografia geral e última contemporânea do recibo, independentemente."""
    latest, contemporary = {}, {}
    for batch in reversed(files["forecasts"]):
        decision, _, info = batch
        for meta, row, end, models in extremes.selected(
                {"forecasts": [batch]}, panels, data.parent/"benchmarks", sites, since, cut, counts):
            key = row["point"], end
            block = sites[key[0]]["block"]
            slot = ready.get((block, end))
            eligible = (slot and key not in contemporary and info["panel_sha256"] == block[0]
                        and abs(decision-slot[0]) <= receipts.MATCH)
            if key in latest and not eligible:
                continue
            app = _app(meta, row, end, models)
            latest.setdefault(key, app)
            if eligible:
                # Usar no replay o mesmo lote já selecionado, mesmo se depois
                # chegou uma previsão mais recente para essa estação e hora.
                contemporary[key] = dict(app, batch=meta["input"], decision=decision,
                                          generated=utc(meta["generated_at"]))
    return latest, contemporary


def _compare(gauges, sites, apps, weather):
    rows = []
    excluded = defaultdict(list)
    for key, mm in sorted(gauges.items()):
        point, end = key
        app = apps.get(key)
        if app is None:
            excluded["no_snapshot"].append(mm)
        elif app["path"] is None or app["point"] is None:
            excluded["missing_volume"].append(mm)
        elif key not in weather:
            excluded["missing_wn3"].append(mm)
        elif None in weather[key][0]:
            excluded["partial_quantiles"].append(mm)
        else:
            qs, mean = weather[key]
            site = sites[point]
            rows.append(dict(site=point, end=end, network=site["network"], region=site["region"],
                             mm=mm, wn=qs, wn3_p50=qs[2], wn3_mean=mean, **app))
    return dict(**scores.summary(rows, scores.support(gauges.values())),
                excluded={key: scores.support(values) for key, values in excluded.items()})


def report(data, cut):
    if cut.utcoffset() is None:
        raise ValueError("Corte sem fuso horário")
    cut = min(cut.astimezone(s.UTC), receipts.LOCK)
    since = cut-timedelta(days=30)
    start = min(cut, max(extremes.LAUNCH, since))
    counts = Counter()
    files, panels = batches(data, start-72*HOUR, cut, counts)
    sites, _, urls = receipts._panels()
    history = [b for b in files["hindcasts"] if panels[b[2]["panel_sha256"]] in op.NETWORK]
    ready, confirmed, blocks = _prospective(data, history, sites, urls, since, cut, counts)
    retrospective = _retrospective(history, panels, sites, counts)
    latest, contemporary = _applications(data, files, panels, sites, ready, start, cut, counts)
    observations = op.observations(files, panels, sites, start, cut, counts)
    gauges = {}
    for point, _, end in observations:
        if point not in sites or not start <= end-HOUR or end >= cut:
            continue
        site = sites[point]
        mm, _ = measured(observations, point, site["network"], end, site)
        if mm is not None:
            gauges[point, end] = mm
    attempted = {key: mm for key, mm in gauges.items() if (sites[key[0]]["block"], key[1]) in ready}
    verified = _compare(attempted, sites, contemporary, confirmed)
    shadow = wn_shadow.report(ready, confirmed, contemporary, attempted, sites, files["forecasts"], start, cut)
    historical = _compare(gauges, sites, latest, retrospective)
    return dict(schema=1, as_of=s.iso(cut), status="descriptive_only", publish_allowed=False,
                counts=counts, notice=NOTICE,
                verified=dict(status="forward_receipts_only", since=s.iso(since), blocks=blocks,
                              opportunities=wn_commit.N*len(ready), shadow=shadow, **verified),
                retrospective=dict(status="retrospective_only", since=s.iso(start), **historical))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--as-of", type=utc, help="Corte exclusivo com fuso horário")
    args = parser.parse_args()
    result = report(args.data, args.as_of or s.now())
    atomic(args.output/"wn_skill.json", encode(result))
    atomic(args.output/"wn_skill.md", markdown(result).encode())
    print({k: result[k]["common"] for k in ("verified", "retrospective")})


if __name__ == "__main__":
    main()
