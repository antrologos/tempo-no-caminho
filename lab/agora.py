"""Escolhe os dois boletins do cache público sem rejuvenescer dados antigos."""
from __future__ import annotations

import argparse
from dataclasses import dataclass
from datetime import datetime, timedelta
import json
from pathlib import Path
import shutil

from . import sources as s
from . import lightning as glm
from . import visibility as metar

CHANNELS = ("lightning", "visibility")
# Evita duplicar as consultas quando o cron e o laboratório coincidem.
# Margem para o atraso de publicação do GLM e a variação dos runners.
REFRESH = timedelta(minutes=8)


@dataclass(frozen=True)
class Bulletin:
    generated: datetime
    latest: datetime
    count: int


def stamp(value):
    if not isinstance(value, str) or not value.endswith("Z"):
        raise ValueError("horário UTC inválido")
    return datetime.fromisoformat(value[:-1] + "+00:00")


def inspect(path, channel, now):
    """Ler metadados do produto já validado pelos leitores, inclusive se expirou."""
    try:
        if path.stat().st_size > 1_800_000:  # mesmo teto de src/snapshots.js
            return None
        doc = json.loads(path.read_bytes())
        if doc["schema"] != 1 or doc.get("error"):
            return None
        generated = stamp(doc["generated_at"])
        if generated > now:
            return None
        if channel == "lightning":
            latest = stamp(doc["latest_at"])
            begin, end = stamp(doc["window_start"]), stamp(doc["window_end"])
            if (doc["source"] != glm.SOURCE or doc["coverage"] not in ("complete", "partial")
                    or doc["expected"] != glm.SLOTS or not 1 <= doc["received"] <= glm.SLOTS
                    or not begin < latest <= end <= generated or end - begin != glm.STEP * glm.SLOTS
                    or not isinstance(doc["flashes"], list) or len(doc["flashes"]) > glm.MAX_FLASHES):
                return None
            # Trinta arquivos válidos sem flashes são uma observação legítima.
            return Bulletin(generated, latest, len(doc["flashes"]))
        stations, abroad = doc["stations"], doc.get("international", [])
        if (doc["source"] != "NOAA-AWC" or not isinstance(stations, list) or len(stations) > 600
                or not isinstance(abroad, list) or len(abroad) > 10_000):
            return None
        times = [stamp(row["observed_at"]) for row in stations]
        times.extend(datetime.fromtimestamp(row[5], s.UTC) for row in abroad)
        if not times or not generated - metar.MAX_AGE <= min(times) <= max(times) <= generated:
            return None
        return Bulletin(generated, max(times), len(times))
    except (OSError, ValueError, TypeError, KeyError, IndexError, OverflowError):
        return None


def due(previous, now):
    needed = []
    for name in CHANNELS:
        old = inspect(previous / f"{name}.json", name, now)
        # METAR pode ser horário. O GLM tem um novo arquivo a cada 20 s.
        if (old is None or now - old.generated >= REFRESH or
                name == "lightning" and now - old.latest >= timedelta(minutes=10)):
            needed.append(name)
    return needed


def select(previous, current, requested, now, summary):
    """Manter os bytes exatos de cada fonte que não pôde ser renovada."""
    changed = False
    failures = []
    for name in CHANNELS:
        before, after = previous / f"{name}.json", current / f"{name}.json"
        old = inspect(before, name, now)
        new = inspect(after, name, now) if name in requested else None
        max_age = timedelta(minutes=20) if name == "lightning" else metar.MAX_AGE
        if (new and now - new.latest < max_age and
                (not old or new.generated > old.generated and new.latest >= old.latest)):
            changed = True
            selected, label = new, "atualizado"
        else:
            if name in requested:
                failures.append(name)
            if before.is_file():
                shutil.copyfile(before, after)
            selected, label = old, "mantido"
        if selected:
            print(f"- {name} · {label} · coleta {s.iso(selected.generated)} · "
                  f"último dado {s.iso(selected.latest)} · {selected.count} registros", file=summary)
        else:
            print(f"- {name} · sem boletim utilizável", file=summary)
    # O ramo exige os dois arquivos. Não criá-lo incompleto na primeira rodada.
    ready = changed and all((current / f"{name}.json").is_file() for name in CHANNELS)
    return ready, failures


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("previous", type=Path)
    cli.add_argument("--current", type=Path)
    cli.add_argument("--due", default="")
    cli.add_argument("--output", required=True, type=Path)
    cli.add_argument("--summary", required=True, type=Path)
    args = cli.parse_args()
    now = s.now()
    with args.output.open("a") as output, args.summary.open("a") as summary:
        if args.current is None:
            requested = " ".join(due(args.previous, now))
            print(f"due={requested}", file=output)
            if not requested:
                print("Boletins recentes. Sem nova consulta ou publicação.", file=summary)
            return
        publish, failures = select(args.previous, args.current, args.due.split(), now, summary)
        print("publish=" + str(publish).lower(), file=output)
        print("failures=" + " ".join(failures), file=output)
        for name in failures:
            print(f"::warning::{name} sem renovação válida. A validade original foi preservada.")


if __name__ == "__main__":
    main()
