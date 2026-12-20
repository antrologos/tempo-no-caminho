"""Diagnóstico das lacunas de medição de chuva nas passagens simuladas."""
from collections import Counter

from .collect import HOUR
from .science.archive import hour_matches, numeric, read_batch, utc

LABELS = {
    "empty": "Boletim sem medições",
    "missing_field": "Boletim sem medida de chuva",
    "pending": "Sem boletim, hora encerrada há menos de 2 h",
    "no_report": "Sem boletim elegível no arquivo",
    "rejected": "Medição reprovada no controle de qualidade",
    "invalid": "Dados incompatíveis ou fora dos limites",
    "unknown": "Causa indeterminada",
}


def _diagnose(row, site, end):
    """O classificador não fornece valores ao avaliador e não substitui estações."""
    cemaden = row["source"] == "CEMADEN"
    station = site.get("station_id") if cemaden else site.get("inmet_id") or site.get("wmo_id")
    if (row["source"] != site["network"] or not station or station != row.get("station_id")
            or any(k in row and row[k] != site.get(k) for k in ("latitude", "longitude", "wmo_id"))):
        return "invalid"
    if (end > utc(row["retrieved_at"]) or end != utc(row.get("observed_at") or row["valid_at"])
            or not hour_matches(row, end, required=cemaden)):
        return "invalid"

    # Mesmos limites de representatividade de science.archive.load_observations.
    distance = numeric(row.get("distance_km"), 0)
    altitude = numeric(row.get("elevation_delta_m"))
    if (distance is None or distance > 5 or (altitude is None and not cemaden)
            or (altitude is not None and abs(altitude) > 100)):
        return "invalid"
    if cemaden:
        for axis, coord in (("latitude", "station_lat"), ("longitude", "station_lon")):
            if distance != 0 or numeric(row.get(axis)) is None or row[axis] != row.get(coord):
                return "invalid"

    if row["quality"] == "rejected":
        return "rejected"
    if row["quality"] == "missing":
        return "empty"
    rain = row["values"].get("precipitation_mm")
    if rain is None:
        return "missing_field"
    if numeric(rain, 0) is None or rain > 500:
        return "invalid"
    # Há uma medida plausível. Se o avaliador ainda detectar uma lacuna,
    # não atribuí-la ao instrumento nem a um boletim ausente.
    return "unknown"


def missing_index(files, since, cutoff, sites):
    """Indexa a última revisão direta conhecida antes do corte, por ponto e hora UTC.

    Consultar somente depois de esgotar os canais aceitos por route_eval.measured,
    inclusive a retransmissão GHCNh. Revisões simultâneas conflitantes são ambíguas.
    """
    result, counts = {}, Counter()
    for kind in ("inmet", "cemaden"):
        for batch in sorted(files.get(kind, ())):
            decision, path, _ = batch
            if decision < since or decision >= cutoff or path.name.startswith("cemaden-extra-"):
                continue
            for row in read_batch(batch, counts):
                point = row["point_id"]
                if point not in sites:
                    continue
                end = utc(row["valid_at"])
                if not since <= end < cutoff:
                    continue
                key = point, end
                reason = _diagnose(row, sites[point], end)
                previous = result.get(key)
                if previous and previous[0] == decision and previous[1] != reason:
                    reason = "unknown"
                result[key] = decision, reason
    return {key: reason for key, (_, reason) in result.items()}


def missing_reason(index, point, end, cutoff):
    """Distingue atraso possível de lacuna antiga, sem alegar falha do sensor."""
    if end >= cutoff:
        return "unknown"
    return index.get((point, end), "pending" if cutoff - end < 2*HOUR else "no_report")
