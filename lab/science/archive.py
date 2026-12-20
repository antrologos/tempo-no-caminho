"""Pesquisa no arquivo local com corte temporal e proveniência explícitos."""

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from functools import lru_cache
from hashlib import sha256
import json
from math import isfinite
from pathlib import Path

from ..collect import read
from .. import ghcnh
from ..sources import MODELS, ENSEMBLES as MEMBERS, POINTS, EXTRA, WN3, digest

UTC = timezone.utc
HOUR = timedelta(hours=1)
STATIONS = POINTS.with_name("stations.csv")
CEMADEN = POINTS.with_name("cemaden.csv")
CORE = tuple(name for name in MODELS if name != "best_match")
ENSEMBLES = tuple("ensemble_" + name for name in MEMBERS)
GAUGES = ("INMET", "NOAA-GHCNh", "CEMADEN")
TYPES = {
    "forecasts": {"open-meteo": (*MODELS, *ENSEMBLES)},
    "hindcasts": {"open-meteo": (WN3,)},
    "observations": {"NOAA-AWC": ("METAR", "SPECI"), "INMET": ("INMET", "automatic")},
    "inmet": {"INMET": ("automatic", "INMET")},
    "ghcnh": {"NOAA-GHCNh": ("GHCNh",)},
    "cemaden": {"CEMADEN": ("pluviometro",)},
}


@lru_cache(maxsize=8192)
def utc(value):
    t = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if t.utcoffset() is None:
        raise ValueError("Data sem fuso")
    return t.astimezone(UTC)


def numeric(v, minimum=None):
    if isinstance(v, bool) or not isinstance(v, (float, int)) or not isfinite(v):
        return None
    return v if minimum is None or v >= minimum else None


def batches(root, since, cutoff, counts):
    """Validar o painel de origem antes de combinar lotes com pontos distintos."""
    panels = {digest(p.read_bytes()): p.name for p in (POINTS, STATIONS, CEMADEN, EXTRA) if p.is_file()}
    # Cadastro acumulativo. Um ponto antigo conserva código, posição e UF.
    # Não confiar em um CSV arbitrário fornecido junto com os dados.
    legacy = CEMADEN.parent / "panels/v1/cemaden.csv"
    if legacy.is_file():
        from ..sources import read_panel
        current = {p["point_id"]:p for p in read_panel(CEMADEN)}
        if any(current.get(p["point_id"]) != p for p in read_panel(legacy)):
            raise ValueError("alteração de identidade no painel Cemaden")
        panels[digest(legacy.read_bytes())] = CEMADEN.name
    found = {kind: [] for kind in TYPES}
    for path in root.rglob("*.jsonl.gz"):
        prefix = path.name.partition("-")[0]
        if prefix not in TYPES:
            continue
        manifest = path.with_suffix("").with_suffix(".json")
        if not manifest.exists():
            counts["uncommitted_files"] += 1
            continue
        info = json.loads(manifest.read_bytes())
        kind = info["data_type"]
        # Os CSVs privados antigos usam observations-<sha> com tipo inmet.
        if info["schema"] != 1 or (prefix != kind and (prefix, kind) != ("observations", "inmet")):
            raise ValueError(f"Manifesto incompatível em {manifest}")
        if info["panel_sha256"] not in panels:
            raise ValueError(f"Painel desconhecido em {manifest}")
        if kind == "cemaden" and panels[info["panel_sha256"]] not in (CEMADEN.name, EXTRA.name):
            raise ValueError(f"Painel CEMADEN incompatível em {manifest}")
        decision = utc(info["decision_at"])
        if not since <= decision < cutoff:
            counts["batches_outside_window"] += 1
            continue
        found[kind].append((decision, path, info))
    for files in found.values():
        files.sort()
    return found, panels


def read_batch(batch, counts, *, keep_rejected_metar=False):
    decision, path, info = batch
    kind = info["data_type"]
    signature = sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024*1024), b""):
            signature.update(chunk)
    if info["sha256"] != signature.hexdigest():
        raise ValueError(f"Arquivo não corresponde ao manifesto de {path}")
    expected = {"forecasts": "forecast", "hindcasts": "hindcast"}.get(kind, "observation")
    total = 0
    for row in read(path):
        total += 1
        if row.get("decision_at") != info["decision_at"]:
            raise ValueError(f"Instante de decisão divergente em {path}")
        source = row.get("source")
        if row.get("model") not in TYPES[kind].get(source, ()) or row.get("kind") != expected:
            counts["excluded_provenance"] += 1
            continue
        if (source == "NOAA-GHCNh" and
                (row.get("station_id"), row.get("point_id")) in ghcnh.DIAGNOSTIC_ONLY):
            counts["diagnostic_station"] += 1
            continue
        if keep_rejected_metar and source == "NOAA-AWC" and row.get("quality") == "suspect":
            # A revisão do aeródromo retira o boletim anterior do extrato público.
            row["quality"] = "rejected"
            row["values"] = {}
            counts["rejected_metar"] += 1
        elif source in GAUGES and (
                row.get("quality") == "suspect" or any((row.get("quality_flags") or {}).values())
                or (source == "NOAA-GHCNh" and row.get("quality_reason"))):
            # Um instrumento reprovado deve bloquear retransmissões da mesma hora.
            row["quality"] = "rejected"
            row["values"] = {}
            counts["rejected_instrument"] += 1
        elif row.get("diagnostic_only") or row.get("quality") not in ("ok", "partial", "missing"):
            counts["invalid_quality"] += 1
            continue
        if not isinstance(row.get("values"), dict) or not row.get("point_id"):
            counts["invalid_schema"] += 1
            continue
        fetched = utc(row["retrieved_at"])
        if fetched > decision or any(row.get(k) and utc(row[k]) > fetched
                                     for k in ("issued_at", "available_at")):
            counts["future_source"] += 1
            continue
        if row["quality"] == "missing":
            row["values"] = {}
        yield row
    if total != info["records"]:
        raise ValueError(f"Contagem divergente em {path}")


def hour_matches(row, end, required=False):
    start = row.get("interval_start")
    return (row.get("duration_minutes") == 60 and end.minute == end.second == end.microsecond == 0
            and (not required or bool(start)) and (not start or utc(start) == end-HOUR))


@dataclass(frozen=True, slots=True)
class Observation:
    station: str
    point: str
    observed: datetime
    known: datetime
    values: dict
    distance: float
    wmo: str
    rejected: bool
    missing: bool

    def aliases(self, end):
        yield self.point, end
        yield self.station, end
        if self.wmo:
            yield self.wmo, end

    def rank(self, end):
        # Não consultar o valor para desempatar. Mais recente só entre revisões
        # do mesmo horário, ponto e estação, recebidas antes do respectivo corte.
        return (abs(self.observed-end), self.distance, self.point, self.station,
                self.observed, -self.known.timestamp())


def load_observations(files, since, cutoff, counts, train):
    """Uma observação por estação/hora e fonte, em duas visões no máximo.

    A fotografia congelada usa o corte da janela que contém a hora observada.
    Decisões e validades em janelas diferentes já são inelegíveis no ensaio.
    Sobreposições de varreduras diárias não multiplicam o tamanho do índice.
    """
    final, frozen = {}, {}
    fit_end, stack_end = cutoff-timedelta(days=120), cutoff-timedelta(days=60)
    for batch in sorted(files):
        known = batch[0]  # publicação atômica do lote, após a recuperação individual
        for row in read_batch(batch, counts, keep_rejected_metar=True):
            if row["quality"] == "missing":
                counts["observation_missing"] += 1
                # Uma revisão explícita pode retirar uma medição anterior.
                # Ao contrário de uma reprovação, não veta a fonte complementar.
            t = utc(row.get("observed_at") or row["valid_at"])
            if utc(row["retrieved_at"]) < t or t < since - HOUR:
                counts["observation_outside_window"] += 1
                continue
            dist = numeric(row.get("distance_km"), 0)
            dz = numeric(row.get("elevation_delta_m"))
            source = row["source"]
            # Sem cota oficial, o CEMADEN exige ponto no próprio instrumento.
            colocated = (source == "CEMADEN" and dist == 0
                         and numeric(row.get("latitude")) is not None
                         and numeric(row.get("longitude")) is not None
                         and row["latitude"] == row.get("station_lat")
                         and row["longitude"] == row.get("station_lon"))
            if (not row.get("station_id") or dist is None or dist > 5
                    or (dz is None and not colocated) or (dz is not None and abs(dz) > 100)
                    or (source == "CEMADEN" and not colocated)):
                counts["station_unmatched"] += 1
                continue
            end = (t + HOUR/2).replace(minute=0, second=0, microsecond=0)
            if source in GAUGES:
                if (t != utc(row["valid_at"]) or
                        not hour_matches(row, t, required=source != "INMET")):
                    counts["interval_incompatible"] += 1
                    continue
            elif abs(end-t) > timedelta(minutes=10):
                counts["outside_metar_tolerance"] += 1
                continue
            if end >= cutoff:
                continue
            station = row["station_id"]
            wmo = str(row.get("wmo_id") or "")
            if source == "NOAA-GHCNh":
                if station.startswith("BRM000") and not wmo:
                    wmo = station[-5:]
                station = row.get("inmet_id") or ghcnh.INMET_ALIAS.get(station) or wmo or station
            values = row["values"]
            # Manter o registro original para o diagnóstico de lacunas.
            # Um volume inválido não invalida vento ou temperatura.
            amount = values.get("precipitation_mm")
            if source in GAUGES and amount is not None and (numeric(amount, 0) is None or amount > 500):
                values = dict(values, precipitation_mm=None)
                counts["invalid_observed_rain"] += 1
            if row.get("wind_average_minutes") == 10:
                values["wind_speed_10min_kmh"] = values.get("wind_speed_kmh")
            obs = Observation(station, row["point_id"], t, known, values, dist,
                              wmo, row["quality"] == "rejected", row["quality"] == "missing")
            # Dois METAR/SPECI distintos podem cair na mesma hora nominal.
            # Resolver revisões do mesmo boletim antes de escolher o mais próximo.
            key = (source, station, t if source == "NOAA-AWC" else end)
            if key in final:
                counts["station_hour_overlap"] += 1
                old = final[key]
                # Na mesma estação e hora, uma retirada posterior (ou a sua
                # correção) prevalece mesmo após revisão das coordenadas.
                revised = (known > old.known and (obs.missing or obs.rejected or old.missing or old.rejected)
                           or known == old.known and obs.rejected and not old.rejected)
                if known == old.known and old.rejected and not obs.rejected:
                    continue
                if not revised and old.rank(end) <= obs.rank(end):
                    continue
            final[key] = obs
            if train and known < (fit_end if end < fit_end else stack_end if end < stack_end else cutoff):
                frozen[key] = obs

    def by_point(records, fitting=False):
        result = {}
        excluded = set()
        nearest = {}
        for (source, station, end), obs in records.items():
            if source == "INMET" and (obs.rejected or
                    fitting and numeric(obs.values.get("precipitation_mm"), 0) is not None):
                excluded.update(obs.aliases(end))
            if source == "NOAA-AWC" and not (obs.rejected or obs.missing):
                hour = (end + HOUR/2).replace(minute=0, second=0, microsecond=0)
                old = nearest.get((station, hour))
                if old is None or obs.rank(hour) < old.rank(hour):
                    nearest[station, hour] = obs
        for (source, station, end), obs in records.items():
            if obs.rejected or obs.missing:
                continue
            if source == "NOAA-AWC":
                end = (end + HOUR/2).replace(minute=0, second=0, microsecond=0)
                if nearest[station, end] is not obs:
                    continue
            if source == "NOAA-GHCNh" and any(k in excluded for k in obs.aliases(end)):
                counts["training_overlap_inmet" if fitting else "quality_overlap_inmet"] += 1
                continue
            key = (obs.point, source, end)
            if key not in result or obs.rank(end) < result[key].rank(end):
                result[key] = obs
        return result

    result = by_point(final)
    counts["observed_site_hours"] = len(result)
    return result, by_point(frozen, fitting=True)
