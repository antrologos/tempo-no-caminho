"""Avaliação contínua do modo aberto em uma estação por viagem simulada."""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from datetime import datetime, timedelta
import gzip
import json
from pathlib import Path
import subprocess

from . import sources as s
from .collect import HOUR, atomic, encode, read
from .science.archive import (CORE, ENSEMBLES, MEMBERS, batches, load_observations,
                              numeric, read_batch, hour_matches, utc)
from .science.metrics import Scores, ratio, pinball
from .science.report import horizon

ROOT = Path(__file__).resolve().parents[1]
ADAPTER = ROOT / "lab/operational.cjs"
MODELS = (*CORE, "best_match")
NETWORK = {"stations.csv": "INMET", "cemaden.csv": "CEMADEN"}


def version():
    # Separar o resultado de uma mudança de fórmula ou de pré-processamento.
    source = [ROOT / f"src/app.{key}.js" for key in ("1", "1b", "1d")]
    return {"release": json.loads((ROOT/"package.json").read_bytes())["version"],
            "engine": s.digest(b"\0".join(p.read_bytes() for p in
                        [*source, ADAPTER, Path(__file__), Path(s.__file__)]))}


def run_js(spot_rows, decision):
    payload = encode(dict(decision=int(decision.timestamp()*1000), spots=spot_rows, core=CORE, ensembles=ENSEMBLES))
    response = subprocess.run(["node", str(ADAPTER)], input=payload, capture_output=True,
                              check=True, timeout=90)
    values = json.loads(response.stdout)
    if len(values) != len(spot_rows):
        raise ValueError("quantidade de estações divergente")
    return values


def compact(batch, counts):
    """Usa somente os insumos conhecidos na fotografia original."""
    decision = batch[0]
    series = defaultdict(dict)
    for r in read_batch(batch, counts):
        end = utc(r["valid_at"])
        if not hour_matches(r, end, required=True) or end <= decision:
            counts["invalid_forecast_hour"] += 1
            continue
        values = r["values"]
        key = r["model"]
        payload = series[r["point_id"]].setdefault(end, {})
        if key in payload:
            raise ValueError("modelo repetido no ponto e hora")
        if key in MODELS:
            payload[key] = numeric(values.get("precipitation_mm"), 0)
            for label in ("previous_mm","next_mm"):
                if r["quality"] != "missing" and label in r:
                    payload[key+"_"+label] = numeric(r[label],0)
        elif key in ENSEMBLES:
            members = values.get("members_mm")
            if isinstance(members, list) and len(members) == MEMBERS[key[9:]][1]:
                payload[key] = [numeric(v, 0) for v in members]
    return series


def references(models, threshold):
    result = {m: int(models[m] >= threshold) for m in MODELS if models.get(m) is not None}
    for key in ENSEMBLES:
        values = models.get(key)
        if values and None not in values:
            result[key] = sum(v >= threshold for v in values)/len(values)
    if all(k in result for k in ENSEMBLES):
        result["equal"] = sum(result[k] for k in ENSEMBLES)/len(ENSEMBLES)
    return result


def snapshot(batch, archive, panel, sites, engine, clock, counts):
    """Uma única leitura do algoritmo por lote. Não refazer o passado com uma versão nova."""
    decision, _, info = batch
    src = info["sha256"]
    if len(src) != 64 or set(src)-set("0123456789abcdef"):
        raise ValueError("assinatura de origem inválida")
    file = archive / decision.strftime("%Y/%m/%d") / (src + ".json")
    datafile = file.with_suffix(".jsonl.gz")
    if file.is_file():
        meta = json.loads(file.read_bytes())
        if (s.digest(batch[1].read_bytes()) != src or meta["input"] != src or meta["panel"] != panel or
                meta["decision_at"] != s.iso(decision) or meta["sha256"] != s.digest(datafile.read_bytes())):
            raise ValueError("fotografia operacional inconsistente")
        return meta, datafile
    series = compact(batch, counts)
    if not series:
        return None
    inputs = [[dict(end=int(t.timestamp()*1000), models=m) for t,m in sorted(records.items())]
              for records in series.values()]
    # Reproduzir o estado do relógio na decisão de origem. Classificar a
    # disponibilidade do algoritmo SOMENTE no fechamento abaixo.
    js = run_js(inputs, decision)
    rows = []
    for point, entries, values in zip(series, inputs, js, strict=True):
        site = sites[point]
        if (panel == "cemaden.csv") != point.startswith("CM"):
            raise ValueError("local fora do painel")
        for entry, predicted in zip(entries, values, strict=True):
            if entry["end"] != predicted.pop("end"):
                raise ValueError("reprodução vinculada a outra hora")
            end = datetime.fromtimestamp(entry["end"]//1000, s.UTC)
            if end-HOUR < decision:
                continue  # ainda serviu de vizinho temporal para as demais horas
            models = entry["models"]
            rows.append(dict(point=point, region=site["region"], end=s.iso(end), app=predicted,
                             rain=references(models,.2), heavy=references(models,6),
                             volumes={k:models.get(k) for k in MODELS}))
    content = gzip.compress(b"".join(map(encode,rows)), compresslevel=5, mtime=0)
    atomic(datafile, content)
    generated = clock()
    if generated < decision:
        raise ValueError("relógio anterior à coleta")
    meta = dict(engine, panel=panel, decision_at=s.iso(decision), generated_at=s.iso(generated),
                input=src, sha256=s.digest(content), records=len(rows), schema=1)
    atomic(file, encode(meta))
    counts["new_snapshots"] += 1
    return meta, datafile


def historical(files, counts):
    """Amostra de volume retrospectiva do WeatherNext 3, nunca de probabilidades."""
    wn = {}
    for batch in files:
        for row in read_batch(batch, counts):
            end = utc(row["valid_at"])
            if utc(row["retrieved_at"]) - end < HOUR or not hour_matches(row, end, required=True):
                continue
            qs = [numeric(row["values"].get(f"p{q}_mm"),0) for q in (10,25,50,75,90)]
            available = [q for q in qs if q is not None]
            if qs[2] is not None and available == sorted(available):
                wn.setdefault((row["point_id"], end), qs)
    return wn


def observations(files, panels, sites, since, cutoff, counts):
    """Aplicar as revisões e vetos do INMET também à retransmissão do mesmo SYNOP."""
    inputs = files["inmet"] + files["cemaden"]
    for batch in files["ghcnh"]:
        _, path, info = batch
        if not path.name.startswith("ghcnh-gauges-"):
            continue  # O painel dos corredores referencia outros locais de previsão.
        if panels[info["panel_sha256"]] != s.STATIONS.name:
            raise ValueError("painel incorreto para o complemento GHCNh")
        # Conferir a identidade bruta antes de load_observations substituir o
        # identificador BRM pelo alias INMET para vetar retransmissões reprovadas.
        for row in read_batch(batch, Counter()):
            site = sites.get(row["point_id"], {})
            if (not site.get("archive_id") or row["station_id"] != site["archive_id"]
                    or row.get("wmo_id") != site["wmo_id"]
                    or row.get("inmet_id", "") != site["inmet_id"]):
                raise ValueError("estação divergente no complemento GHCNh")
            if (row["quality"] != "ok" or row.get("quality_reason")
                    or any((row.get("quality_flags") or {}).values())):
                raise ValueError("qualidade inválida no complemento GHCNh")
        inputs.append(batch)
    obs, _ = load_observations(inputs, since, cutoff, counts, False)
    # O índice científico separa fontes. Aqui os dois canais da mesma
    # estação e hora contam uma única vez, mesmo quando o WIS2 é parcial.
    counts["observed_site_hours"] -= sum(
        (point, "INMET", end) in obs for point, source, end in obs if source == "NOAA-GHCNh")
    return obs


class Group:
    def __init__(self):
        self.n = self.measured = self.complete = self.from_ghcnh = 0
        self.hours, self.sites = set(), set()
        self.all = {k: Scores(.30) for k in ("rain","heavy")}
        self.common = {k:{} for k in self.all}
        self.volume = {k:Scores() for k in ("app_median", *MODELS)}
        self.wet = Scores()
        self.paired_wn = {k:Scores() for k in ("app_median", "wn3_p50")}
        self.quantiles = defaultdict(lambda:[0.,0])

    def add(self, row, end, mm, wn, via_ghcnh=False):
        self.n += 1
        app = row["app"]
        if mm is not None:
            self.measured += 1
            self.from_ghcnh += int(via_ghcnh)
            self.hours.add(end)
            self.sites.add(row["point"])
        valid = all(row["volumes"].get(k) is not None for k in MODELS)
        if valid and mm is not None and app["median"] is not None:
            self.volume["app_median"].add(app["median"], mm)
            for k in MODELS:
                self.volume[k].add(row["volumes"][k], mm)
            if wn is not None:
                self.paired_wn["app_median"].add(app["median"], mm)
                self.paired_wn["wn3_p50"].add(wn[2], mm)
                for q,v in zip((10,25,50,75,90),wn,strict=True):
                    if v is not None:
                        self.quantiles[q][0] += pinball(q/100,v,mm)
                        self.quantiles[q][1] += 1
        # A mediana condicional responde a outra pergunta. Suas ausências
        # ficam no denominador de horas realmente chuvosas.
        if mm is not None and mm >= .2:
            self.wet.add(app["wet_median"], mm)
        for key, x, threshold in (("rain",app["pop"],.2), ("heavy",app["p6"],6)):
            y = int(mm >= threshold) if mm is not None else None
            self.all[key].add(x,y)
            ref = row[key]
            if y is None or x is None or not all(m in ref for m in (*MODELS,"equal",*ENSEMBLES)):
                continue
            if key=="rain":
                self.complete += 1
            group = self.common[key]
            for model,p in {"app":x,**ref}.items():
                if model not in group:
                    group[model] = Scores(.30)
                group[model].add(p,y)

    def result(self):
        def metric(a):
            stats = a.summary()
            return {k:stats[k] for k in ("n","brier","hits","false_alarms","misses",
                    "correct_negatives","pod","far","absolute_calibration_gap")}
        def volumes(series):
            return {k: {name:value for name,value in stats.summary().items() if name in ("n","mae","bias")}
                    for k,stats in series.items()}
        return dict(opportunities=self.n, measured=self.measured, from_ghcnh=self.from_ghcnh,
                    unique_hours=len(self.hours),
                    sites=len(self.sites), paired_rain=self.complete, coverage=ratio(self.complete,self.n),
                    app_all={k:v.summary() for k,v in self.all.items()},
                    paired={k:{m:metric(v) for m,v in group.items()} for k,group in self.common.items()},
                    paired_volume_mm=volumes(self.volume), conditional_on_wet_mm=self.wet.summary(),
                    retrospective_only=dict(volume_mm=volumes(self.paired_wn),
                        wn3_pinball={q:dict(n=n,loss_mm=total/n) for q,(total,n) in self.quantiles.items()}))


def evaluate(data, archive, clock=s.now, days=30):
    cutoff = clock()
    since = cutoff - timedelta(days=days)
    counts = Counter()
    files, panels = batches(data, since, cutoff, counts)
    sites = {p["point_id"]:p for panel in (s.STATIONS,s.CEMADEN) for p in s.read_panel(panel)}
    engine = version()
    snapshots = []
    for batch in reversed(files["forecasts"]):  # fechar primeiro a decisão mais recente
        panel = panels[batch[2]["panel_sha256"]]
        if panel not in NETWORK:
            continue
        item = snapshot(batch,archive,panel,sites,engine,clock,counts)
        if item:
            snapshots.append(item)
    # As medições ficam sempre fora do processo que calcula o algoritmo.
    obs = observations(files, panels, sites, since, cutoff, counts)
    wn = historical(files["hindcasts"], counts)
    groups = defaultdict(Group)
    versions = defaultdict(Counter)
    versions[engine['release'],engine['engine']]  # incluir versão sem coletas
    seen = defaultdict(set)
    for meta, path in reversed(snapshots):
        state = versions[meta["release"],meta["engine"]]
        state["batches"] += 1
        original, generated = map(utc,(meta["decision_at"],meta["generated_at"]))
        source = NETWORK[meta["panel"]]
        total = 0
        for end in [end for end in seen if end <= original]:
            del seen[end]
        for row in read(path):
            total += 1
            state["captured"] += 1
            end = utc(row["end"])
            start = end-HOUR
            if end >= cutoff:
                state["pending"] += 1
                counts["pending"] += 1
                continue
            if original > start or generated < original:
                raise ValueError("intervalo inválido no arquivo operacional")
            # Não usar um método escolhido depois de observar os resultados.
            # Lotes antigos (>30 min ao gerar), inclusive recuperações, ficam separados.
            prospect = generated < start and generated-original <= HOUR/2
            phase = "prospective" if prospect else "replay"
            lead = horizon((start-(generated if prospect else original))/HOUR)
            point = row["point"]
            key = source,point,lead,phase
            if key in seen[end]:
                state["overlap"] += 1
                counts["overlap"] += 1
                continue
            seen[end].add(key)
            match = obs.get((point,source,end))
            mm = numeric(match.values.get("precipitation_mm"),0) if match else None
            via_ghcnh = False
            if source == "INMET" and mm is None:
                backup = obs.get((point, "NOAA-GHCNh", end))
                if backup:
                    value = numeric(backup.values.get("precipitation_mm"), 0)
                    if value is not None and value <= 500:
                        mm, via_ghcnh = value, True
            group = groups[(phase,meta["release"],meta["engine"],source,row["region"],lead)]
            group.add(row,end,mm,wn.get((point,end)),via_ghcnh)
            state["unmeasured" if mm is None else phase] += 1
        if total != meta["records"]:
            raise ValueError("contagem inválida no arquivo operacional")
    rows = [dict(phase=phase,release=release,engine=code,source=src,region=region,lead=lead,
                 provisional=src=="CEMADEN",**group.result())
            for (phase,release,code,src,region,lead),group in sorted(groups.items())]
    return dict(schema=1,as_of=s.iso(cutoff),since=s.iso(since),counts=counts,
                current=engine, versions=[dict(release=v, engine=k, **stats)
                                          for (v,k),stats in versions.items()],
                snapshots=len(snapshots),groups=rows, status="descriptive_only",publish_allowed=False)


def markdown(report):
    recovered = sum(r["from_ghcnh"] for r in report["groups"])
    lines=["# Previsão do aplicativo nos instrumentos", "",
           f'Corte das observações em {report["as_of"]}. Foram lidos {report["snapshots"]} lotes. '
           f'{report["counts"].get("pending",0)} previsões de ponto e hora ainda aguardam a validade.', "",
           "O cálculo usa o código do aplicativo em uma estação por vez. Inclui quatro modelos "
           "detalhados e três conjuntos. Ficam de fora deslocamento, pontos vizinhos, modelos extras, "
           "rodadas anteriores e a API do Google. A série do Cemaden é provisória.", "",
           f'Avaliamos **{recovered} {"previsão" if recovered == 1 else "previsões"}** '
           "com chuva do INMET recuperada pelo arquivo GHCNh da NOAA. Só usamos o arquivo "
           "quando falta a chuva da mesma estação e hora, sem reprovação de qualidade. "
           "Uma medição pode avaliar previsões de diferentes antecedências.", "",
           "Chuva de pelo menos 0,2 mm na hora, com aviso experimental a partir de 30%. "
           "O Brier é o erro quadrático médio das probabilidades. Menor é melhor. "
           "Comparamos as mesmas horas completas. A referência dá pesos iguais aos três conjuntos. "
           "Amostras curtas e horas secas podem favorecer indicadores enganosos. "
           "Este diagnóstico não escolhe modelos nem altera os pesos da viagem.", "",
           "A coluna WN3 mostra uma comparação retrospectiva de volumes em mm, com amostra própria. "
           "Ela informa quantos pares há e os erros absolutos médios da mediana dos quatro modelos "
           "e do P50 do WeatherNext 3. O horário de emissão do WN3 é desconhecido. "
           "Os percentis não entram no Brier.", ""]
    lines += ["## Cobertura por versão", "",
              "Cada previsão é de um ponto para uma hora. A versão atual está marcada com ★. "
              "Uma hora futura fica pendente. Depois, a falta de medição ainda pode ser resolvida "
              "por uma coleta posterior. Duplicatas ficam fora do placar.", "",
              "| Versão e motor | Lotes | Registradas | Pendentes | Sem medição | Duplicatas | Avaliadas antecipadamente | Reconstituídas com medição |",
              "|---|---:|---:|---:|---:|---:|---:|---:|"]
    for v in report["versions"]:
        mark = " ★" if all(v[k] == report["current"][k] for k in ("release","engine")) else ""
        values = " | ".join(str(v.get(f,0)) for f in
                           ("batches","captured","pending","unmeasured","overlap","prospective","replay"))
        lines.append(f'| {v["release"]} · {v["engine"][:8]}{mark} | {values} |')
    lines.append("")
    def fmt(x):
        return "—" if x is None else f"{x:.3f}".replace(".",",")
    for mode,title in (("prospective","Calculado antes da hora avaliada"),
                       ("replay","Reconstrução com previsões arquivadas, fora do teste prospectivo")):
        lines += ["## "+title,""]
        rows = [r for r in report["groups"] if r["phase"] == mode and r["measured"]]
        if not rows:
            lines.extend(["Ainda não há horas com observações pareadas neste recorte.",""])
            continue
        lines += ["| Versão | Rede | Região | Antecedência | Pares / possíveis | Eventos | Brier app | "
                  "Brier pesos iguais | Falsos / perdas do app | WN3 · pares / erro app / erro P50 |",
                  "|---|---|---|---|---:|---:|---:|---:|---:|---:|"]
        for r in rows:
            a = r["paired"]["rain"].get("app")
            b = r["paired"]["rain"].get("equal")
            wn = r["retrospective_only"]["volume_mm"]
            hit = a["hits"]+a["misses"] if a else "—"
            fa = f'{a["false_alarms"]} / {a["misses"]}' if a else "—"
            lines.append(f'| {r["release"]} · {r["engine"][:7]} | {r["source"]} | {r["region"]} | '
                         f'{r["lead"]} | {r["paired_rain"]}/{r["opportunities"]} | {hit} | '
                         f'{fmt(a and a["brier"])} | {fmt(b and b["brier"])} | {fa} | '
                         f'{wn["wn3_p50"]["n"]} / {fmt(wn["app_median"]["mae"])} / {fmt(wn["wn3_p50"]["mae"])} |')
        lines.append("")
    return "\n".join([*lines, "[Métricas completas](operational.json) · "
                      "[Método e limitações](https://github.com/antrologos/tempo-no-caminho/blob/main/lab/OPERATIONAL.md)", ""])


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--data", type=Path, default=Path("lab/data"))
    cli.add_argument("--output", type=Path, default=Path("lab/reports"))
    args = cli.parse_args()
    report = evaluate(args.data, args.output.parent/"benchmarks")
    atomic(args.output/"operational.json", encode(report))
    atomic(args.output/"operational.md", markdown(report).encode("utf8"))
    print(report["snapshots"], "lotes do aplicativo.", dict(report["counts"]))
    if not report["snapshots"]:
        raise SystemExit("Nenhum lote disponível para o comparador.")


if __name__ == "__main__":
    main()
