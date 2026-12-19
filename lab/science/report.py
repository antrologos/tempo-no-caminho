"""Pareamento prospectivo de séries horárias nas sentinelas abertas do projeto."""

from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
import json
from math import isfinite
from pathlib import Path

from .metrics import Scores, crps, pinball
from .models import Example, experiment
from ..sources import WN3, MODELS, ENSEMBLES as MEMBERS, digest, POINTS
from ..collect import read

UTC = timezone.utc
HOUR = timedelta(hours=1)
CORE = tuple(name for name in MODELS if name != "best_match")
ENSEMBLES = tuple("ensemble_" + name for name in MEMBERS)
RAIN_CUTS = (0.2, 2, 6, 15)
GAUGES = ("INMET", "NOAA-GHCNh")
ALLOWED = {"open-meteo": (*CORE, *ENSEMBLES, "best_match"),
           "NOAA-AWC": ("METAR", "SPECI"), "INMET": ("INMET", "automatic"),
           "NOAA-GHCNh": ("GHCNh",)}
# Famílias predefinidas. Nunca misturar o mesmo centro nas versões determinística
# e ensemble nem usar o agregador best_match na calibração de pesos.
# O painel de 30 locais veio sem visibilidade do ICON. Mantê-lo no relatório
# individual mas evitar excluir todos os casos completos dos demais centros.
PANELS = {"visibility_lt_1000m": tuple(k for k in CORE if k != "icon_seamless"),
          "rain_ge_0.2mm": CORE, "ensemble_ge_0.2mm": ENSEMBLES}


def utc(value):
    t = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if t.utcoffset() is None:
        raise ValueError("Data sem fuso")
    return t.astimezone(UTC)


def numeric(v, minimum=None):
    if isinstance(v, bool) or not isinstance(v, (float, int)) or not isfinite(v):
        return None
    return v if minimum is None or v >= minimum else None


def horizon(hours):
    for boundary, name in ((1, "0-1h"), (6, "1-6h"), (24, "6-24h"),
                           (72, "24-72h"), (168, "72-168h")):
        if hours < boundary:
            return name
    return "168h+"


def read_batch(path, forecast, counts, historical=False):
    """Rejeição fechada de proveniência desconhecida, inclusive Weather API."""
    manifest = path.with_suffix("").with_suffix(".json")
    if not manifest.exists():
        counts["uncommitted_files"] += 1
        return
    info = json.loads(manifest.read_bytes())
    allowed = ("hindcasts",) if historical else ("forecasts",) if forecast else ("observations", "inmet", "ghcnh")
    if info["schema"] != 1 or info["data_type"] not in allowed:
        raise ValueError(f"Manifesto incompatível em {manifest}")
    if info["sha256"] != digest(path.read_bytes()):
        raise ValueError(f"Arquivo não corresponde ao manifesto em {manifest}")
    if info["panel_sha256"] != digest(POINTS.read_bytes()):
        raise ValueError(f"Painel diferente. Avalie a versão correspondente a {manifest}")
    total = 0
    for row in read(path):
        total += 1
        if row.get("decision_at") != info["decision_at"]:
            raise ValueError(f"Instante de decisão divergente em {manifest}")
        source, model = row.get("source"), row.get("model")
        if historical:
            if (source != "open-meteo" or model != WN3 or row.get("kind") != "hindcast"):
                counts["excluded_provenance"] += 1
                continue
        elif ((source == "open-meteo") != forecast
                or (source == "NOAA-GHCNh") != (info["data_type"] == "ghcnh")
                or model not in ALLOWED.get(source, ())
                or row.get("kind") != ("forecast" if forecast else "observation")):
            counts["excluded_provenance"] += 1
            continue
        if row.get("quality") not in ("ok", "partial", "missing"):
            counts["invalid_quality"] += 1
            continue
        if not isinstance(row.get("values"), dict) or not row.get("point_id"):
            counts["invalid_schema"] += 1
            continue
        if row["quality"] == "missing":
            row["values"] = {}
        yield row
    if total != info["records"]:
        raise ValueError(f"Contagem divergente em {manifest}")


def load_observations(files, cutoff, counts):
    # Várias capturas do mesmo boletim. Manter as revisões para reconstruir o
    # conjunto que já tinha sido recebido ao fim de cada janela histórica.
    index = defaultdict(list)
    for path in files:
        for row in read_batch(path, False, counts):
            if row["quality"] == "missing":
                counts["observation_missing"] += 1
                continue
            t = utc(row.get("observed_at") or row["valid_at"])
            known = utc(row["retrieved_at"])
            if known < t or known >= cutoff:
                counts["observation_outside_window"] += 1
                continue
            dist = numeric(row.get("distance_km"), 0)
            dz = numeric(row.get("elevation_delta_m"))
            if not row.get("station_id") or dist is None or dz is None or dist > 5 or abs(dz) > 100:
                counts["station_unmatched"] += 1
                continue
            values = row["values"]
            end = (t + HOUR/2).replace(minute=0, second=0, microsecond=0)
            if row["source"] in GAUGES:
                if (end != t or utc(row["valid_at"]) != t
                        or row.get("duration_minutes", values.get("duration_minutes")) != 60
                        or row["source"] == "NOAA-GHCNh" and not row.get("interval_start")
                        or row.get("interval_start") and utc(row["interval_start"]) != t-HOUR):
                    counts["interval_incompatible"] += 1
                    continue
            elif abs(end-t) > timedelta(minutes=10):
                counts["outside_metar_tolerance"] += 1
                continue
            key = (row["point_id"], row["source"], end)
            index[key].append((abs(t-end), dist, row["station_id"], t, known, values))
    # Empate resolvido pela estação e pela data de revisão, sem olhar o valor.
    for attempts in index.values():
        attempts.sort(key=lambda a: (*a[:4], -a[4].timestamp()))
    counts["observed_site_hours"] = len(index)
    return index


def select(index, point, source, end, cutoff):
    for _, _, _, t, known, values in index.get((point, source, end), ()):
        if known < cutoff:
            return t, known, values
    return None, None, {}


def exceed(x, threshold):
    return None if x is None else int(x >= threshold)


def labels(f, obs, source, model):
    """(alvo, previsto, observado, corte de aviso). None mantém o denominador."""
    if source in GAUGES:
        y = numeric(obs.get("precipitation_mm"), 0)
        if model in ENSEMBLES:
            mm = f.get("members_mm") or []
            count = MEMBERS[model.removeprefix("ensemble_")][1]
            valid = len(mm) == count and all(numeric(v, 0) is not None for v in mm)
            for amount in RAIN_CUTS:
                p = sum(v >= amount for v in mm)/count if valid else None
                yield f"ensemble_ge_{amount}mm", p, exceed(y, amount), 0.30
            if valid and y is not None:
                yield "crps_mm", crps(mm, y), 0, None
                # twCRPS com peso indicador para a cauda a partir de 6 mm/h.
                # Mantém também as horas secas, penalizando falsos extremos.
                yield "twcrps_ge_6mm", crps([max(x, 6) for x in mm], max(y, 6)), 0, None
            return
        x = numeric(f.get("precipitation_mm"), 0)
        yield "rain_mm", x, y, None
        for amount in RAIN_CUTS:
            yield f"rain_ge_{amount}mm", exceed(x, amount), exceed(y, amount), 0.30
        if source != "INMET":
            return
        for amount in (35, 45, 60):
            yield (f"gust_ge_{amount}kmh", exceed(numeric(f.get("gust_kmh"), 0), amount),
                   exceed(numeric(obs.get("gust_kmh"), 0), amount), 0.30)
        return

    for field in ("temperature_c", "dew_point_c", "wind_speed_kmh"):
        limit = 0 if field == "wind_speed_kmh" else None
        yield field, numeric(f.get(field), limit), numeric(obs.get(field), limit), None
    x, y = (numeric(d.get("visibility_m"), 0) for d in (f, obs))
    for limit in (1000, 2000):
        # Uma visibilidade censurada como ">= 10km" exclui <1km, mas um
        # limite inferior de 500m não resolve esse evento.
        pred = int(x < limit) if x is not None else None
        # Em METAR, 0000 significa <50 m, uma censura à esquerda.
        censored_below = obs.get("visibility_censored") and y is not None and 0 < y < limit
        truth = None if y is None or censored_below else int(y < limit)
        yield f"visibility_lt_{limit}m", pred, truth, 0.30
    code = numeric(f.get("weather_code"), 0)
    # RA é tempo presente. Códigos de trovoada não dizem se há chuva no ponto.
    rain = obs.get("rain")
    rain_pred = None if code in (None, 95, 96, 99) else int(code in (61, 63, 65, 66, 67, 80, 81, 82))
    yield "rain_present_wmo", rain_pred, rain if isinstance(rain, bool) else None, 0.30
    for name, codes in (("fog", (45, 48)), ("thunder", (95, 96, 99))):
        pred = None if code is None else int(code in codes)
        truth = obs.get(name)
        yield name, pred, truth if isinstance(truth, bool) else None, 0.30


def historical_quantiles(root, obs, cutoff, counts):
    """WN3 retrospectivo sem emissão comprovada. Nunca entra em treino, teste ou skill."""
    groups = defaultdict(list)
    seen = set()
    for path in sorted(root.rglob("hindcasts-*.jsonl.gz")):
        for row in read_batch(path, True, counts, historical=True):
            end, fetched = utc(row["valid_at"]), utc(row["retrieved_at"])
            point = row["point_id"]
            if (row.get("duration_minutes") != 60 or
                    row.get("interval_start") and utc(row["interval_start"]) != end-HOUR):
                counts["historical_interval_incompatible"] += 1
                continue
            if fetched >= cutoff or fetched - end < HOUR or (point, end) in seen:
                continue
            qs = [(q, numeric(row["values"].get(f"p{q}_mm"), 0)) for q in (10, 25, 50, 75, 90)]
            present = [(q, x) for q, x in qs if x is not None]
            if not present or any(x > z for (_, x), (_, z) in zip(present, present[1:])):
                counts["invalid_quantiles"] += 1
                continue
            seen.add((point, end))
            for source in GAUGES:
                _, _, values = select(obs, point, source, end, cutoff)
                y = numeric(values.get("precipitation_mm"), 0)
                if y is not None:
                    for q, x in present:
                        groups[source, row["region"], q].append(pinball(q/100, x, y))
    return [dict(source=s, region=r, quantile=q/100, n=len(xs), mean_pinball_mm=sum(xs)/len(xs))
            for (s, r, q), xs in sorted(groups.items())]


def evaluate_archive(data, cutoff, train=False, holdout=None):
    """Agrega capturas prospectivas. Todos os rótulos são de pontos, não de rotas."""
    counts = Counter()
    root = Path(data)
    files = sorted(root.rglob("forecasts-*.jsonl.gz"))
    inventory = defaultdict(Counter)
    ghcnh = sorted(root.rglob("ghcnh-*.jsonl.gz"))
    obs = load_observations([*sorted(root.rglob("observations-*.jsonl.gz")), *ghcnh], cutoff, counts)
    # As duas redes podem retransmitir o mesmo pluviômetro. Separar cada
    # diagnóstico e experimento evita dobrar o tamanho aparente da amostra.
    gauges = GAUGES if ghcnh else ("INMET",)
    sources = (*gauges, "NOAA-AWC")
    summaries = {}
    training = defaultdict(list)
    decisions = set()
    for path in files:
        # O coletor grava um arquivo de previsão por decisão. Recusar cópias
        # evita contar duas vezes o mesmo lote de várias dezenas de milhares de linhas.
        manifest = path.with_suffix("").with_suffix(".json")
        if manifest.exists():
            decision = utc(json.loads(manifest.read_bytes())["decision_at"])
            if decision in decisions:
                raise ValueError(f"Decisão repetida no arquivo {manifest}")
            decisions.add(decision)
        panels = defaultdict(dict)
        seen = set()
        for row in read_batch(path, True, counts):
            end, fetched = utc(row["valid_at"]), utc(row["retrieved_at"])
            decision = utc(row["decision_at"])
            if fetched > decision or any(row.get(k) and utc(row[k]) > fetched
                                         for k in ("issued_at", "available_at")):
                counts["future_source"] += 1
                continue
            if decision >= end or decision >= cutoff:
                counts["not_prospective"] += 1
                continue
            if (row.get("duration_minutes") != 60 or
                    row.get("interval_start") and utc(row["interval_start"]) != end - HOUR):
                counts["forecast_interval_incompatible"] += 1
                continue
            point, region, road = row["point_id"], row["region"], row["corridor"]
            model = row["model"]
            key = (point, end, decision, model)
            if key in seen:
                counts["duplicate_forecast"] += 1
                continue
            seen.add(key)
            fields = inventory[model]
            fields["rows"] += 1
            for field in ("visibility_m", "precipitation_mm", "temperature_c", "weather_code"):
                fields[field] += int(numeric(row["values"].get(field)) is not None)
            if end >= cutoff:
                counts["pending"] += 1
                continue
            ensemble = model in ENSEMBLES
            for source in sources:
                start = end - HOUR if source in GAUGES else end
                if decision > start or (source == "NOAA-AWC" and ensemble):
                    continue
                lead = horizon((start-decision)/HOUR)
                observed, known, values = select(obs, point, source, end, cutoff)
                if observed and observed <= decision:
                    counts["observation_precedes_decision"] += 1
                    values = {}
                for target, x, y, alarm in labels(row["values"], values, source, model):
                    k = (source, target, region, lead, model)
                    if k not in summaries:
                        summaries[k] = Scores(alarm)
                    summaries[k].add(x, y)
                    if train and x is not None and model in PANELS.get(target, ()):
                        panels[source, target, point, decision, end, region, road, lead][model] = x

        for (source, target, point, decision, end, region, road, lead), measures in panels.items():
            names = PANELS[target]
            if len(measures) < len(names):
                counts["incomplete_panel"] += 1
                continue
            # Uma revisão tardia não deve substituir uma observação disponível no treino.
            window_end = next(cutoff - timedelta(days=k) for k in (120, 60, 0)
                              if decision < cutoff - timedelta(days=k))
            observed, known, vals = select(obs, point, source, end, window_end)
            if observed is None or observed <= decision:
                continue
            y = next(y for name, _, y, _ in labels({}, vals, source, names[0])
                     if target == name)
            if y is not None:
                x = tuple(measures[n] for n in names)
                training[source, target].append(Example(decision, end, known, region, road, lead, x, y, point))

    rows = []
    for (s, t, r, h, m), scores in sorted(summaries.items()):
        summary = scores.summary()
        if t in ("crps_mm", "twcrps_ge_6mm"):
            # A perda foi acumulada contra zero por ser sempre não negativa.
            summary = {"n": scores.n, "mean_crps": summary["mae"]}
        rows.append(dict(source=s, target=t, region=r, lead=h, model=m, **summary))
    hindcasts = historical_quantiles(root, obs, cutoff, counts)
    report = dict(schema=1, as_of=cutoff.isoformat(), publish_allowed=False, counts=dict(counts),
                  inventory=dict(inventory), panel_sha256=digest(POINTS.read_bytes()),
                  site_hours_by_source=dict(Counter(source for _, source, _ in obs)),
                  forecast_files=len(files), scores=rows, training_enabled=train,
                  retrospective_only=hindcasts)
    if train:
        report["experiments"] = {}
        for target, names in PANELS.items():
            for source in (("NOAA-AWC",) if target.startswith("visibility") else gauges):
                key = f"{source}/{target}" if source == "NOAA-GHCNh" else target
                trial = experiment(training[source, target], names, cutoff, holdout)
                report["experiments"][key] = dict(source=source, target=target, **trial)
    return report
