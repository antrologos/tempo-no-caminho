"""Análise de sensibilidade da chuva horária. Não altera as observações centrais."""
import numpy as np

MIN_ZERO_RUN = 90 * 24


def exclude_suspect(origin, obs):
    """Devolve uma cópia filtrada e contagens da união das duas exclusões.

    Usa os eixos de study.load_gauges. A coluna j termina na hora UTC origin+j
    desde a época Unix. Zeros consecutivos podem atravessar o ano civil, mas
    uma lacuna ou chuva interrompe a sequência. A segunda regra avalia apenas
    as leituras presentes em cada estação-ano, incluindo anos parciais.
    """
    obs = np.asarray(obs)
    if (not isinstance(origin, (int, np.integer)) or obs.ndim != 2
            or not obs.shape[1] or obs.dtype.kind not in "fiu"):
        raise ValueError("Esperada uma matriz de estações por hora e uma origem em horas UTC")
    excluded = np.zeros(obs.shape, dtype=bool)
    runs = 0
    for row, mask in zip(obs, excluded):
        edges = np.flatnonzero(np.diff(row == 0, prepend=False, append=False))
        spans = edges.reshape(-1, 2)
        for start, stop in spans[spans[:, 1] - spans[:, 0] >= MIN_ZERO_RUN]:
            mask[start:stop] = True
            runs += 1

    hours = (np.arange(obs.shape[1], dtype=np.int64) + int(origin)).astype("datetime64[h]")
    years = hours.astype("datetime64[Y]")
    bounds = np.r_[0, np.flatnonzero(years[1:] != years[:-1]) + 1, len(years)]
    by_year = {}
    for start, stop in zip(bounds[:-1], bounds[1:]):
        data = obs[:, start:stop]
        mask = excluded[:, start:stop]
        zeros = (data == 0).sum(axis=1)
        only_zero = (zeros > 0) & (zeros == np.isfinite(data).sum(axis=1))
        long_hours = int(mask.sum())
        zero_hours = int(zeros[only_zero].sum())
        mask[only_zero] = data[only_zero] == 0
        total = int(mask.sum())
        by_year[str(years[start])] = dict(
            excluded_hours=total, affected_stations=int(mask.any(axis=1).sum()),
            long_run_hours=long_hours, zero_station_years=int(only_zero.sum()),
            zero_year_hours=zero_hours, overlap_hours=long_hours + zero_hours - total,
        )

    stats = dict(by_year=by_year, long_runs=runs, affected_stations=int(excluded.any(axis=1).sum()))
    for key in ("excluded_hours", "long_run_hours", "zero_station_years", "zero_year_hours", "overlap_hours"):
        stats[key] = sum(summary[key] for summary in by_year.values())
    result = obs.copy() if obs.dtype.kind == "f" else obs.astype(float)
    result[excluded] = np.nan
    return result, stats
