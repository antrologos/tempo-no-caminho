"""Decide quando abrir uma rodada nacional, sem datar previsões no passado."""
import argparse
import json
from pathlib import Path

from . import sources as s
from .collect import BUDGET, COST, HOUR, verify
from .science.archive import utc


def slot(now):
    # 01h37 UTC + 6n, inclusive quando um job sai atrasado da fila.
    base = now.replace(hour=1, minute=37, second=0, microsecond=0)
    return base + ((now-base)//(6*HOUR))*(6*HOUR)


def decision(root, now):
    begin = slot(now)
    recent = []
    used = 0
    for date in (now, now-24*HOUR):
        directory = root / date.strftime("%Y/%m/%d")
        path = directory / "quota.json"
        if path.exists():
            used += sum(x["cost"] for x in json.loads(path.read_bytes())
                        if now.timestamp()-x["time"] < 86400)
        for path in directory.glob("forecasts-??.json"):
            info = json.loads(path.read_bytes())
            when = utc(info["decision_at"])
            if when > now:
                raise ValueError("relógio da coleta anterior está no futuro")
            if info["records"] and not info["errors"]:
                recent.append((when,path))
    if recent:
        last, path = max(recent)
        verify(path)
        if last >= begin:
            suffix = path.name[-7:]
            complete = True
            for prefix, panel in (("forecasts-gauges-",s.STATIONS), ("forecasts-cemaden-",s.CEMADEN)):
                other = path.with_name(prefix+suffix)
                if not other.exists():
                    complete = False
                    break
                extra = verify(other)
                if extra["panel_sha256"] != s.digest(panel.read_bytes()) or not extra["records"] or extra["errors"]:
                    complete = False
                    break
            if complete:
                return False, "rodada do período já disponível"
    batches = sum((len(s.read_panel(p))+9)//10 for p in (s.POINTS,s.STATIONS,s.CEMADEN))
    reserve = batches*sum(COST[k] for k in ("forecast","ensemble","history"))
    if used+reserve > BUDGET:
        return False, "reserva insuficiente para os três painéis nas últimas 24 horas"
    return True, "nova rodada" if now-begin < HOUR else "recuperação de rodada atrasada"


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--data", type=Path, required=True)
    cli.add_argument("--output", type=Path, required=True)
    args = cli.parse_args()
    now = s.now()
    run, why = decision(args.data,now)
    print(f'{"::warning::" if "insuficiente" in why or "atrasada" in why else ""}'
          f'Período iniciado em {s.iso(slot(now))} — {why}.')
    with args.output.open("a") as out:
        print(f'capture={"true" if run else "false"}', file=out)


if __name__ == "__main__":
    main()
