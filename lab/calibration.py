"""Reconstituição temporal de correções de chuva, restrita à exploração pública."""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import datetime
from math import nextafter
from pathlib import Path

from . import isotonic, paired_sources, shadow as sh, sources as s
from .collect import HOUR, atomic, encode
from .science.archive import batches, utc
from .science.metrics import Scores, ratio
from .science.models import predict as sigmoid
from .shadow_models import _logit

TRAIN = 7 * sh.DAY
TEST = 7 * sh.DAY
ALERT = sh.ex.ALERT
METHODS = dict(app="Original", base_rate="Frequência passada", logistic="Logística do ensaio",
               bayes="Bayes hierárquico", iso="Isotônica", pooled="Logística por par",
               local="Região × prazo", context="Região × prazo × tipo",
               preserve="Mesma decisão a 30%")
TYPES = {"dry": "Sem indicação de precipitação", "drizzle": "Garoa", "rain": "Chuva",
         "showers": "Pancadas", "storm": "Trovoada", "other": "Outro ou ausente"}
PENALTY = 8.


def rain_type(code):
    """Código WMO previsto no best_match, nunca uma classificação da chuva observada."""
    if type(code) not in (int, float):
        return "other"
    for key, codes in (("dry", (0, 1, 2, 3, 45, 48)), ("drizzle", (51, 53, 55, 56, 57)),
                       ("rain", (61, 63, 65, 66, 67)), ("showers", (80, 81, 82)),
                       ("storm", (95, 96, 99))):
        if code in codes:
            return key
    return "other"


@dataclass(frozen=True, slots=True)
class Forecast:
    decision: datetime
    end: datetime
    point: str
    region: str
    kind: str
    version: str
    probabilities: dict

    def features(self, task):
        start = self.end - HOUR
        ahead = (start - self.decision) / HOUR
        if not 0 <= ahead < 72 or self.end > sh.LOCK:
            raise ValueError("Hora fora da exploração")
        lead = sh.lead(ahead)
        return dict(day=start.date().isoformat(), point=self.point, region=self.region,
                    lead=lead, horizon=("0-2h" if ahead < 2 else "2-6h" if ahead < 6 else lead),
                    kind=self.kind, p=self.probabilities[task])


def snapshots(data, files, panels, begin, cut, counts):
    # selected percorre os lotes em ordem inversa. Basta reter um best_match por vez.
    lookup = {batch[2]["sha256"]: batch for batch in files["forecasts"]}
    previous = None
    for meta, row, end, _ in sh.ex.selected(files, panels, data.parent/"benchmarks",
                                            sh.SITES, begin, cut, counts):
        decision = utc(meta["decision_at"])
        if end-HOUR >= decision+72*HOUR:
            counts["outside_leads"] += 1
            continue
        if previous != meta["input"]:
            previous = meta["input"]
            source = paired_sources.provider(lookup[previous], sh.SITES)
        best = source.get((row["point"], end), {})
        chances = {"point": sh.probability(best.get("provider_probability"))}
        for key, (field, _) in sh.ex.EVENTS.items():
            chances[key] = sh.probability(row["app"].get(field))
        yield Forecast(decision, end, row["point"], row["region"],
                       rain_type(best.get("weather_code")), meta["release"]+"/"+meta["engine"], chances)


def cell(x):
    return x["region"], x["horizon"], x["kind"]


def offset(pairs):
    """Intercepto local com o logito da logística comum como termo fixo."""
    shift = 0.
    for _ in range(40):
        gradient = PENALTY * shift
        curvature = PENALTY
        for z, y in pairs:
            p = sigmoid((shift, 1.), z)
            gradient += p-y
            curvature += p*(1-p)
        step = gradient/curvature
        if abs(step) < 1e-8:
            return shift
        shift -= max(-1., min(1., step))
    raise ValueError("O intercepto local não convergiu")


def fit(rows):
    """Mesmas linhas para todos. Isolar o efeito do contexto do efeito dos pesos."""
    pairs = [(r["p"], r["y"]) for r in rows]
    pooled = isotonic.fit_logistic(pairs)
    if pooled["blocked_by"]:
        return dict(blocked_by=pooled["blocked_by"])
    a, b = pooled["coefficients"]
    groups = defaultdict(list)
    for x in rows:
        z = a+b*_logit(x["p"])
        group = cell(x)
        for key in (group[:2], group):
            groups[key].append((z, x["y"]))
    return dict(blocked_by=[], pooled=pooled, iso=isotonic.fit(pairs), trial=sh.methods.fit(rows),
                shifts={key: offset(values) for key, values in groups.items()})


def predict(model, x):
    if model["blocked_by"]:
        return None
    base = sh.methods.predict(model["trial"], x)
    a, b = model["pooled"]["coefficients"]
    z = a+b*_logit(x["p"])
    group = cell(x)
    context = sigmoid((model["shifts"].get(group, 0.), 1.), z)
    # Sensibilidade a uma restrição explícita, não uma política de aviso.
    preserve = max(context, ALERT) if x["p"] >= ALERT else min(context, nextafter(ALERT, 0.))
    return dict(app=x["p"], base_rate=base["base_rate"], bayes=base["bayes"],
                logistic=base["logistic"], iso=isotonic.predict(model["iso"], x["p"]),
                pooled=sigmoid((0., 1.), z),
                local=sigmoid((model["shifts"].get(group[:2], 0.), 1.), z),
                context=context, preserve=preserve)


def alternatives(models, row):
    predictions = {}
    for task, p in row.probabilities.items():
        if p is not None:
            predictions[task] = predict(models[task], row.features(task))
    if predictions.get("heavy"):
        if not predictions.get("rain"):
            predictions["heavy"] = None
        else:
            if predictions["heavy"]["app"] > predictions["rain"]["app"]:
                raise ValueError("Probabilidades originais incoerentes")
            for k in METHODS:
                if k != "app":
                    predictions["heavy"][k] = min(predictions["heavy"][k], predictions["rain"][k])
    return predictions


class Comparison:
    """Um conjunto comum para todos os métodos, com contagens de mudanças individuais."""
    def __init__(self, detailed=False):
        self.detailed = detailed
        self.scores = {k: Scores(ALERT) for k in METHODS}
        self.days, self.wet_days, self.stations = set(), set(), set()
        self.changes = defaultdict(Counter)
        self.thresholds = defaultdict(Counter)

    def add(self, x, y, predictions):
        if any(sh.probability(predictions.get(k)) is None for k in METHODS):
            raise ValueError("Comparação sem um conjunto comum de probabilidades")
        self.days.add(x["day"])
        self.stations.add(x["point"])
        if y:
            self.wet_days.add(x["day"])
        alarm = predictions["app"] >= ALERT
        for k, score in self.scores.items():
            p = predictions[k]
            score.add(p, y)
            if not self.detailed:
                continue
            if (p >= ALERT) != alarm:
                change = ("lost" if y else "false_removed") if alarm else ("recovered" if y else "false_added")
                self.changes[k][change] += 1
            for threshold in (.1, .5):
                self.thresholds[k, threshold]["misses"] += int(p < threshold and y)
                self.thresholds[k, threshold]["false_alarms"] += int(p >= threshold and not y)

    def summary(self):
        ref = self.scores["app"]
        scores = {}
        for key, score in self.scores.items():
            v = score.summary()
            diff = dict(delta_brier=ratio(score.se-ref.se, ref.n),
                        delta_false=score.fp-ref.fp, delta_misses=score.fn-ref.fn)
            scores[key] = dict(brier=v["brier"], bias=v["mean_probability_bias"],
                               hits=score.tp, false_alarms=score.fp, misses=score.fn,
                               regressions=[k for k, n in diff.items() if n is not None and n > 0],
                               **diff)
            if self.detailed:
                scores[key].update(changes=self.changes[key], bins=v["reliability"],
                                   sensitivity={str(t): self.thresholds[key, t] for t in (.1, .5)},
                                   absolute_gap=v["absolute_calibration_gap"])
        return dict(n=ref.n, events=ref.tp+ref.fn, stations=len(self.stations), days=len(self.days),
                    event_days=len(self.wet_days), scores=scores)


class Evaluation:
    def __init__(self):
        self.gaps = Counter()
        self.seen = Counter()
        self.total = Comparison(detailed=True)
        self.groups = defaultdict(Comparison)

    def add(self, row, mm, task, forecasts, shifts):
        if mm is None:
            self.gaps["observation"] += 1
            return
        if row.probabilities[task] is None:
            self.gaps["original"] += 1
            return
        y = sh.outcome(task, mm)
        if not forecasts:
            self.gaps["no_fit"] += 1
            self.gaps["events_without_fit"] += y
            return
        x = row.features(task)
        key = cell(x)
        self.seen["local"] += key[:2] in shifts
        self.seen["context"] += key in shifts
        self.total.add(x, y, forecasts)
        for name, value in (("region", x["region"]), ("lead", x["horizon"]), ("type", x["kind"]),
                            ("cell", "/".join(key)), ("day", x["day"]), ("version", row.version)):
            self.groups[name, value].add(x, y, forecasts)

    def result(self):
        groups = defaultdict(dict)
        for (dimension, value), group in sorted(self.groups.items()):
            groups[dimension][value] = group.summary()
        total = self.total.summary()
        eligible = total["n"] + self.gaps["no_fit"]
        return dict(total=total, groups=groups, gaps=self.gaps, eligible=eligible, seen_in_training=self.seen,
                    coverage=ratio(total["n"], eligible))


def observations(files, panels, begin, cutoff):
    """Reabrir só os lotes que já existiam no corte, inclusive em caso de revisão."""
    inputs = {k: [b for b in files[k] if begin <= b[0] < cutoff]
              for k in ("inmet", "ghcnh", "cemaden")}
    return sh.op.observations(inputs, panels, sh.SITES, begin, cutoff, Counter())


def train(rows, obs, begin, cutoff):
    bags = {k: [] for k in sh.TASKS}
    for row in rows:
        if not (begin <= row.end-HOUR and row.end < cutoff):
            continue
        mm = sh.observation(obs, row.point, row.end)
        if mm is None:
            continue
        for k, p in row.probabilities.items():
            if p is not None:
                bags[k].append(dict(row.features(k), y=sh.outcome(k, mm)))
    fits = {k: fit(samples) for k, samples in bags.items()}
    support = {k: dict(n=len(v), days=len({x["day"] for x in v}), events=sum(x["y"] for x in v),
                       blocked_by=fits[k]["blocked_by"], digest=s.digest(encode(v)))
               for k, v in bags.items()}
    return fits, support


def block(decision):
    return decision.replace(hour=decision.hour//6*6, minute=0, second=0, microsecond=0)


def evaluate(data, clock=s.now):
    cut = min(clock(), sh.LOCK)
    midnight = cut.replace(hour=0, minute=0, second=0, microsecond=0)
    since = min(cut, max(sh.ex.LAUNCH.replace(hour=0), midnight-TEST+sh.DAY))
    begin = max(sh.ex.LAUNCH, since-TRAIN)
    counts = Counter()
    files, panels = batches(data, begin-72*HOUR, cut, counts)
    # Fixar o treino na primeira coleta do painel, ainda que uma atualização
    # substitua todas as suas previsões antes de verificar os resultados.
    cutoffs = {}
    for decision, _, info in files["forecasts"]:
        if panels[info["panel_sha256"]] in sh.op.NETWORK:
            cutoffs.setdefault(block(decision), decision)
    rows = sorted(snapshots(data, files, panels, begin, cut, counts),
                  key=lambda row: (row.decision, row.end, row.point))
    folds = defaultdict(list)
    for row in rows:
        if row.decision >= since:
            folds[cutoffs[block(row.decision)]].append(row)
    final = observations(files, panels, begin, cut) if folds else {}
    results = {k: Evaluation() for k in sh.TASKS}
    history = []
    for cutoff, tests in folds.items():
        start = min(cutoff, max(sh.ex.LAUNCH, cutoff-TRAIN))
        obs = observations(files, panels, start, cutoff) if start < cutoff else {}
        models, support = train(rows, obs, start, cutoff)
        history.append(dict(cutoff=s.iso(cutoff), begin=s.iso(start), tasks=support, tests=len(tests)))
        for row in tests:
            estimates = alternatives(models, row)
            mm = sh.observation(final, row.point, row.end)
            for task in sh.TASKS:
                results[task].add(row, mm, task, estimates.get(task), models[task].get("shifts", {}))
    return dict(schema=1, status="exploratory_replay", publish_allowed=False, as_of=s.iso(cut),
                since=s.iso(since), lock=s.iso(sh.LOCK), counts=counts, alert=ALERT, folds=history,
                selected=sum(map(len, folds.values())), methods=METHODS, types=TYPES,
                tasks={k: v.result() for k, v in results.items()})


def markdown(report):
    def number(v):
        return "—" if v is None else f"{v:.5f}".replace(".", ",")

    def delta(method):
        return f'{number(method["delta_brier"])} / {method["delta_false"]:+} / {method["delta_misses"]:+}'

    lines = ["# A correção da chance de chuva depende da região, do prazo e do tipo previsto?", "",
             f'Coletas desde {report["since"]}. Corte exclusivo em {report["as_of"]}, em UTC. '
             f'{report["selected"]} combinações de estação e hora com previsão em tempo hábil.', "",
             "**Reconstituição exploratória.** Ajustamos cada método só com medições já disponíveis antes "
             "da primeira coleta do bloco de seis horas. Os dias de teste podem ter sido examinados antes. "
             "Nada muda nos aplicativos.", "",
             "Cada alvo usa os mesmos pares para todos os métodos. Brier menor é melhor. "
             "Falsos e perdas simulam um aviso a partir de 30%. A última linha de cada tabela principal "
             "preserva essa decisão por construção. Outros cortes podem ter resultados diferentes.", "",
             "Nos recortes, cada coluna mostra a diferença frente ao original em **Brier / falsos / perdas**. "
             "Valores positivos indicam piora. Uma tempestade pode atingir vários instrumentos e horas. "
             "Confira os dias com eventos antes de interpretar diferenças pequenas.", ""]
    for task, title in sh.TASKS.items():
        result = report["tasks"][task]
        total = result["total"]
        gaps = result["gaps"]
        lines += [f"## {title}", "",
                  f'{total["n"]} pares de {result["eligible"]} com medição e probabilidade original. '
                  f'Estações avaliadas · {total["stations"]}. Ocorrências · {total["events"]}. '
                  f'Dias com evento / dias de teste · {total["event_days"]} / {total["days"]}.', "",
                  f'Sem medição · {gaps.get("observation", 0)}. Com medição e sem probabilidade original · '
                  f'{gaps.get("original", 0)}. Sem ajuste comum · {gaps.get("no_fit", 0)}, incluindo '
                  f'{gaps.get("events_without_fit", 0)} ocorrências.', ""]
        if not total["n"]:
            lines += ["Ainda sem pares para comparar os métodos.", ""]
            continue
        lines += ["| Método | Brier | Δ Brier | Viés médio | Detectadas | Falsos | Perdas |",
                  "|---|---:|---:|---:|---:|---:|---:|"]
        for k, title in METHODS.items():
            v = total["scores"][k]
            lines.append(f'| {title} | {number(v["brier"])} | {number(v["delta_brier"])} | '
                         f'{number(v["bias"])} | {v["hits"]} | {v["false_alarms"]} | {v["misses"]} |')
        scores = total["scores"]
        seen = result["seen_in_training"]
        change = scores["context"]["brier"] - scores["local"]["brier"]
        lines += ["", "O viés é a probabilidade média menos a frequência observada. "
                  f'Acrescentar o tipo previsto ao ajuste por região e prazo mudou o Brier em {number(change)}. '
                  f'Em {seen["local"]} pares havia exemplos da mesma região e prazo no treino. '
                  f'Em {seen["context"]} também havia o mesmo tipo previsto. '
                  "Para combinações inéditas, o ajuste usa a logística por par.", "",
                  "O tipo vem do código de tempo do Open-Meteo na mesma rodada. "
                  "Mesmo sem sinal de precipitação nesse código, pode chover.", "",
                  "| Recorte | Pares | Eventos | Dias | Logística do ensaio | Isotônica | Bayes | Região × prazo × tipo |",
                  "|---|---:|---:|---:|---:|---:|---:|---:|"]
        for dimension in ("region", "lead", "type"):
            for name, group in result["groups"][dimension].items():
                label = TYPES[name] if dimension == "type" else name
                changes = " | ".join(delta(group["scores"][k]) for k in ("logistic", "iso", "bayes", "context"))
                lines.append(f'| {label} | {group["n"]} | {group["events"]} | {group["days"]} | {changes} |')
        lines.append("")
    lines += ["[Histórico diário, regressões, cruzamentos, versões e curvas de calibração](calibration.json) · "
              "[Método e limites](https://github.com/antrologos/tempo-no-caminho/blob/main/lab/CALIBRACAO.md)", "",
              "Fontes abertas de Open-Meteo, INMET, Cemaden e NOAA-GHCNh. Leituras do Cemaden sujeitas a revisão. "
              "A confirmação de br-rain-v1 permanece fora desta análise.", ""]
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--as-of", type=utc)
    args = parser.parse_args()
    if not args.data.is_dir() or not (args.data.parent/"benchmarks").is_dir():
        parser.error("Acervo ou fotografias operacionais ausentes")
    if args.as_of and args.as_of > s.now():
        parser.error("O corte não pode estar no futuro")
    report = evaluate(args.data, lambda: args.as_of or s.now())
    body = markdown(report).encode()
    atomic(args.output/"calibration.json", encode(report))
    atomic(args.output/"calibration.md", body)


if __name__ == "__main__":
    main()
