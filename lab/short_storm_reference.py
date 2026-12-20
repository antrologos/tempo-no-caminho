"""Previsão do Caminho já disponível no corte das duas horas de chuva forte."""
from datetime import timedelta
from pathlib import Path

from . import extremes, shadow
from .collect import HOUR
from .route_eval import probability
from .science.archive import utc


MARGIN = timedelta(minutes=6)


def reference(data: Path, first, cutoff):
    """Retorna as medições e a chance de 6 mm por (ponto, início comum, hora 1 ou 2)."""
    files, panels, obs, counts = shadow.records(data, first, cutoff)
    archive = data.parent / "benchmarks"
    latest = {}
    # Um lote por vez preserva as versões anteriores até aplicar o corte comum.
    # Uma rodada entre a primeira e a segunda hora não pode atualizar a segunda.
    for batch in reversed(files["forecasts"]):
        rows = extremes.selected({"forecasts": [batch]}, panels, archive, shadow.SITES,
                                 first, cutoff, counts)
        for meta, row, end, _ in rows:
            generated = utc(meta["generated_at"])
            for h in (1, 2):
                start = end - h * HOUR
                if start < first or generated > start - MARGIN:
                    continue
                # selected já verificou decisão <= geração e atraso de até 30 min.
                # Mesmo sem p6, a versão escolhida bloqueia as mais antigas.
                key = row["point"], start, h
                if key not in latest:
                    latest[key] = probability(row["app"].get("p6"))
    return obs, {key: float(value) for key, value in latest.items() if value is not None}
