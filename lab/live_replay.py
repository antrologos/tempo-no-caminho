"""Reconstituição dos avisos das versões atuais. Nenhuma viagem pessoal ou consulta externa."""
import argparse
from collections import Counter, defaultdict
from datetime import datetime, timedelta
import json
import os
from pathlib import Path
import statistics
import subprocess

from . import operational as op, sources as s, short_verify
from .collect import HOUR, atomic, encode
from .extremes import LAUNCH
from .route_eval import ROUTES, EXPANDED, measured
from .science.archive import ENSEMBLES, MEMBERS, batches, hour_matches, numeric, read_batch, utc
from .wn_verified import LOCK

SCRIPTS = Path(__file__).parent
INTERVALS = (*ROUTES, *EXPANDED)
FIELDS = dict(weather_code="weather_code", temperature_2m="temperature_c", cape="cape_jkg",
              visibility="visibility_m", wind_gusts_10m="gust_kmh", wind_speed_10m="wind_speed_kmh")


def stamp(t):
    return int(t.timestamp()*1000)


def simulate(frames, trips):
    output = subprocess.run(["node", str(SCRIPTS/"live_replay.cjs")], input=encode(dict(frames=frames, trips=trips)),
                            stdout=subprocess.PIPE, check=True, timeout=120,
                            env={"PATH": os.environ.get("PATH", os.defpath), "TZ": "UTC"})
    values = json.loads(output.stdout)
    if len(values["trips"]) != len(trips) or len(values["frames"]) != len(frames):
        raise ValueError("quantidade de passagens divergente")
    return values


def inputs(batch, sites, network, since, cut, counts):
    decision = batch[0]
    rows = defaultdict(dict)
    for line in read_batch(batch, counts):
        end = utc(line["valid_at"])
        at = end-HOUR
        site = line["point_id"]
        if sites[site]["network"] != network:
            raise ValueError("instrumento de outra rede")
        if not hour_matches(line, end, required=True) or not since-HOUR <= at < cut+HOUR:
            continue
        if at > decision+13*HOUR or at < decision-HOUR:
            continue
        table = rows[site, at]
        key = line["model"]
        if key in table:
            raise ValueError("previsão duplicada")
        v = line["values"]
        if key in ENSEMBLES:
            members = v.get("members_mm")
            if isinstance(members, list) and len(members) == MEMBERS[key[9:]][1]:
                table[key] = [numeric(m, 0) for m in members]
        elif key in op.MODELS:
            table[key] = {field:numeric(v.get(raw)) for field,raw in FIELDS.items()}
            table[key]["mm"] = numeric(v.get("precipitation_mm"),0)
            if line["quality"] != "missing":
                for lag, field in (("prev","previous_mm"), ("next","next_mm")):
                    table[key][lag] = numeric(line.get(field),0)
    for (site, at), values in rows.items():
        if not (since <= at and at+HOUR <= cut and decision < at <= decision+12*HOUR):
            continue
        core = {}
        for model in op.MODELS:
            row = values.get(model, {})
            before = rows.get((site, at-HOUR),{}).get(model,{})
            after = rows.get((site, at+HOUR),{}).get(model,{})
            core[model] = dict(row, start={k:before.get(k) for k in FIELDS},
                               prev=before.get("mm",row.get("prev")), next=after.get("mm",row.get("next")))
        yield (site, at), dict(at=stamp(at), decision=stamp(decision),core=core,
                               ens={k:values[k] for k in ENSEMBLES if k in values})


def grade(values):
    pairs = [(x, y) for x,y in values if x is not None and y is not None]
    return dict(n=len(pairs), hits=sum(x and y for x,y in pairs),
                misses=sum(not x and y for x,y in pairs), false_alarms=sum(x and not y for x,y in pairs),
                correct_negatives=sum(not x and not y for x,y in pairs))


def lead(times):
    values = [x for x in times if x is not None]
    return dict(n=len(values), median=statistics.median(values) if values else None,
                before=sum(x>0 for x in values), at=sum(x==0 for x in values))


def passages(rows):
    # A mesma amostra para aviso inicial, com atualização e apresentação no painel.
    complete = [r for r in rows if r["mm"] is not None and r.get("complete")]
    def score(field):
        return grade((r[field]>=2 if field in ("departure","arrival") else r[field] is not None,
                      r["mm"]>=2) for r in complete)
    rain = [r for r in complete if r["mm"]>=2]
    return dict(total=len(rows), predicted=sum(r["complete"] for r in rows),
                measured=sum(r["mm"] is not None for r in rows), paired=len(complete),
                updates=sum(r["updates"] for r in complete), changed=sum(r["changed"] for r in complete),
                withdrawn=sum(r["withdrawn"] for r in complete),
                with_chance=sum(r["chance"]>=.3 for r in rain),
                with_thunder=sum(r["thunder"] is not None for r in rain),
                with_early_thunder=sum((r["thunder"] or 0)>0 for r in rain),
                repeats=sum(max(r["tones"]-1,0) for r in complete),
                initial=score("departure"), final=score("arrival"), visual=score("visual"), audio=score("audio"),
                leads={k:lead(r[k] for r in complete if r["mm"]>=2) for k in ("visual","audio")})


def evaluate(data, now):
    cut = min(now, LOCK)
    since = max(LAUNCH, cut.replace(minute=0, second=0, microsecond=0) - timedelta(days=7))
    counts = Counter()
    files, panels = batches(data, since-12*HOUR, cut, counts)
    sites = {p["point_id"]: dict(p, network=op.NETWORK[panel.name])
             for panel in (s.STATIONS, s.CEMADEN) for p in s.read_panel(panel)}
    frames, index = [], defaultdict(list)
    for batch in files["forecasts"]:
        panel=panels[batch[2]["panel_sha256"]]
        if panel not in op.NETWORK:
            continue
        for key, frame in inputs(batch, sites, op.NETWORK[panel], since, cut, counts):
            index[key].append(len(frames))
            frames.append(frame)
    trips, names = [], []
    for name, stops in INTERVALS:
        departure = since
        while departure + (stops[-1][1]+1)*HOUR <= cut:
            trip = []
            for station, offset in stops:
                at = departure + offset*HOUR
                trip.append(dict(station=station, at=stamp(at), ids=index.get((station,at),[])))
            names.append(name)
            trips.append(trip)
            departure += HOUR
    # Calcular sem disponibilizar as medições ao JavaScript.
    results = simulate(frames,trips)
    obs = op.observations(files, panels, sites, since, cut, counts)

    def rain(site, at):
        return measured(obs, site, sites[site]["network"], at+HOUR, sites[site])[0]

    paired = []
    for (station,at), ids in index.items():
        v=results["frames"][ids[-1]]
        mm=rain(station,at)
        if v["level"] is not None and v["heavy"] is not None and mm is not None:
            paired.append((v["level"]>=3, v["heavy"], mm>=6))
    audit=defaultdict(list)
    for name, trip, outcome in zip(names, trips, results["trips"], strict=True):
        for stop,r in zip(trip,outcome["stops"],strict=True):
            at = utc_from_ms(stop["at"])
            r["mm"] = rain(stop["station"], at)
            r["station"] = stop["station"]
            r["at"] = s.iso(at)
            r["complete"] = "departure" in r and "arrival" in r and all(
                results["frames"][i]["level"] is not None for i in stop["ids"]
                if frames[i]["decision"] >= trip[0]["at"])
            for key in ("last_level","last_id"):
                r.pop(key,None)
            audit[name].append(r)
    scores=passages([r for rows in audit.values() for r in rows])
    return dict(as_of=s.iso(now),since=s.iso(since),until=s.iso(cut),scope="retrospective",
                version=json.loads((SCRIPTS.parent/"package.json").read_text())["version"],
                point_version="1.1.1", route_count=len(INTERVALS), departures=len(trips),
                stations=dict(possible=len(index),path=grade((x,y) for x,_,y in paired),
                              point=grade((x,y) for _,x,y in paired)),
                simulated=scores, routes={k:passages(rows) for k,rows in audit.items()},
                audit=audit, synthetic=short_verify.verify()["sweep"])


def utc_from_ms(ms):
    return datetime.fromtimestamp(ms/1000, s.UTC)


def markdown(z):
    x, a = z["simulated"], z["stations"]
    def table(pairs):
        return ['| Indicação | Pares | Detectadas | Sinais falsos | Perdas | Seco correto |',
                '|---|---:|---:|---:|---:|---:|']+[
            f"| {title} | {row['n']} | {row['hits']} | {row['false_alarms']} | {row['misses']} | {row['correct_negatives']} |"
            for title,row in pairs]
    lines=['# O que apareceria durante a viagem?', '',
           f"Reconstituição de {z['since']} até {z['until']} com o Caminho {z['version']} e a regra do Ponto {z['point_version']}.",
           '', 'Avaliamos o código atual com previsões abertas que já existiam antes de cada hora. '
           'A viagem, o áudio e o GPS são simulados. Não há registros pessoais nem notificações reais.', '',
           '## Chuva forte nas estações', '',
           'Conferimos sinais de intensidade com o acumulado de pelo menos 6 mm na hora. '
           'Uma pancada breve pode ficar abaixo desse volume. A regra inclui códigos meteorológicos. '
           'Usamos a última previsão anterior à hora e os pontos disponíveis nos dois aplicativos.', '',
           *table([("Caminho · risco visual no trecho",a["path"]), ("Ponto · indicação de chuva forte",a["point"])]),
           '', '## Chuva moderada ou mais intensa ao dirigir', '',
           f"Em {z['departures']} saídas simuladas nos {z['route_count']} trajetos, {x['total']} passagens foram programadas. "
           f"Houve previsão suficiente em {x['predicted']}, medição em {x['measured']} e ambas em {x['paired']}.",
           '', 'Para conferir o aviso de chuva moderada ou mais intensa, usamos pelo menos 2 mm na hora iniciada na passagem. '
           'Um aviso que aparece várias vezes conta uma vez por passagem. A coluna de perdas indica quantas horas atingiram esse volume sem o sinal correspondente.', '',
           *table([("Risco calculado na saída",x["initial"]),("Risco atualizado na passagem",x["final"]),
                   ("Apareceu no painel principal",x["visual"]),("Acionaria som por chuva",x["audio"])]),
           '', f"Das {x['final']['hits']+x['final']['misses']} passagens com 2 mm ou mais, "
           f"{x['with_chance']} tinham chance de chuva comum de pelo menos 30% no ponto e "
           f"{x['with_thunder']} exibiram trovoada no painel ({x['with_early_thunder']} antes da passagem). "
           "Essas indicações podem coincidir e não contam como avisos de intensidade.",
           '', f"Nas passagens com dados completos, houve {x['updates']} atualizações e {x['changed']} mudanças no nível de risco. "
           f"Em {x['withdrawn']} passagens o painel deixou de indicar chuva até a chegada ao ponto. "
           f"Foram {x['repeats']} toques adicionais, inclusive agravamentos.", '']
    for key, label in (("visual","Painel"),("audio","Som")):
        group=x["leads"][key]
        time='sem mediana' if not group["n"] else f"mediana de {group['median']:g} min de antecedência"
        lines += [f"- {label} nas detecções corretas com {group['before']} antecipadas e {group['at']} só na passagem, {time}."]
    lines+=['','Os pontos são instrumentos públicos distantes entre si. Não simulamos chuva entre eles. '
            'A cada dez minutos o painel pode receber dados novos. Outros riscos podem ocupar o painel. '
            'O teste do som isola a chuva com o áudio ligado. Sem cobertura suficiente, o caso fica fora do placar.',
            '', '## Teste de funcionamento da previsão por minuto', '',
            'Uma pancada fictícia é deslocada minuto a minuto em um percurso de uma hora, sem consulta ao Google. '
            'O teste mede se o aplicativo mostrou ou sinalizou a informação simulada. Ele não mede a previsão do Google.', '']
    for row in z["synthetic"]:
        lines += [f"- Duração de {row['duration_min']} min em {row['scenarios']} posições. "
                  f"Na partida apareceram {row['initial']}, ao longo da viagem {row['with_refresh']} e com toque {row['audible']}. "
                  f"Em {row['advanced']} houve toque antes de a chuva começar."]
    return '\n'.join(lines+['','[Passagens e resultados por rota](live_replay.json) · '
        '[Método e limites](https://github.com/antrologos/tempo-no-caminho/blob/main/lab/NAVEGACAO.md)', '',
        'Fontes Open-Meteo, INMET, Cemaden (leituras provisórias) e NOAA. Horários UTC.'])


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--data",type=Path,required=True)
    cli.add_argument("--output",type=Path,required=True)
    cli.add_argument("--as-of",type=utc)
    args=cli.parse_args()
    result=evaluate(args.data,args.as_of or s.now())
    report=markdown(result)
    atomic(args.output/"live_replay.json",encode(result))
    atomic(args.output/"live_replay.md",(report+'\n').encode())
