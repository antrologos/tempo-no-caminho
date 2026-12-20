"""Comparação pareada de regras abertas no INMET, última rodada elegível por hora."""
from collections import defaultdict
from datetime import timedelta
from statistics import median
from math import exp

from .archive import CORE, HOUR, MODELS, numeric
from .metrics import Scores


FIELDS = {
    "temperature_c": ("Temperatura (°C)", timedelta(), -90, 60),
    "dew_point_c": ("Ponto de orvalho (°C)", timedelta(), -90, 60),
    "relative_humidity_pct": ("Umidade (p.p.)", timedelta(), 0, 100),
    "wind_speed_kmh": ("Vento (km/h)", timedelta(minutes=10), 0, 450),
    "gust_kmh": ("Rajada (km/h)", HOUR, 0, 450),
}
CUTS = (35, 45, 60)


def humidity(t, td):
    """Magnus sobre água líquida, em fração. Tolerância de arredondamento de 0,2 °C."""
    if t is not None and td is not None and td <= t + .2 and t <= 60:
        return min(1., exp(17.625*(td/(243.04+td) - t/(243.04+t))))
    return None


def value(row, key, forecast):
    if forecast and key == "relative_humidity_pct":
        rh = humidity(numeric(row.get("temperature_c"), -90), numeric(row.get("dew_point_c"), -100))
        return rh * 100 if rh is not None else None
    field = "wind_speed_10min_kmh" if not forecast and key == "wind_speed_kmh" else key
    _, _, low, high = FIELDS[key]
    x = numeric(row.get(field), low)
    return x if x is not None and x <= high else None


class Surface:
    def __init__(self):
        self.latest = {}

    def capture(self, point, end, region, decision, frame):
        # A escolha precede a leitura da medição e a checagem de completude.
        for key, (_, duration, _, _) in FIELDS.items():
            if decision >= end or decision > end - duration:
                continue
            index = point, end, key
            if index in self.latest and self.latest[index][0] >= decision:
                continue
            xs = tuple(value(frame.get(model, {}), key, True) for model in MODELS)
            self.latest[index] = decision, region, xs

    def summarize(self, obs):
        groups = defaultdict(Group)
        for (point, end, key), (decision, region, xs) in sorted(self.latest.items()):
            match = obs.get((point, "INMET", end))
            y = (value(match.values, key, False)
                 if match and match.observed > decision and not match.rejected and not match.missing
                 else None)
            hours = (end - FIELDS[key][1] - decision) / HOUR
            lead = "0-6h" if hours < 6 else "6-24h" if hours < 24 else "24h+"
            for segment in ("total", "region/" + region, "lead/" + lead):
                groups[segment, key].add(key, xs, y, point, end)
        return [g.report(segment, key) for (segment, key), g in sorted(groups.items())]


class Group:
    def __init__(self):
        self.n = self.measured = self.complete = self.equal_ifs = 0
        self.stations, self.hours = set(), set()
        self.scores = defaultdict(Scores)
        self.alarms = defaultdict(lambda: defaultdict(lambda: Scores(0.5)))

    def add(self, key, xs, y, point, end):
        self.n += 1
        self.measured += y is not None
        self.complete += None not in xs
        if y is None or None in xs:
            return
        self.stations.add(point)
        self.hours.add(end)
        models = dict(zip(MODELS, xs, strict=True))
        core = [models[k] for k in CORE]
        self.equal_ifs += models["best_match"] == models["ecmwf_ifs"]
        models["median"] = median(core)
        if key in ("wind_speed_kmh", "gust_kmh"):
            models["max"] = max(core)
        for name, x in models.items():
            self.scores[name].add(x, y)
            if key == "gust_kmh":
                for cut in CUTS:
                    self.alarms[cut][name].add(int(x >= cut), int(y >= cut))

    def report(self, segment, key):
        def events(score):
            return dict(hits=score.tp, false_alarms=score.fp, misses=score.fn,
                        correct_negatives=score.tn)
        return dict(segment=segment, field=key, opportunities=self.n, measured=self.measured,
                    complete_forecasts=self.complete, points=len(self.stations), hours=len(self.hours),
                    best_equals_ifs=self.equal_ifs, paired=self.scores["median"].n,
                    errors={name: score.summary() for name, score in self.scores.items()},
                    alarms={str(cut): {name: events(s) for name, s in scores.items()}
                            for cut, scores in self.alarms.items()})


def markdown(rows):
    if not rows:
        return []
    lines = ["", "## Indicadores nas mesmas estações do INMET", "",
             "Cada linha usa a última rodada regular elegível por estação e hora, com medição, "
             "previsão principal do Ponto e quatro modelos completos. Os erros absolutos médios "
             "estão na unidade do indicador. O Caminho aberto usa a mediana para temperatura "
             "e o máximo para vento e rajada. A umidade é estimada com temperatura e ponto de orvalho.",
             "", "| Indicador | Pares / previstos | Ponto | Mediana | Máximo |",
             "|---|---:|---:|---:|---:|"]
    totals = {r["field"]: r for r in rows if r["segment"] == "total"}
    for key, (label, *_) in FIELDS.items():
        if key not in totals:
            continue
        r = totals[key]
        def mae(name):
            x = r["errors"].get(name, {}).get("mae")
            return "—" if x is None else f"{x:.2f}".replace(".", ",")
        lines.append(f"| {label} | {r['paired']} / {r['opportunities']} | "
                     f"{mae('best_match')} | {mae('median')} | {mae('max')} |")
    alarms = totals.get("gust_kmh", {}).get("alarms")
    if alarms:
        lines += ["", "**Rajadas** · acertos / falsos avisos / perdas. Um erro médio menor pode "
                  "vir junto de mais perdas de rajadas perigosas.", "",
                  "| Limiar | Ponto | Mediana | Máximo |", "|---|---:|---:|---:|"]
        for cut in CUTS:
            def counts(name):
                s = alarms[str(cut)][name]
                return f"{s['hits']} / {s['false_alarms']} / {s['misses']}"
            lines.append(f"| {cut} km/h | {counts('best_match')} | {counts('median')} | {counts('max')} |")
    lines += ["", "Os cinco produtos podem compartilhar dados e modelos. O JSON em "
              "`surface` detalha coincidências com o IFS, regiões e antecedências. "
              "Este recorte exclui viagens, o Google Weather e as notificações reais.", ""]
    return lines
