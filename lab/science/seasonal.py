"""Diagnóstico trimestral de modelos em horas comuns. Nenhum ajuste do aplicativo."""
from collections import Counter
from functools import lru_cache
from zoneinfo import ZoneInfo

from .. import sources
from .archive import CORE, ENSEMBLES, HOUR, UTC, utc
from .metrics import Scores, ratio

# As famílias determinística e probabilística são comparações separadas.
# best_match serve de referência, jamais de voto na média.
VISIBILITY = tuple(k for k in CORE if k != "icon_seamless")
TARGETS = {
    "rain_ge_0.2mm": CORE,
    "rain_ge_6mm": CORE,
    "ensemble_ge_0.2mm": ENSEMBLES,
    "ensemble_ge_6mm": ENSEMBLES,
    "gust_ge_45kmh": CORE,
    "visibility_lt_1000m": VISIBILITY,
    "thunder": CORE,
    "fog": CORE,
}
LABELS = {
    "rain_ge_0.2mm": "Chuva ≥0,2 mm",
    "rain_ge_6mm": "Chuva ≥6 mm",
    "ensemble_ge_0.2mm": "Conjuntos ≥0,2 mm",
    "ensemble_ge_6mm": "Conjuntos ≥6 mm",
    "gust_ge_45kmh": "Rajada ≥45 km/h",
    "gust_ge_60kmh": "Rajada ≥60 km/h",
    "visibility_lt_1000m": "Visibilidade <1 km",
    "thunder": "Trovoada",
    "fog": "Nevoeiro",
}
SEASONS = ("DJF", "MAM", "JJA", "SON")


def season(day):
    """O ano de DJF é o do último mês. Dezembro de 2025 inicia DJF 2026."""
    return SEASONS[(day.month % 12)//3], day.year + int(day.month == 12)


@lru_cache(maxsize=4096)
def local_day(end, zone, hourly):
    # Usar o centro da hora de acúmulo. Uma hora encerrada à meia-noite
    # pertence ao dia anterior. Para METAR usar o instante nominal da previsão.
    timestamp = end - HOUR/2 if hourly else end
    return timestamp.astimezone(zone).date()


def season_zone():
    return {p["point_id"]: ZoneInfo(p["timezone"])
            for panel in (sources.POINTS, sources.STATIONS, sources.CEMADEN, sources.EXTRA)
            for p in sources.read_panel(panel)}


class Paired:
    """Contadores por contexto, sem guardar previsões individuais."""

    def __init__(self):
        self.opportunities = self.observations = self.complete = 0
        self.days, self.wet_days, self.dry_days = set(), set(), set()
        self.sites, self.positive_sites = Counter(), Counter()
        self.scores = {}

    def add(self, day, site, observed, predictions, names):
        self.opportunities += 1
        self.observations += int(observed is not None)
        if any(predictions.get(k) is None for k in (*names, "best_match")):
            return
        self.complete += 1
        if observed is None or not site:
            return
        self.days.add(day)
        self.sites[site] += 1
        if observed:
            self.wet_days.add(day)
            self.positive_sites[site] += 1
        else:
            self.dry_days.add(day)
        if not self.scores:
            self.scores = {m: Scores(.30) for m in (*names, "best_match", "equal")}
        avg = sum(predictions[k] for k in names)/len(names)
        for model, score in self.scores.items():
            score.add(avg if model == "equal" else predictions[model], observed)

    def summary(self):
        n, positive = sum(self.sites.values()), sum(self.positive_sites.values())
        concentration = ratio(max(self.sites.values(), default=0), n)
        event_share = ratio(max(self.positive_sites.values(), default=0), positive)
        months = Counter(d.month for d in self.days)
        coverage = ratio(n, self.opportunities)
        conditions = {
            "short_season": len(months) < 3 or min(months.values(), default=0) < 14,
            "sparse": n < 300 or coverage < .50,
            "few_events": min(len(self.wet_days), len(self.dry_days)) < 12,
            "few_sites": len(self.sites) < 2 or len(self.positive_sites) < 2,
            "concentrated": not n or concentration > .65 or not positive or event_share > .80,
        }
        blocked = [k for k, v in conditions.items() if v]
        scored = {}
        for key, score in self.scores.items():
            raw = score.summary()
            scored[key] = {k: raw[k] for k in ("brier", "hits", "misses", "false_alarms",
                           "correct_negatives", "pod", "far", "absolute_calibration_gap",
                           "mean_probability_bias")}
            if not blocked:
                ref = self.scores["equal"].se
                scored[key]["skill_vs_equal"] = ratio(ref-score.se, ref)
                ref = self.scores["best_match"].se
                scored[key]["skill_vs_best_match"] = ratio(ref-score.se, ref)
        return dict(opportunities=self.opportunities, observations=self.observations,
                    complete_forecasts=self.complete, n=n, coverage=coverage, events=positive,
                    stations=len(self.sites), days=len(self.days), event_days=len(self.wet_days),
                    negative_days=len(self.dry_days), days_per_month=dict(months),
                    largest_station_share=concentration, largest_event_share=event_share,
                    status="insufficient_support" if blocked else "descriptive_only",
                    blocked_by=blocked, models=scored)


class Seasonal:
    def __init__(self):
        self.zones = season_zone()
        self.groups = {}

    def add(self, point, end, source, panel, region, lead, kind, station, events):
        if not events:
            return
        day = local_day(end, self.zones.get(point, UTC), kind == "hour")
        period, year = season(day)
        for target, (observed, predictions) in events.items():
            key = (year, period, panel, source, region, lead, target)
            if key not in self.groups:
                self.groups[key] = Paired()
            # O best_match disponibiliza um volume. Aplique o mesmo limiar em mm
            # a esse volume, nunca o percentual do fornecedor com outro limiar.
            if target.startswith("ensemble_ge"):
                hard = events[target.replace("ensemble_ge", "rain_ge")][1]
                predictions["best_match"] = hard.get("best_match")
            self.groups[key].add(day, station, observed, predictions, TARGETS[target])

    def summary(self):
        return [dict(year=year, season=period, panel=panel, source=source, region=region,
                     lead=lead, target=target, provisional=source == "CEMADEN", **stats.summary())
                for (year, period, panel, source, region, lead, target), stats in
                sorted(self.groups.items(), key=lambda item:
                       (item[0][0], SEASONS.index(item[0][1]), *item[0][2:5],
                        int(item[0][5].partition("-")[0].rstrip("h+")), item[0][6]))]


def markdown(report, filename):
    rows = report["seasonal"]
    eligible = [r for r in rows if r["status"] == "descriptive_only"]
    lines = ["# Avaliação por trimestre meteorológico", "",
             f'Previsões coletadas desde {report["since"] or "o início do arquivo"} até '
             f'{report["as_of"]} (corte exclusivo).',
             "", f'**{len(eligible)} de {len(rows)} grupos** com suporte para comparação descritiva. '
             "Os demais continuam em observação. Não há mudança automática de pesos.", "",
             "DJF reúne dezembro, janeiro e fevereiro, com o ano de fevereiro. MAM, JJA e SON "
             "são os demais trimestres. Esses recortes não definem a estação chuvosa de cada localidade.",
             "", "Cada linha usa as mesmas horas para as famílias e referências. A média dá pesos iguais "
             "às famílias dentro do grupo. O best_match é classificado pelo limiar físico. "
             "O corte experimental para emitir aviso é de 30%. Brier menor indica menor erro. "
             "O Cemaden é provisório. Os painéis compartilham horas, estações e eventos. "
             "Nunca some linhas para inferir número de tempestades ou horas independentes.", "",
             f"[Resultados por família e amostras insuficientes]({filename}) · "
             "[Método e limites](https://github.com/antrologos/tempo-no-caminho/tree/main/lab/science)", ""]
    if (filename == "latest.json" and report["since"] and
            utc(report["as_of"]) - utc(report["since"]) == 30*24*HOUR):
        lines += ["A janela de 30 dias sempre fica abaixo do mínimo de 14 dias em cada um dos três meses. "
                  "Para acompanhar o trimestre, consulte o [histórico de 240 dias](seasonal-history.md), "
                  "atualizado mensalmente.", ""]
    lines += ["## Cobertura das comparações", "",
             "| Trimestre | Rede | Região | Grupos com pares | Com suporte |",
             "|---|---|---|---:|---:|"]
    by_group = {}
    for r in rows:
        key = (r["season"], r["year"], r["source"], r["region"])
        table = by_group.setdefault(key, [0, 0, 0])
        table[0] += 1
        table[1] += int(bool(r["n"]))
        table[2] += int(r["status"] == "descriptive_only")
    for (period, year, source, region), (groups, pairs, support) in by_group.items():
        lines.append(f"| {period} {year} | {source} | {region} | {pairs}/{groups} | {support} |")
    if not rows:
        lines.extend(["", "Ainda não há horas vencidas para este diagnóstico."])
    if eligible:
        lines += ["", "## Comparação descritiva nas mesmas horas", "",
                  "Alarmes falsos e perdas são contagens da referência de pesos iguais. "
                  "A última coluna informa o desvio absoluto de calibração por faixas dessa referência.", "",
                  "| Trimestre | Rede e painel | Região | Antecedência | Evento | Pares | Eventos | "
                  "Brier da média | Brier best_match | Alarmes falsos | Perdas | Desvio |",
                  "|---|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|"]
        for r in eligible:
            avg = r["models"]["equal"]
            auto = r["models"]["best_match"]
            lines.append(f'| {r["season"]} {r["year"]} | {r["source"]} · {r["panel"]} | '
                         f'{r["region"]} | {r["lead"]} | {LABELS[r["target"]]} | '
                         f'{r["n"]} | {r["events"]} | {avg["brier"]:.4f} | {auto["brier"]:.4f} | '
                         f'{avg["false_alarms"]} | {avg["misses"]} | {avg["absolute_calibration_gap"]:.4f} |')
    if report.get("experiments"):
        lines += ["", "## Disponibilidade para testar combinações de modelos", "",
                  "Cada coluna conta horas distintas por estação com previsão e medição compatíveis. "
                  "Uma hora com várias antecedências conta uma vez por linha. Os dois dias mais recentes "
                  "ficam em espera para reduzir o efeito de atrasos nas medições. "
                  "As três etapas exigem diversidade de locais, dias e eventos.", "",
                  "| Rede | Indicador | Ajuste | Combinação | Teste | Em espera | Situação |",
                  "|---|---|---:|---:|---:|---:|---|"]
        for trial in report["experiments"].values():
            windows = trial["windows"]
            n = [windows[k]["unique_site_hours"] for k in ("fit", "stack", "test")]
            waiting = windows["test"]["embargoed_site_hours"]
            status = "Exploratório" if trial["status"] == "exploratory_only" else "Amostra insuficiente"
            lines.append(f'| {trial["source"]} | {LABELS[trial["target"]]} | {n[0]} | {n[1]} | '
                         f'{n[2]} | {waiting} | {status} |')
    return "\n".join(lines) + "\n"
