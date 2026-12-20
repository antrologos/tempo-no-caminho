"""Sinais de chuva intensa nas estações brasileiras. Ensaio paralelo e exploratório."""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from datetime import timedelta
from pathlib import Path

from . import extremes as ex, shadow as sh, sources as s, storm_model as model
from .collect import HOUR, atomic, encode
from .route_eval import measured
from .science.archive import CORE, batches, hour_matches, read_batch, utc
from .science.metrics import Scores, ratio

NAME = "storm-v1"
MARGIN = timedelta(minutes=5)
WINDOW = 30*sh.DAY
RULE = s.digest(Path(model.__file__).read_bytes())


def environment(batch):
    rows = defaultdict(dict)
    for r in read_batch(batch, Counter()):
        key, point = r["model"], r["point_id"]
        end = utc(r["valid_at"])
        if key not in CORE or not hour_matches(r, end, required=True) or end <= batch[0]:
            continue
        site = sh.SITES[point]
        if any(coord in r and r[coord] != site[coord] for coord in ("latitude", "longitude")):
            raise ValueError("coordenadas da estação divergentes")
        values = rows[point, end]
        if key in values:
            raise ValueError("modelo repetido na mesma hora")
        values[key] = r["values"]
    return rows


def forecasts(data, files, panels, begin, stop, counts, *, available_at):
    """A seleção do ensaio de extremos já confere as fontes e o relógio da fotografia."""
    lookup = {b[2]["sha256"]: b for b in files["forecasts"]}
    prev, fields = None, None
    for meta, row, end, _ in ex.selected(files, panels, data.parent/"benchmarks",
                                         sh.SITES, begin, stop, counts):
        signature = meta["input"]
        if utc(meta["generated_at"]) > available_at:
            raise ValueError("fotografia posterior à emissão")
        if prev != signature:
            fields = environment(lookup[signature])
            prev = signature
        key = row["point"], end
        pred = model.predict(fields.get(key, {}), row["app"].get("p6"), row["heavy"].get("equal"))
        yield key, dict(point=key[0], end=s.iso(end), source=signature, collected=meta["decision_at"],
                        generated=meta["generated_at"], release=meta["release"], engine=meta["engine"],
                        **pred)


def issue(data, folder, now, clock):
    first = now.replace(minute=0, second=0, microsecond=0) + HOUR
    if first >= sh.LOCK or first-now < MARGIN:
        return "outside_window"
    path = folder/first.strftime("issues/%Y-%m/%Y-%m-%dT%H.json.gz")
    if path.exists():
        return "already_issued"
    counts = Counter()
    files, panels = batches(data, now-72*HOUR, now, counts)
    final_end = min(sh.LOCK, first+2*HOUR)
    rows = [record for _, record in forecasts(data, files, panels, first, final_end+timedelta(seconds=1),
                                               counts, available_at=now)]
    closed = clock()
    if closed < now or closed+MARGIN > first:
        return "missed_deadline"
    sh.seal(path, dict(name=NAME, rule=RULE, first=s.iso(first), decision=s.iso(now),
                       sealed=s.iso(closed), rows=rows))
    return "issued"


def issued(folder, since, cut):
    """A emissão mais recente prevalece inteira. Uma lacuna não recupera um voto anterior."""
    entries, first, windows = {}, sh.LOCK, {}
    for path in sorted((folder/"issues").glob("*/*.json.gz")):
        start = utc(path.name.split(".")[0] + ":00:00Z")
        if start+2*HOUR <= since:
            first = min(first, start)
            continue
        if start > cut+HOUR:
            continue
        item, signature = sh.unseal(path)
        at, closed = utc(item["decision"]), utc(item["sealed"])
        if closed > cut:
            continue
        if (item["name"] != NAME or item["rule"] != RULE or utc(item["first"]) != start
                or path != folder/start.strftime("issues/%Y-%m/%Y-%m-%dT%H.json.gz")
                or start >= sh.LOCK or not start-HOUR <= at <= closed <= start-MARGIN):
            raise ValueError("emissão inválida de chuva intensa")
        first = min(first, start)
        final = min(start+2*HOUR, sh.LOCK)
        ends = {start+HOUR, final}
        for end in ends:
            if end-HOUR >= since:
                windows[end] = dict(sealed=item["sealed"], signature=signature)
                for point in sh.SITES:
                    entries.pop((point, end), None)
        seen = set()
        for row in item["rows"]:
            point, end = row["point"], utc(row["end"])
            known, generated = utc(row["collected"]), utc(row["generated"])
            key = point, end
            if (point not in sh.SITES or key in seen or end not in ends
                    or not at-72*HOUR <= known <= generated <= at or generated-known > HOUR/2):
                raise ValueError("registro incompatível com a emissão")
            seen.add(key)
            if end-HOUR >= since:
                entries[key] = row
    return first, windows, entries


def metrics(scores):
    result = scores.summary()
    return {k: result[k] for k in ("n", "hits", "misses", "false_alarms", "correct_negatives",
                                     "pod", "far", "csi", "precision")}


def comparison(rows, keys):
    """Uma única interseção para todos os métodos da tabela."""
    scores = {k: Scores(.5) for k in keys}
    for signals, observed in rows:
        if observed is not None and all(signals.get(k) is not None for k in scores):
            for k, counts in scores.items():
                counts.add(int(signals[k]), observed)
    return {k: metrics(score) for k, score in scores.items()}


def phase(entries, observations, begin, cut, windows=None, immediate=None):
    """Oportunidades no calendário ficam explícitas, inclusive sem registro ou medição."""
    start = begin.replace(minute=0, second=0, microsecond=0)
    if start < begin:
        start += HOUR
    counts, gaps, versions = Counter(), Counter(), Counter()
    pairs, low, joint, joint_low, cases = [], [], [], [], []
    days, wet_days, wet_sites = set(), set(), set()
    support = defaultdict(Counter)
    while start+HOUR < cut:
        end = start+HOUR
        for point, site in sh.SITES.items():
            counts["hours"] += 1
            mm, channel = measured(observations, point, site["network"], end, site)
            observed = None if mm is None else int(mm >= model.HEAVY)
            if observed is not None:
                counts["measured"] += 1
                counts["events"] += observed
            row = entries.get((point, end))
            if row is None:
                gaps["no_issue" if windows is not None and end not in windows else "no_snapshot"] += 1
                gaps["events_without_record"] += observed or 0
                continue
            counts["records"] += 1
            versions[row["release"]] += 1
            flags = row["signals"]
            for name, signal in flags.items():
                if signal is None:
                    gaps[name] += 1
            if observed is None:
                gaps["unmeasured_records"] += 1
                continue
            counts["measured_records"] += 1
            pairs.append((flags, observed))
            if flags["storm"] is None:
                gaps["events_without_signal"] += observed
            else:
                days.add(start.date())
                if observed:
                    wet_days.add(start.date())
                    wet_sites.add(point)
                bucket = support[row["support"]["storm"]]
                bucket["n"] += 1
                bucket["events"] += observed
            if flags["volume"] is False:
                low.append((flags, observed))
            now = (immediate or {}).get(start)
            combined = model.joint(row, now["rows"].get(point, {})) if now else None
            if combined is not None:
                joint.append((combined, observed))
                if flags["volume"] is False:
                    joint_low.append((combined, observed))
            elif windows is not None and flags["storm"] is not None:
                gaps["invalid_motion_or_flashes" if now else "no_joint_snapshot"] += 1
            if observed:
                cases.append(dict(**row, name=site["name"], channel=channel, mm=mm,
                                  combined=combined, nowcast_sealed=now["sealed"] if now else None))
        start = end
    return dict(calendar={k: counts[k] for k in ("hours", "records", "measured", "events", "measured_records")},
                gaps=gaps, versions=versions, event_sites=len(wet_sites), days=len(days), event_days=len(wet_days),
                agreement={n: dict(n=v["n"], events=v["events"], rate=ratio(v["events"], v["n"]))
                           for n, v in support.items()},
                primary=comparison(pairs, ("app", "storm")),
                below_threshold=comparison(low, ("app", "storm")),
                ablation=comparison(pairs, model.METHODS),
                equal=comparison(pairs, ("app", "storm", "equal")),
                joint=comparison(joint, model.JOINT),
                joint_below_threshold=comparison(joint_low, model.JOINT), cases=cases)


def nowcasts(folder, begin, cut):
    if folder is None or not folder.is_dir() or begin >= cut:
        return {}
    from .nowcast import issued as immediate
    times = {}
    for item in immediate(folder, begin, cut):
        start = utc(item["start"])
        if start.minute or start.second or start.microsecond or not begin <= start < cut:
            continue
        if start in times or not start-HOUR <= utc(item["sealed"]) < start:
            raise ValueError("emissão imediata tardia ou repetida")
        if all(item["sources"][k]["status"] == "received" for k in ("goes", "glm")):
            # Guardar só a janela horária e as estações que entram neste ensaio.
            rows = {}
            for point, row in item["rows"].items():
                if point in sh.SITES:
                    source = row.get("goes") or {}
                    goes = {k: {"60": (source.get(k) or {}).get("60")}
                            for k in ("motion", "persistence", "status")}
                    rows[point] = dict(goes=goes, flashes=row.get("flashes"))
            times[start] = dict(sealed=item["sealed"], rows=rows)
    return times


def report(data, folder, now, nowcast=None):
    cut = min(now, sh.LOCK)
    since = min(cut, max(ex.LAUNCH, cut-WINDOW))
    first, windows, entries = issued(folder, since, cut)
    begin = max(since, first)
    files, panels, obs, counts = sh.records(data, since, cut)
    # A reconstrução inicial termina antes de qualquer previsão experimental.
    # Incluir a hora que termina exatamente na primeira emissão se já encerrou.
    stop = min(cut, min(first, sh.FIRST)+timedelta(microseconds=1))
    archive = {"forecasts": [b for b in files["forecasts"] if b[0] < stop]}
    replay = dict(forecasts(data, archive, panels, since, stop, counts, available_at=cut)) if since < stop else {}
    immediate = nowcasts(nowcast, begin, cut)
    return dict(name=NAME, rule=RULE, status="descriptive_only", publish_allowed=False,
                since=s.iso(since), as_of=s.iso(cut), lock=s.iso(sh.LOCK), counts=counts,
                replay_until=s.iso(stop), first=s.iso(first) if first < sh.LOCK else None,
                windows={s.iso(end): v for end, v in windows.items()},
                pending=sum(end >= cut for _, end in entries), immediate_windows=len(immediate),
                replay=phase(replay, obs, since, stop),
                prospective=phase(entries, obs, begin, cut, windows, immediate))


def markdown(result):
    def table(stats, labels):
        lines = ["| Sinal | Pares | Acertos de chuva intensa | Perdas | Falsos avisos |",
                 "|---|---:|---:|---:|---:|"]
        for key, label in labels.items():
            v = stats[key]
            lines.append(f'| {label} | {v["n"]} | {v["hits"]} | {v["misses"]} | {v["false_alarms"]} |')
        return lines

    lines = ["# As pancadas ajudam a prever 6 mm ou mais em uma hora?", "",
             f'Corte em {result["as_of"]} UTC. Há {result["pending"]} registros aguardando o fim da hora. '
             "Ensaio exploratório sem alteração nos aplicativos.", "",
             "O sinal adicional exige que ao menos dois dos quatro modelos indiquem simultaneamente ar úmido, "
             "energia para convecção e pancadas ou trovoadas. Mantemos o sinal do Caminho quando a chance de "
             "chuva intensa atinge 30%. Cada tabela compara os mesmos pontos e horas.", ""]
    for phase_name, title in (("prospective", "Previsões registradas com antecedência"),
                              ("replay", "Reconstrução inicial com previsões arquivadas")):
        block = result[phase_name]
        n = block["calendar"]
        lines += [f"## {title}", ""]
        if phase_name == "replay":
            lines += ["A regra foi proposta depois dessas medições. O resultado serve apenas para exploração.", ""]
        lines += [f'De {n["hours"]} combinações de estação e hora, {n["records"]} tinham registro e '
                  f'{n["measured"]} tinham medição. Houve {n["events"]} ocorrências medidas.', ""]
        full = block["primary"]["storm"]
        if not full["n"]:
            lines += ["Aguardando pares completos.", ""]
            continue
        labels = {k: model.METHODS[k] for k in ("app", "storm")}
        lines += [*table(block["primary"], labels), "",
                  f'Os pares cobrem {block["days"]} dias UTC. As ocorrências se distribuem por '
                  f'{block["event_days"]} dias e {block["event_sites"]} estações. '
                  "Várias horas podem pertencer ao mesmo episódio.", "",
                  "### Quando os quatro modelos previram menos de 6 mm", "",
                  *table(block["below_threshold"], labels), "",
                  "### O que muda ao retirar uma exigência?", "",
                  *table(block["ablation"], model.METHODS), ""]
        if phase_name == "prospective":
            lines += ["### Movimento da chuva e raios no GOES-19", "",
                      "Simulação conjunta das emissões antecipadas na hora cheia. Exige registros válidos "
                      "de raios, advecção e persistência. O movimento da chuva estimada sob as nuvens não "
                      "mede a altura ou o resfriamento do topo.", ""]
            if block["joint"]["joint"]["n"]:
                lines += [*table(block["joint"], model.JOINT), "",
                          "Nos horários em que os quatro modelos previram menos de 6 mm.", "",
                          *table(block["joint_below_threshold"], model.JOINT), ""]
            else:
                lines += ["Ainda não há pares válidos com as duas fontes de satélite.", ""]
    lines += ["Ausências ficam fora da comparação. A série do Cemaden é provisória. "
              "Os modelos compartilham informações e seu grau de concordância não representa uma probabilidade.", "",
              "[Método e limitações](https://github.com/antrologos/tempo-no-caminho/blob/main/lab/TEMPESTADES.md) · "
              "[Casos, lacunas e indicadores](storm.json)", ""]
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--nowcast", type=Path, help="Arquivo local do experimento imediato")
    parser.add_argument("--as-of", type=utc, help="Só verificar, sem registrar previsões. Corte com fuso.")
    args = parser.parse_args()
    folder = args.output.parent/"experiments"/"storm"/NAME
    if args.as_of is None:
        print(issue(args.data, folder, s.now(), s.now))
    result = report(args.data, folder, args.as_of or s.now(), args.nowcast)
    atomic(args.output/"storm.json", encode(result))
    atomic(args.output/"storm.md", markdown(result).encode())
    print(result["prospective"]["primary"])


if __name__ == "__main__":
    main()
