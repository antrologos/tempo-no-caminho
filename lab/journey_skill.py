"""Validação de avisos antes de viagens simuladas usando apenas o acervo local."""
import argparse
from collections import Counter, defaultdict
from dataclasses import replace
from datetime import datetime
import json
from pathlib import Path

from . import operational as op, route_eval as routes, sources as s
from . import wn_shadow, wn_skill, wn_verified as receipts
from . import journey_skill_stats as stats
from .collect import HOUR, atomic, encode, read
from .science.archive import batches, numeric, utc

PANELS = {"original": routes.ROUTES, "expanded": routes.EXPANDED}
OFFSETS = {point: offset for design in PANELS.values() for _, stops in design for point, offset in stops}
FIRST = routes.LIVE.replace(minute=0, second=0, microsecond=0) + HOUR


def _replay(batch):
    """Código atual nos insumos do piloto. Não gravar uma nova fotografia."""
    series = op.compact(batch, Counter())
    points = sorted(OFFSETS.keys() & series.keys())
    inputs = [[dict(end=int(t.timestamp()*1000), models=m)
               for t, m in sorted(series[point].items())] for point in points]
    result = {}
    if not inputs:
        return result
    for point, entries, rows in zip(points, inputs, op.run_js(inputs, batch[0]), strict=True):
        for entry, row in zip(entries, rows, strict=True):
            if row["end"] != entry["end"]:
                raise ValueError("Hora divergente na reexecução do piloto")
            end = datetime.fromtimestamp(entry["end"]//1000, s.UTC)
            result[point, end] = row
    return result


def _features(files, panels, candidates, archive):
    """Referências da mesma fotografia validada por route_eval.forecasts."""
    selected = {(network, snap.decision) for (_, network), items in candidates.items() for snap in items}
    tables = {}
    for batch in files["forecasts"]:
        decision, _, info = batch
        source = op.NETWORK.get(panels[info["panel_sha256"]])
        key = source, decision
        if key not in selected:
            continue
        if key in tables:
            raise ValueError("Rodadas ambíguas na mesma rede e segundo")
        path = archive / decision.strftime("%Y/%m/%d") / (info["sha256"]+".json")
        meta = json.loads(path.read_bytes())
        payload = path.with_suffix(".jsonl.gz")
        if meta["input"] != info["sha256"] or meta["sha256"] != s.digest(payload.read_bytes()):
            raise ValueError("Referências divergentes da fotografia")
        gfs, rows = {}, {}
        for row in read(payload):
            point, end = row["point"], utc(row["end"])
            if point not in OFFSETS or end-HOUR <= decision or end > decision+20*HOUR:
                continue
            k = point, end
            gfs[k] = numeric(row.get("volumes", {}).get("gfs_seamless"), 0)
            rows[k] = {event: routes.probability(row.get(event, {}).get("equal")) for event in routes.EVENTS}
        replay = _replay(batch) if decision < stats.START else {}
        for k, values in rows.items():
            values["window"] = wn_shadow._window(gfs, *k)
            if k in replay:
                values["replay"] = replay[k]
        tables[key] = rows
    return tables


def _select_issues(issues, urls, groups, cut):
    """Uma estação tem um único deslocamento. Fixar o recibo antes da partida, não da passagem."""
    selected = {}
    for issue in issues:
        slots = receipts._select([issue], urls, FIRST, Counter())
        for (block, end), (decision, signature) in slots.items():
            if end >= cut:
                continue
            for point in groups[block]:
                if point not in OFFSETS:
                    continue
                departure = end-(1+OFFSETS[point])*HOUR
                if not FIRST <= departure < cut or decision >= departure:
                    continue
                if departure >= stats.START > decision:
                    continue
                key = point, end
                if key in selected and decision <= selected[key][0]:
                    raise ValueError("Recibo duplicado ou fora de ordem")
                selected[key] = decision, signature, block
    return selected


def _verified(data, files, panels, sites, groups, urls, cut):
    """Vários pontos de um bloco podem ter saídas e recibos diferentes para a mesma hora."""
    history = [b for b in files["hindcasts"] if panels[b[2]["panel_sha256"]] in op.NETWORK]
    issues = receipts._issues(data, history, FIRST, cut)
    selected = _select_issues(issues, urls, groups, cut)
    attempts = {}
    for (_, end), (decision, signature, block) in selected.items():
        if signature is not None and end+HOUR < cut:
            attempts[block, end] = decision, signature
    # _first fixa o retorno histórico por bloco, independentemente do recibo.
    # Usar apenas a assinatura desse retorno. A comparação é individual por
    # partida e a releitura verifica de novo todas as dez estações.
    first = receipts._first(history, sites, attempts, FIRST)[0] if attempts else {}
    matched, accepted = {}, set()
    for key, (_, signature, block) in selected.items():
        k = block, key[1]
        if signature is not None and k in first and first[k][1] == signature:
            accepted.add(key)
            matched[k] = first[k]
    values = wn_skill._confirmed(history, sites, matched)
    return selected, {k: values[k] for k in accepted}


def _prediction(snapshot, key, source, departure, event, features, issues, confirmed, models, counts):
    out = dict.fromkeys(stats.CANDIDATES)
    if snapshot is None:
        counts["no_app"] += 1
        return out
    if not snapshot.decision <= snapshot.generated < departure:
        raise ValueError("Fotografia indisponível antes da partida")
    extra = features[source, snapshot.decision].get(key, {})
    out["equal"] = extra.get(event)
    window = extra.get("window")
    index = int(event == "heavy")
    if window is not None:
        out["gfs"] = wn_shadow.predict(models["gfs"], *window)[index]
    else:
        counts["no_window"] += 1
    issue = issues.get(key)
    if not issue or issue[1] is None:
        counts["no_receipt"] += 1
    elif issue[0] >= departure or abs(issue[0]-snapshot.decision) > receipts.MATCH:
        counts["not_contemporary"] += 1
    elif key not in confirmed:
        counts["not_confirmed"] += 1
    else:
        qs, mean = confirmed[key]
        out["wn3"] = wn_shadow.predict(models["wn3"], mean, qs[-1])[index]
        if window is not None:
            out["combined"] = wn_shadow.predict(models["mean"], *window, mean)[index]
    return out


def _journeys(candidates, sites, obs, features, issues, confirmed, models, cut):
    trips, exclusions = defaultdict(list), defaultdict(Counter)
    if len(OFFSETS) != sum(len(stops) for design in PANELS.values() for _, stops in design):
        raise ValueError("Instrumento repetido em trajetos distintos")
    for panel, design in PANELS.items():
        for name, stops in design:
            region, = {sites[p]["region"] for p, _ in stops}
            sources = [sites[p]["network"] for p, _ in stops]
            departure = FIRST
            while departure + (stops[-1][1]+1)*HOUR < cut:
                phase = "pilot" if departure < stats.START else "forward"
                schedule = "regular" if not (departure-routes.FIRST) % routes.STEP else "other_hours"
                primary, compatible, _ = routes.select(candidates, departure, sources)
                for event, (field, _) in routes.EVENTS.items():
                    counts = exclusions[phase, event]
                    predictions = {k: [] for k in ("path", "replay", *stats.CANDIDATES)}
                    measured, versions, fallback = [], set(), False
                    for (point, offset), source in zip(stops, sources, strict=True):
                        end = departure + (offset+1)*HOUR
                        key = point, end
                        prob, snap, backup = routes.choose(primary.get(source), compatible.get(source, ()), key, field)
                        if snap and phase == "forward" and snap.decision < stats.START:
                            prob, snap, backup = None, None, False
                        if snap:
                            versions.add(snap.version)
                        fallback |= backup
                        predictions["path"].append(prob)
                        replay = features[source, snap.decision].get(key, {}).get("replay", {}) if snap else {}
                        predictions["replay"].append(routes.probability(replay.get(field)))
                        values = _prediction(snap, key, source, departure, event, features,
                                             issues, confirmed, models, counts)
                        for k, v in values.items():
                            predictions[k].append(v)
                        measured.append(routes.measured(obs, point, source, end, sites[point])[0])
                    if len(versions) > 1:
                        raise ValueError("Versões distintas na mesma viagem")
                    release, engine = next(iter(versions), ("", ""))
                    trips[phase, event].append(stats.Journey(
                        departure, name, region, panel, schedule, tuple(measured), predictions,
                        release, engine, fallback))
                departure += HOUR
    return trips, exclusions


def report(data, cut, archive=None):
    if cut.utcoffset() is None:
        raise ValueError("O corte exige fuso horário")
    cut = min(cut.astimezone(s.UTC), receipts.LOCK)
    archive = archive or data.parent/"benchmarks"
    counts = Counter()
    files, panels = batches(data, FIRST-routes.MAX_AGE, cut, counts)
    sites, groups, urls = receipts._panels()
    candidates = routes.forecasts(files, panels, archive, sites, counts, cut)
    features = _features(files, panels, candidates, archive)
    issues, confirmed = _verified(data, files, panels, sites, groups, urls, cut)
    obs = op.observations(files, panels, sites, FIRST, cut, counts)
    models = {name: wn_shadow.frozen(name) for name in ("gfs", "wn3", "mean")}
    rain = dict(path=routes.ALERT, equal=routes.ALERT, gfs=models["gfs"]["cutoff"],
                wn3=models["wn3"]["cutoff"], combined=models["mean"]["cutoff"])
    cuts = dict(rain=rain, heavy=dict.fromkeys(rain, routes.ALERT))
    trips, exclusions = _journeys(candidates, sites, obs, features, issues, confirmed, models, cut)
    results = {"current_replay": {}}
    for phase in ("pilot", "forward"):
        results[phase] = {}
        for target in routes.EVENTS:
            rows = trips[phase, target]
            summary = stats.summarize(rows, target, cuts[target])
            summary["stop_gaps"] = exclusions[phase, target]
            results[phase][target] = summary
            if phase == "pilot":
                repeated = [replace(t, forecasts=dict(t.forecasts, path=t.forecasts["replay"])) for t in rows]
                results["current_replay"][target] = stats.summarize(repeated, target, cuts[target])
    return dict(schema=1, as_of=s.iso(cut), status="descriptive_only", publish_allowed=False,
                current=op.version(),
                pilot_since=s.iso(FIRST), forward_since=s.iso(stats.START), lock=s.iso(receipts.LOCK),
                model_sha256=s.digest(encode(models)), design_sha256=s.digest(encode(PANELS)), cuts=cuts,
                counts=counts, route_count=sum(map(len, PANELS.values())), sites=len(OFFSETS),
                uncertainty=dict(days=stats.BLOCK.days, min_blocks=stats.MIN_BLOCKS, seed=stats.SEED,
                                 draws=stats.DRAWS, confidence=.975), **results)


def main():
    from .journey_skill_markdown import markdown
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--data", required=True, type=Path)
    cli.add_argument("--output", required=True, type=Path)
    cli.add_argument("--benchmarks", type=Path)
    cli.add_argument("--as-of", type=utc)
    args = cli.parse_args()
    result = report(args.data, args.as_of or s.now(), args.benchmarks)
    atomic(args.output/"journey-skill.json", encode(result))
    atomic(args.output/"journey-skill.md", markdown(result).encode())
    print({phase: result[phase]["rain"]["total"]["path"]["n"] for phase in ("pilot", "forward")})


if __name__ == "__main__":
    main()
