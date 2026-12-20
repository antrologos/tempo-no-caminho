"""Pareamento prospectivo de séries horárias nas sentinelas abertas do projeto."""

from collections import Counter, defaultdict
from datetime import datetime, timedelta
from pathlib import Path
from sys import intern

from .surface import Surface
from .metrics import Scores, crps, pinball
from .models import Example, experiment
from .point import POINT_PROBABILITY
from .seasonal import Seasonal, TARGETS, VISIBILITY
from .archive import (CORE, ENSEMBLES, GAUGES, HOUR, MEMBERS, MODELS, UTC,
                      batches, hour_matches, load_observations, numeric, read_batch, utc)
from ..sources import POINTS, STATIONS, digest, points, stations
from ..ghcnh import STATIONS as FIRST_GHCNH, DIAGNOSTIC_ONLY

RAIN_CUTS = (0.2, 2, 6, 15)
WMO_CODES = {0, 1, 2, 3, 45, 48, 51, 53, 55, 56, 57, 61, 63, 65, 66, 67, 71, 73,
             75, 77, 80, 81, 82, 85, 86, 95, 96, 97, 99}
# Famílias predefinidas. Nunca misturar o mesmo centro nas versões determinística
# e ensemble nem usar o agregador best_match na calibração de pesos.
# O painel de 30 locais veio sem visibilidade do ICON. Mantê-lo no relatório
# individual mas evitar excluir todos os casos completos dos demais centros.
AIRPORT_TARGETS = ("visibility_lt_1000m", "fog", "thunder")
PANELS = {"visibility_lt_1000m": VISIBILITY, "fog": CORE, "thunder": CORE,
          "rain_ge_0.2mm": CORE, "ensemble_ge_0.2mm": ENSEMBLES,
          "rain_ge_6mm": CORE, "ensemble_ge_6mm": ENSEMBLES, "gust_ge_60kmh": CORE}


def horizon(hours):
    previous = 0
    for boundary in (1, 6, 12, 18, 24, 42, 48, 66, 72, 168):
        if hours < boundary:
            return f"{previous}-{boundary}h"
        previous = boundary
    return "168h+"


def exceed(x, threshold):
    return None if x is None else int(x >= threshold)


def labels(f, obs, source, model, kind="hour"):
    """(alvo, previsto, observado, corte de aviso). None mantém o denominador."""
    if source == "INMET" and kind == "instant":
        for field in ("temperature_c", "dew_point_c"):
            yield field, numeric(f.get(field)), numeric(obs.get(field)), None
        return
    if source == "INMET" and kind == "wind":
        yield ("wind_speed_10min_kmh", numeric(f.get("wind_speed_kmh"), 0),
               numeric(obs.get("wind_speed_10min_kmh"), 0), None)
        return
    if source in GAUGES:
        y = numeric(obs.get("precipitation_mm"), 0)
        if model in ENSEMBLES:
            mm = f.get("members_mm") or []
            count = MEMBERS[model.removeprefix("ensemble_")][1]
            valid = (isinstance(mm, (list, tuple)) and len(mm) == count
                     and all(numeric(v, 0) is not None for v in mm))
            for amount in RAIN_CUTS:
                p = sum(v >= amount for v in mm)/count if valid else None
                yield f"ensemble_ge_{amount}mm", p, exceed(y, amount), 0.30
            if valid and y is not None:
                yield "crps_mm", crps(mm, y), 0, None
                # twCRPS com peso indicador para a cauda a partir de 6 mm/h.
                # Mantém também as horas secas, penalizando falsos extremos.
                yield "twcrps_ge_6mm", crps([max(x, 6) for x in mm], max(y, 6)), 0, None
            else:
                # Contabiliza somente a cobertura. Não há perda calculável sem o par.
                for target in ("crps_mm", "twcrps_ge_6mm"):
                    yield target, 0 if valid else None, 0 if y is not None else None, None
            return
        x = numeric(f.get("precipitation_mm"), 0)
        yield "rain_mm", x, y, None
        if model == "best_match" and kind == "hour":
            # Open-Meteo define precipitation_probability para MAIS de
            # 0,1 mm em 60 minutos. sources.measure já dividiu por 100.
            # Não substituir a probabilidade pelo volume, nem vice-versa.
            p = numeric(f.get("provider_probability"), 0)
            if p is not None and p > 1:
                p = None
            event = None if y is None else int(y > 0.1)
            yield POINT_PROBABILITY, p, event, 0.30
            if x == 0 and p is not None and p >= 0.5:
                yield "provider_high_zero", p, event, 0.50
        for amount in RAIN_CUTS:
            yield f"rain_ge_{amount}mm", exceed(x, amount), exceed(y, amount), 0.30
        if source != "INMET":
            return
        yield "gust_kmh", numeric(f.get("gust_kmh"), 0), numeric(obs.get("gust_kmh"), 0), None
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
    if code not in WMO_CODES:
        code = None
    # RA é tempo presente. Códigos de trovoada não dizem se há chuva no ponto.
    rain = obs.get("rain")
    rain_pred = None if code in (None, 95, 96, 97, 99) else int(code in (61, 63, 65, 66, 67, 80, 81, 82))
    yield "rain_present_wmo", rain_pred, rain if isinstance(rain, bool) else None, 0.30
    for name, codes in (("fog", (45, 48)), ("thunder", (95, 96, 97, 99))):
        pred = None if code is None else int(code in codes)
        truth = obs.get(name)
        yield name, pred, truth if isinstance(truth, bool) else None, 0.30


def historical_quantiles(files, obs, since, counts):
    """WN3 retrospectivo sem emissão comprovada. Nunca entra em treino, teste ou skill."""
    # Soma compensada de Neumaier. Preserva a precisão sem manter uma
    # lista de perdas por quantil para cada hora dos meses de histórico.
    groups = defaultdict(lambda: [0, 0.0, 0.0])
    seen = set()
    for batch in files:
        for row in read_batch(batch, counts):
            end, fetched = utc(row["valid_at"]), utc(row["retrieved_at"])
            point = row["point_id"]
            if not hour_matches(row, end):
                counts["historical_interval_incompatible"] += 1
                continue
            if end < since or fetched - end < HOUR or (point, end) in seen:
                continue
            qs = [(q, numeric(row["values"].get(f"p{q}_mm"), 0)) for q in (10, 25, 50, 75, 90)]
            present = [(q, x) for q, x in qs if x is not None]
            if not present or any(x > z for (_, x), (_, z) in zip(present, present[1:])):
                counts["invalid_quantiles"] += 1
                continue
            seen.add((point, end))
            for source in GAUGES:
                match = obs.get((point, source, end))
                y = numeric(match.values.get("precipitation_mm"), 0) if match else None
                if y is not None:
                    for q, x in present:
                        group = groups[source, row["region"], q]
                        loss = pinball(q/100, x, y)
                        total = group[1]
                        updated = total + loss
                        group[0] += 1
                        group[1] = updated
                        group[2] += (total-updated)+loss if total >= loss else (loss-updated)+total
    return [dict(source=s, region=r, quantile=q/100, n=n, mean_pinball_mm=(total+correction)/n)
            for (s, r, q), (n, total, correction) in sorted(groups.items())]


def forecast_frames(batch, cutoff, counts, inventory):
    """Todos os modelos do mesmo instante de decisão. Libera a memória a cada lote."""
    decision = batch[0]
    frames = defaultdict(dict)
    for row in read_batch(batch, counts):
        # Uma emissão extra pode antecipar a regular na mesma faixa.
        # Excluí-la antes da escolha da primeira emissão preserva o ensaio.
        if row.get("operational_only"):
            counts["operational_only"] += 1
            continue
        end = utc(row["valid_at"])
        if decision >= end:
            counts["not_prospective"] += 1
            continue
        if not hour_matches(row, end):
            counts["forecast_interval_incompatible"] += 1
            continue
        key = (intern(row["point_id"]), end, intern(row["region"]), intern(row["corridor"]))
        model, values = row["model"], row["values"]
        if model in frames[key]:
            counts["duplicate_forecast"] += 1
            continue
        frames[key][model] = values
        fields = inventory[model]
        fields["rows"] += 1
        for field in ("visibility_m", "precipitation_mm", "temperature_c", "weather_code"):
            fields[field] += int(numeric(values.get(field)) is not None)
        if end >= cutoff:
            counts["pending"] += 1
    return frames


def expected_sources(gauges):
    """Tipos de comparação em cada local. Ausência de instrumento não é lacuna."""
    coverage = defaultdict(list)
    ghcnh = {point for station, point in FIRST_GHCNH.items()
             if (station, point) not in DIAGNOSTIC_ONLY}
    for row in points():
        point = row["point_id"]
        profile = coverage[point]
        if row.get("inmet_id"):
            profile.append(("hour", "INMET"))
        if point in ghcnh and "NOAA-GHCNh" in gauges:
            profile.append(("hour", "NOAA-GHCNh"))
        if row.get("station_id"):
            profile.append(("instant", "NOAA-AWC"))
    if STATIONS.exists():
        for row in stations():
            profile = coverage[row["point_id"]]
            profile.extend([("hour", "INMET"), ("instant", "INMET"), ("wind", "INMET")])
            if row.get("archive_id") and "NOAA-GHCNh" in gauges:
                profile.append(("hour", "NOAA-GHCNh"))
    return coverage


def frames_by_horizon(files, panels, gauges, cutoff, inventory, counts, surface=None):
    decisions = set()
    coverage = expected_sources(gauges)
    fallback = [("hour", s) for s in gauges] + [("instant", "NOAA-AWC")]
    interval = {"hour": HOUR, "instant": timedelta(0), "wind": timedelta(minutes=10)}
    active = defaultdict(set)
    for batch in files:
        decision, path, info = batch
        panel = panels[info["panel_sha256"]]
        if (decision, panel) in decisions:
            raise ValueError(f"Decisão repetida para o mesmo painel em {path}")
        decisions.add((decision, panel))
        for end in [end for end in active if end <= decision]:
            del active[end]
        # Uma única emissão por local/hora, tipo de intervalo e faixa de
        # antecedência. A primeira é fixada sem consultar modelos ou rótulos.
        for (point, end, region, road), values in forecast_frames(batch, cutoff, counts, inventory).items():
            if end >= cutoff:
                continue
            if surface is not None and panel == "stations.csv":
                surface.capture(point, end, region, decision, values)
            profile = coverage.get(point, fallback)
            if panel in ("cemaden.csv", "extra.csv"):
                profile = (("hour", "CEMADEN"),)
            for kind, source in profile:
                start = end - interval[kind]
                if decision > start:
                    counts["partial_interval"] += 1
                    continue
                lead = horizon((start-decision)/HOUR)
                key = (point, source, kind, lead)
                if key in active[end]:
                    counts["overlapping_forecasts"] += 1
                    continue
                active[end].add(key)
                models = (*MODELS, *ENSEMBLES) if kind == "hour" and panel != "extra.csv" else MODELS
                counts["missing_model_slots"] += sum(m not in values for m in models)
                yield source, decision, point, end, region, road, lead, values, models, panel, kind


def eligible(obs, point, source, end, decision):
    match = obs.get((point, source, end))
    return match if match and match.observed > decision else None


def accumulate(scores, metadata, model, values, observed, events):
    source, region, lead, panel, kind = metadata
    for target, x, y, alarm in labels(values, observed, source, model, kind):
        key = source, target, region, lead, model, panel
        score = scores.get(key)
        if score is None:
            score = scores[key] = Scores(alarm)
        score.add(x, y)
        if target in TARGETS:
            if target not in events:
                events[target] = y, {}
            events[target][1][model] = x


def training_examples(frozen, args, counts, training):
    source, decision, point, end, region, road, lead, values, _, panel, _ = args
    # Restringir a comparação às janelas comuns dos dois painéis de chuva.
    offset = (end-decision.replace(minute=0, second=0, microsecond=0)) // HOUR
    if panel == "points.csv" and source in GAUGES and not (1 <= offset <= 12 or 19 <= offset <= 24
                                 or 43 <= offset <= 48 or 67 <= offset <= 72):
        counts["outside_common_rain_window"] += 1
        return
    match = eligible(frozen, point, source, end, decision)
    if not match:
        return
    targets = AIRPORT_TARGETS if source == "NOAA-AWC" else (
        "rain_ge_0.2mm", "ensemble_ge_0.2mm", "rain_ge_6mm", "ensemble_ge_6mm")
    if source == "INMET":
        targets += ("gust_ge_60kmh",)
    for target in targets:
        names = PANELS[target]
        x = []
        for name in names:
            item = values.get(name, {})
            pred, y = next((p, y) for key, p, y, _ in labels(item, match.values, source, name)
                           if key == target)
            if y is None or pred is None:
                break
            x.append(pred)
        if len(x) != len(names):
            counts["incomplete_panel"] += 1
            continue
        ref = target.replace("ensemble_ge", "rain_ge")
        base = next(p for key,p,_,_ in labels(values.get("best_match", {}), match.values,
                                              source, "best_match") if key == ref)
        training[source, target].append(Example(decision, end, max(match.known, end), region,
                                               road, lead, tuple(x), y, point, match.station, base))


def evaluate_archive(data, cutoff, train=False, holdout=None, days=None, *, regions=False):
    """O corte é exclusivo. Os pontos sentinela não são a viagem inteira."""
    if cutoff.utcoffset() is None:
        raise ValueError("Corte sem fuso")
    cutoff = cutoff.astimezone(UTC)
    if days is None:
        days = 240 if train else 30
    if days < 0 or train and 0 < days < 240:
        raise ValueError("Use --days 0 para arquivo inteiro ou ao menos 240 dias para treino")
    since = cutoff-timedelta(days=days) if days else datetime(1900, 1, 1, tzinfo=UTC)
    counts = Counter()
    files, panels = batches(Path(data), since, cutoff, counts)
    observation_files = [f for name, groups in files.items()
                         if name not in ("forecasts", "hindcasts") for f in groups]
    obs, frozen = load_observations(observation_files, since, cutoff, counts, train)
    gauges = ("INMET", "NOAA-GHCNh") if files["ghcnh"] else ("INMET",)
    inventory = defaultdict(Counter)
    seasonal = Seasonal()
    summaries = {}
    training = defaultdict(list)
    fit_start = cutoff - timedelta(days=240)
    surface = None if train else Surface()
    for args in frames_by_horizon(files["forecasts"], panels, gauges, cutoff, inventory, counts, surface):
        source, decision, point, end, region, _, lead, values, models, panel, kind = args
        observation = eligible(obs, point, source, end, decision)
        observed = observation.values if observation else {}
        events = {}
        for model in models:
            accumulate(summaries, (source, region, lead, panel, kind), model, values.get(model, {}),
                       observed, events)
        seasonal.add(point, end, source, panel, region, lead, kind,
                     observation.station if observation else None, events)
        if train and decision >= fit_start and source != "CEMADEN" and (kind == "hour" or source == "NOAA-AWC"):
            training_examples(frozen, args, counts, training)
    rows = []
    for (s, t, r, h, m, panel), scores in sorted(summaries.items()):
        summary = scores.summary()
        if t in ("crps_mm", "twcrps_ge_6mm"):
            summary["mean_crps"] = summary.pop("mae")
            summary.pop("bias")
        rows.append(dict(source=s, target=t, region=r, lead=h, model=m, panel=panel,
                         provisional=s == "CEMADEN", **summary))
    hindcasts = historical_quantiles(files["hindcasts"], obs, since, counts)
    report = dict(schema=1, as_of=cutoff.isoformat(), publish_allowed=False, counts=dict(counts),
                  since=since.isoformat() if days else None, inventory=dict(inventory),
                  panel_sha256=digest(POINTS.read_bytes()), recognized_panels=panels,
                  site_hours_by_source=dict(Counter(source for _, source, _ in obs)),
                  forecast_files=len(files["forecasts"]), scores=rows, training_enabled=train,
                  retrospective_only=hindcasts, seasonal=seasonal.summary())
    if surface is not None:
        report["surface"] = surface.summarize(obs)
    # O treino usa só Example. Liberar os índices horários e contadores
    # antes de materializar as previsões de teste das diferentes famílias.
    del obs, frozen, seasonal, summaries
    if train:
        report["experiments"] = {}
        for target, names in PANELS.items():
            sources = (("NOAA-AWC",) if target in AIRPORT_TARGETS else
                       ("INMET",) if target.startswith("gust") else gauges)
            for source in sources:
                key = target if source in ("NOAA-AWC", "INMET") else f"{source}/{target}"
                rows = training.pop((source, target), [])
                trial = experiment(rows, names, cutoff, holdout)
                if regions:
                    trial["outside_region"] = {
                        region: experiment(rows, names, cutoff, region=region)
                        for region in ("Norte", "Nordeste", "Centro-Oeste", "Sudeste", "Sul")
                    }
                report["experiments"][key] = dict(source=source, target=target, **trial)
    return report
