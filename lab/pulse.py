"""Pancadas na próxima hora. A previsão só usa as três imagens anteriores do GOES."""
from datetime import timedelta

import numpy as np

from . import goes_rain as goes
from .science.archive import numeric

MODEL = "pancada-1h-v1"
LEVELS = {"rain": .2, "heavy": 6.}
METHODS = ("persistence", "nearby", "candidate")
RADIUS_KM = 20
NEAR_KM = 12
CLOSING_KM = 4
C = goes.SIZE // 2
R = int(RADIUS_KM / goes.KM)
# Uma fileira extra de cada lado dá suporte à janela de 3 × 3.
CROP = slice(C - R - 1, C + R + 2)
AXIS = np.arange(-R, R+1) * goes.KM
DISTANCE = np.hypot(AXIS[:, None], AXIS[None, :])
DISK = DISTANCE <= RADIUS_KM


def _signal(crop, level):
    # A taxa de um núcleo sustentada por meia hora atingiria o limiar horário.
    intense = crop >= 2 * level
    windows = np.lib.stride_tricks.sliding_window_view(intense, (3, 3), axis=(1, 2))
    cores = intense[:, 1:-1, 1:-1] & (windows.sum(axis=(-1, -2)) >= 5) & DISK
    distances = [float(DISTANCE[mask].min()) if mask.any() else None for mask in cores]
    # Sem núcleo no disco, 20 km é apenas um limite inferior. Não inferir velocidade.
    first, middle, last = (RADIUS_KM if d is None else d for d in distances)
    persistence = bool(crop[-1, R+1, R+1] >= level)
    nearby = last <= NEAR_KM
    closing = nearby and first >= middle >= last and first - last >= CLOSING_KM
    return dict(persistence=persistence, nearby=persistence or nearby,
                candidate=persistence or closing, km=distances)


def forecast(grids):
    """Todas as variantes usam a mesma cobertura. Uma lacuna não simula formação."""
    patches = []
    for grid in grids:
        if grid is None or np.shape(grid) != (goes.SIZE, goes.SIZE):
            return None
        patch = np.ma.asarray(grid[CROP, CROP], dtype=float).filled(np.nan)
        if not np.all((patch >= 0) & (patch <= 500)):
            return None
        patches.append(patch)
    if len(patches) != 3:
        return None
    crop = np.stack(patches)
    result = {name: _signal(crop, level) for name, level in LEVELS.items()}
    # Um núcleo forte pode avançar dentro de uma área de chuva fraca estacionária.
    if result["heavy"]["candidate"]:
        result["rain"]["candidate"] = True
    result["silent"] = bool(np.all(crop[:, 1:-1, 1:-1][:, DISK] < LEVELS["rain"]))
    return result


def issue(frames, points, decision):
    """O coletor valida publicação, produto, projeção e máscara de qualidade."""
    rows = dict.fromkeys(points)
    if (frames and len(frames) == 3 and decision-goes.MAX_AGE <= frames[-1][0] <= decision
            and all(timedelta(minutes=9) <= b[0]-a[0] <= timedelta(minutes=11)
                    for a, b in zip(frames, frames[1:]))):
        for point in rows:
            rows[point] = forecast([fields.get(point) for _, fields in frames])
    return dict(model=MODEL, rows=rows)


def _group():
    return dict(closed=0, measured=0, available=0, pairs=0, events_without_signal=0,
                silent_events=0, **{method: dict(hits=0, false=0, misses=0, correct_dry=0)
                                   for method in METHODS})


def window():
    return {name: {group: _group() for group in
                   ("all", "onset", "continued", "isolated", "missing_previous", "missing_following")}
            for name in LEVELS}


def _valid(mm):
    return numeric(mm, 0) is not None and mm <= 500


def add(window, row, previous, observed, following):
    """Os dois vizinhos estratificam a verificação, nunca a emissão."""
    groups = ["all"]
    if not _valid(previous):
        groups.append("missing_previous")
    elif previous >= LEVELS["rain"]:
        groups.append("continued")
    else:
        groups.append("onset")
        if not _valid(following):
            groups.append("missing_following")
        elif following < LEVELS["rain"]:
            groups.append("isolated")
    for name, level in LEVELS.items():
        for key in groups:
            group = window[name][key]
            group["closed"] += 1
            group["available"] += int(row is not None)
            if not _valid(observed):
                continue
            group["measured"] += 1
            event = observed >= level
            if row is None:
                group["events_without_signal"] += int(event)
                continue
            group["pairs"] += 1
            group["silent_events"] += int(event and row["silent"])
            for method in METHODS:
                alarm = row[name][method]
                if event:
                    group[method]["hits" if alarm else "misses"] += 1
                else:
                    group[method]["false" if alarm else "correct_dry"] += 1


def markdown(window):
    lines = ["", "## Pancadas na próxima hora", "",
             f"Ensaio {MODEL} em horas cheias UTC. Cada trio compara **aproximação / "
             "vizinhança / persistência** nos mesmos pontos e horários. O recorte isolado "
             "exige duas horas vizinhas medidas abaixo de 0,2 mm e está contido nos inícios.",
             "", "| Limiar | Recorte | Medições / encerradas | Pares | Acertos | Falsos | "
             "Perdas | Eventos sem previsão |",
             "|---|---|---:|---:|---:|---:|---:|---:|"]
    for name, level in (("rain", "0,2 mm"), ("heavy", "6 mm")):
        for key, label in (("all", "Total"), ("onset", "Início"), ("isolated", "Isolada"),
                           ("continued", "Continuação")):
            g = window[name][key]
            scores = [" / ".join(str(g[method][metric]) for method in reversed(METHODS))
                      if g["pairs"] else "—" for metric in ("hits", "false", "misses")]
            lines.append(f"| {level} | {label} | {g['measured']} / {g['closed']} | {g['pairs']} | "
                         f"{' | '.join(scores)} | {g['events_without_signal']} |")
    return lines + ["", "Horas vizinhas só entram na verificação. O acumulado horário não informa "
                    "a duração da chuva. [Método e limites](https://github.com/antrologos/"
                    "tempo-no-caminho/blob/main/lab/PANCADAS.md)", ""]
