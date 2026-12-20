"""Prova nacional registrada em PROVA_CONJUNTA.md. Apenas arquivos locais."""
import argparse
import json
from collections import Counter, defaultdict
from datetime import timedelta
from pathlib import Path

import numpy as np

from . import extremes, operational as op, paired_sources, sources as s
from . import wn_shadow, wn_skill, wn_verified
from .collect import HOUR, atomic, encode
from .prospective import NOTICE
from .route_eval import measured, probability
from .science.archive import batches, hour_matches, numeric, read_batch, utc

START = utc("2026-12-21T00:00:00Z")
DAYS = 84
END = START + timedelta(days=DAYS)
CLOSE = END + timedelta(days=7)
NOMINAL = DAYS * 16 * 90
CONTROL = ("path", "point", "wn3")
CUTS = dict(path=.30, point=.30, gfs=.33, wn3=.45, combined=.46, blend=.30)
LOCKS = {s.STATIONS: "247318eca047022811d630206cc10a8aee91beb1fa82794981163a43112fff75",
         s.CEMADEN: "2967b5a1648020f1dbd7f3afd9b2b21d95927356cd938dbc6f775b924efe6c79",
         wn_shadow.FROZEN: "8b37871fd11ded101f7f9b135a07825ba577734bb9d4e3c14adc32f501233e21"}


def frozen():
    for path, signature in LOCKS.items():
        if s.digest(path.read_bytes()) != signature:
            raise ValueError(f"Rever protocolo antes de alterar {path.name}")
    return {k: wn_shadow.frozen(k) for k in ("gfs", "wn3", "mean")}


def windows(batch):
    """Nenhuma das cinco previsões pode usar a hora em curso ou outro lote."""
    table = {}
    for row in read_batch(batch, Counter()):
        if row["model"] != "gfs_seamless":
            continue
        end = utc(row["valid_at"])
        key = row["point_id"], end
        if end-HOUR <= batch[0] or not hour_matches(row, end, required=True):
            continue
        if key in table:
            raise ValueError("Hora do GFS repetida")
        table[key] = numeric(row["values"].get("precipitation_mm"), 0)
    return table


def forecasts(data, files, panels, sites, since, until, cut, counts, ready=None):
    """Seleciona sem acesso a medições. No ensaio, o recibo determina o lote."""
    seen = set()
    for batch in reversed(files["forecasts"]):
        decision, _, info = batch
        if not since-72*HOUR <= decision < until or (ready is not None and decision < since):
            continue
        provider = None
        for meta, row, end, models in extremes.selected(
                {"forecasts": [batch]}, panels, data.parent/"benchmarks", sites, since, cut, counts):
            point = row["point"]
            key = point, end
            site = sites[point]
            if end-HOUR >= until or key in seen:
                continue
            first = utc(meta["generated_at"])
            if ready is not None:
                slot = ready.get((site["block"], end))
                if (not slot or slot[0] < since or abs(slot[0]-decision) > wn_verified.MATCH
                        or info["panel_sha256"] != site["block"][0]):
                    continue
                first = max(first, slot[0])
            seen.add(key)
            if provider is None:
                provider = paired_sources.provider(batch, sites)
                gfs = windows(batch)
            raw = provider.get(key, {})
            if numeric(raw.get("precipitation_mm"), 0) != numeric(models.get("best_match"), 0):
                raise ValueError("Inconsistência no volume do Ponto")
            yield dict(site=point, end=end, region=site["region"], network=site["network"],
                       lead=(end-HOUR-first)/HOUR, release=meta["release"], batch=meta["input"],
                       path=probability(row["app"].get("pop")),
                       point=probability(raw.get("provider_probability")),
                       window=wn_shadow._window(gfs, point, end))


def gauges(files, panels, sites, since, until, cut, counts):
    obs = op.observations(files, panels, sites, since, cut, counts)
    result = {}
    for point, _, end in obs:
        if point in sites and since <= end-HOUR < until:
            site = sites[point]
            mm, _ = measured(obs, point, site["network"], end, site)
            if mm is not None:
                result[point, end] = mm
    return result


def score(sample, method, alerts=None):
    if alerts is None:
        alerts = [r[method] >= CUTS[method] for r in sample]
    if len(alerts) != len(sample):
        raise ValueError("Número de decisões divergente")
    hits = false = misses = lost2 = lost6 = 0
    error = bias = 0.
    for row, alert in zip(sample, alerts, strict=True):
        mm, p = row["mm"], row[method]
        if numeric(mm, 0) is None or numeric(p, 0) is None or p > 1:
            raise ValueError("Par inválido")
        wet = mm >= .2
        hits += int(wet and alert)
        misses += int(wet and not alert)
        false += int(not wet and alert)
        lost2 += int(mm >= 2 and not alert)
        lost6 += int(mm >= 6 and not alert)
        error += (p-wet)**2
        bias += p-wet
    n = len(sample)
    return dict(n=n, hits=hits, misses=misses, false=false, correct_dry=n-hits-false-misses,
                brier=error/n if n else None, bias=bias/n if n else None,
                missed_ge2=lost2, missed_ge6=lost6)


def group(rows, methods):
    return dict(n=len(rows), stations=len({r["site"] for r in rows}),
                hours=len({r["end"] for r in rows}), events=sum(r["mm"] >= .2 for r in rows),
                different_native_labels=sum(.1 < r["mm"] < .2 for r in rows),
                moderate=sum(r["mm"] >= 2 for r in rows), heavy=sum(r["mm"] >= 6 for r in rows),
                scores={k: score(rows, k) for k in methods})


def equal_budget(rows, base):
    """Quantidade do aplicativo em cada lote e hora. Nunca consultar a medição."""
    groups = defaultdict(list)
    for r in rows:
        groups[r["batch"], r["end"], r["network"]].append(r)
    for subset in groups.values():
        k = sum(r[base] >= CUTS[base] for r in subset)
        for method in ("gfs", "blend"):
            for i, r in enumerate(sorted(subset, key=lambda x: (-x[method], x["site"]))):
                r[method+"_signal"] = i < k


def diagnose(frames, obs, models):
    out = {}
    for base in ("path", "point"):
        answers = []
        for f in frames:
            if f[base] is None or f["window"] is None:
                continue
            gfs = wn_shadow.predict(models["gfs"], *f["window"])[0]
            answers.append(dict(f, gfs=gfs, blend=(gfs+f[base])/2))
        equal_budget(answers, base)
        pairs = [dict(r, mm=obs[r["site"], r["end"]]) for r in answers if (r["site"], r["end"]) in obs]
        res = group(pairs, (base, "gfs", "blend"))
        res["ranked"] = {k: score(pairs, k, [r[k+"_signal"] for r in pairs]) for k in ("gfs","blend")}
        res["issued"] = len(answers)
        res["before_gfs_filter"] = sum(f[base] is not None for f in frames)
        res["alerts_before_gauges"] = sum(r[base] >= CUTS[base] for r in answers)
        res["regions"] = {reg: group([r for r in pairs if r["region"] == reg], (base,"gfs","blend"))
                          for reg in sorted(wn_shadow.REGIONS)}
        out[base] = res
    return out


def intervals(rows, block):
    # Linhas do mesmo dia ficam juntas, inclusive estações e redes distintas.
    counts = np.zeros((DAYS//block, 7))
    for r in rows:
        day = (r["end"]-HOUR-START).days
        if not 0 <= day < DAYS:
            raise ValueError("Data fora da prova conjunta")
        b = counts[day//block]
        b[0] += 1
        wet = r["mm"] >= .2
        for i, base in enumerate(CONTROL):
            delta = int(r["combined"] >= CUTS["combined"]) - int(r[base] >= CUTS[base])
            b[1+2*i+int(wet)] += -delta if wet else delta
    if not len(rows):
        return None
    totals = counts.sum(axis=0)
    rng = np.random.default_rng(20261221)
    draws = counts[rng.integers(len(counts), size=(20000,len(counts)))].sum(axis=1)
    if np.any(draws[:, 0] == 0):
        return None
    errors = 1000*draws[:,1:]/draws[:,:1]
    lo, hi = np.quantile(errors, [.05/12, 1-.05/12], axis=0)
    return {f"{base}_{kind}": dict(per1000=float(1000*totals[i+1]/totals[0]),
                                    low=float(lo[i]), high=float(hi[i]))
            for i, (base, kind) in enumerate((b, k) for b in CONTROL for k in ("false","misses"))}


def verdict(rows):
    methods = (*CONTROL, "combined", "gfs")
    total = group(rows, methods)
    regions = {k: group([r for r in rows if r["region"] == k], methods) for k in sorted(wn_shadow.REGIONS)}
    wet_blocks = len({(r["end"]-HOUR-START).days//3 for r in rows if r["mm"] >= .2})
    intervals_by_size = {str(b): intervals(rows,b) for b in (3,7)}
    hurdles = []
    if total["n"] < NOMINAL * .60 or wet_blocks < 24 or total["heavy"] < 100:
        hurdles.append("insufficient_support")
    if not all(r["events"] for r in regions.values()):
        hurdles.append("missing_regions")
    for size, bands in intervals_by_size.items():
        if not bands or any(d["low"] >= d["high"] or d["high"] >= 0 for d in bands.values()):
            hurdles.append("uncertain_or_worse_"+size)
    for base in CONTROL:
        a, b = total["scores"]["combined"], total["scores"][base]
        if not rows or a["brier"] >= b["brier"]:
            hurdles.append("probability_"+base)
        if a["missed_ge6"] > b["missed_ge6"]:
            hurdles.append("heavy_"+base)
        for region, r in regions.items():
            if any(r["scores"]["combined"][key] > r["scores"][base][key] for key in ("false","misses")):
                hurdles.append("region_"+region+"_"+base)
    return dict(result="insufficient_evidence" if hurdles else "review_for_replication",
                failures=hurdles, wet_blocks_3d=wet_blocks, nominal=NOMINAL, total=total, regions=regions,
                intervals=intervals_by_size, releases=dict(Counter(r["release"] for r in rows)))


def adjudicate(frames, obs, confirmed, models):
    near, main = [], []
    failures = Counter()
    used = set()
    for f in frames:
        key = f["site"], f["end"]
        if key in used:
            raise ValueError("Estação e hora repetidas")
        used.add(key)
        if key not in confirmed:
            failures["no_confirmation"] += 1
        elif not 0 < f["lead"] <= 6:
            failures["outside_lead"] += 1
        elif f["point"] is None or f["path"] is None:
            failures["missing_app"] += 1
        elif f["lead"] > 2 and f["window"] is None:
            failures["missing_window"] += 1
        elif key not in obs:
            failures["no_gauge"] += 1
        else:
            qs, mean = confirmed[key]
            row = dict(f, mm=obs[key], wn3=wn_shadow.predict(models["wn3"], mean, qs[-1])[0])
            if f["lead"] <= 2:
                near.append(row)
            else:
                main.append(dict(row, gfs=wn_shadow.predict(models["gfs"], *f["window"])[0],
                                 combined=wn_shadow.predict(models["mean"], *f["window"], mean)[0]))
    outside = set(obs)-{(r["site"], r["end"]) for r in main+near}
    return dict(primary=verdict(main), near=group(near,CONTROL),
                after_snapshot_exclusions=dict(failures), matched_snapshots=len(used),
                confirmed_without_snapshot=len(set(confirmed)-used),
                outside_measured=len(outside), outside_events=sum(obs[k] >= .2 for k in outside),
                outside_heavy=sum(obs[k] >= 6 for k in outside),
                missing_measurements=90*24*DAYS-len(obs))


def confirm(data, now, seal=None):
    result = dict(start=s.iso(START), end=s.iso(END), close=s.iso(CLOSE),
                  protocol="br-wn3-84-v1", publish_allowed=False, positions=90*24*DAYS)
    if now < CLOSE:
        return dict(result, status="waiting" if now < START else "collecting")
    models = frozen()
    if seal is not None and seal.exists():
        saved = json.loads(seal.read_bytes())
        prior = saved["confirmation"]
        if (not all(prior.get(k) == v for k,v in result.items()) or prior.get("status") != "closed"
                or s.digest(encode(prior)) != saved["sha256"]):
            raise ValueError("Registro final diverge do protocolo ou da assinatura")
        return prior
    counts = Counter()
    sites, _, urls = wn_verified._panels()
    files, panels = batches(data, START, CLOSE, counts)
    history = [b for b in files["hindcasts"] if panels[b[2]["panel_sha256"]] in op.NETWORK]
    ready, verified, blocks = wn_verified.assess(
        data, history, sites, urls, START, CLOSE, counts, valid_until=END)
    confirmed = wn_skill._confirmed(history, sites, verified)
    obs = gauges(files, panels, sites, START, END, CLOSE, counts)
    frames = forecasts(data, files, panels, sites, START, END, CLOSE, counts, ready)
    summary = adjudicate(frames, obs, confirmed, models)
    sent = sum(v[1] is not None for v in ready.values())*10
    final = dict(result, status="closed", counts=counts, receipt_blocks=blocks,
                 without_attempt=result["positions"]-10*len(ready),
                unsigned=len(ready)*10-sent, unconfirmed=sent-len(confirmed), confirmed=len(confirmed),
                snapshots_missing=len(ready)*10-summary["matched_snapshots"], **summary)


    if seal is not None:
        # Um único escritor no workflow. Criação exclusiva também para usuários locais.
        seal.parent.mkdir(parents=True, exist_ok=True)
        with seal.open("xb") as handle:
            handle.write(encode(dict(confirmation=final, sha256=s.digest(encode(final)))))
    return final


def report(data, cut, seal=None):
    cut = min(cut, wn_verified.LOCK)
    since = max(extremes.LAUNCH, cut.replace(minute=0, second=0, microsecond=0)-timedelta(days=7))
    sites, _, _ = wn_verified._panels()
    counts = Counter()
    files, panels = batches(data, since-72*HOUR, cut, counts)
    frames = list(forecasts(data, files, panels, sites, since, cut, cut, counts))
    obs = gauges(files, panels, sites, since, cut, cut, counts)
    return dict(schema=1, as_of=s.iso(cut), since=s.iso(since), publish_allowed=False,
                exploratory=diagnose(frames, obs, frozen()), confirmation=confirm(data, cut, seal),
                counts=counts, notice=NOTICE)


def markdown(r):
    c = r["confirmation"]
    status = {"waiting":"Aguardando o início", "collecting":"Coleta em curso", "closed":"Prova encerrada"}
    lines = ["# A combinação reduz os dois erros de chuva?", "",
             f'**{status[c["status"]]}.** Prova de {c["start"]} até {c["end"]}, com leitura em {c["close"]}. '
             "O último instante de cada intervalo é exclusivo. Nenhuma troca automática nos aplicativos.", "",
             "[Protocolo registrado antes da coleta](https://github.com/antrologos/tempo-no-caminho/blob/10098eb/lab/PROVA_CONJUNTA.md)", ""]
    if c["status"] == "closed":
        a = c["primary"]
        lines += [("**Revisar para replicação.**" if not a["failures"] else
                   "**Melhora simultânea sem comprovação.** " + ", ".join(a["failures"])), "",
                  f'{a["total"]["n"]} pares no braço principal. {c["near"]["n"]} pares até duas horas. '
                  f'{c["outside_events"]} chuvas entre {c["outside_measured"]} medições fora dos dois braços.', "",
                  "| Erro da combinação frente à referência, por mil | Diferença | Intervalo de 3 dias | Intervalo de 7 dias |",
                  "|---|---:|---:|---:|"]
        first, second = (a["intervals"][k] for k in ("3","7"))
        if first and second:
            for name, item in first.items():
                def fmt(d):
                    return f'{d["low"]:.3f} a {d["high"]:.3f}'
                lines.append(f'| {name} | {item["per1000"]:.3f} | {fmt(item)} | {fmt(second[name])} |')
        lines += ["", "Diferença negativa favorece a combinação. Veja no JSON os controles regionais e os erros em chuva forte.", ""]
    lines += ["## Diagnóstico separado dos dados abertos", "",
              f'De {r["since"]} a {r["as_of"]}. Chuva de pelo menos 0,2 mm em uma hora. '
              "Cada aplicativo enfrenta o GFS Seamless com ajuste NOAA e a média das duas probabilidades. "
              "A última coluna conta chuva de 6 mm ou mais sem aviso de qualquer chuva. "
              "Os cortes de alerta são de 30%, exceto para o GFS isolado, que usa 33%.", ""]
    for base, label in (("path","Caminho"),("point","Ponto")):
        a = r["exploratory"][base]
        lines += [f"### {label}", "",
                  f'De {a["before_gfs_filter"]} previsões do aplicativo, {a["issued"]} tinham as cinco horas do '
                  f'GFS e {a["n"]} também tinham medição. São {a["hours"]} horários, {a["events"]} ocorrências de chuva '
                  f'e {a["heavy"]} de chuva forte. O Ponto originalmente estima mais de 0,1 mm.', "",
                  "| Regra simulada | Brier | Detectadas | Falsos | Perdas | Fortes perdidas |",
                  "|---|---:|---:|---:|---:|---:|"]
        for key, name in ((base,label),("gfs","GFS"),("blend","Média")):
            for which in (("scores",) if key == base else ("scores","ranked")):
                x = a[which][key]
                method = name + (" por ordem de risco" if which == "ranked" else "")
                brier = "—" if x["brier"] is None or which == "ranked" else f'{x["brier"]:.5f}'
                lines.append(f'| {method} | {brier} | {x["hits"]} | {x["false"]} | {x["misses"]} | {x["missed_ge6"]} |')
        lines.append("")
    lines += ["A ordenação preserva o número de avisos do aplicativo em cada rede, lote e hora **antes** da conferência. "
              "Como faltam medições, os totais avaliados podem diferir. Desempate pelo identificador da estação. "
              "O Brier avalia as probabilidades originais. Classificar estações entre si é um diagnóstico, "
              "sem aplicação automática em um endereço individual. Este recorte móvel não constitui prova de ganho.", "",
              "[Ver os dados agregados](rain-trial.json)", "", r["notice"]]
    return "\n".join(lines)+"\n"


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--data", type=Path, required=True)
    cli.add_argument("--output", type=Path, required=True)
    cli.add_argument("--as-of", type=utc)
    args = cli.parse_args()
    result = report(args.data, args.as_of or s.now(), args.output/"rain-trial-lock.json")
    atomic(args.output/"rain-trial.json", encode(result))
    atomic(args.output/"rain-trial.md", markdown(result).encode())


if __name__ == "__main__":
    main()
