"""Decide quando abrir uma rodada nacional, sem datar previsões no passado."""
import argparse
from datetime import timedelta
from itertools import product
import json
from pathlib import Path

from . import sources as s
from .collect import BUDGET, COST, HOUR, verify
from .science.archive import utc

# Limite da etapa de coleta no Actions. Não juntar painéis de tentativas
# independentes só porque caíram na mesma janela de seis horas.
CAPTURE_LIMIT = timedelta(minutes=25)


def slot(now):
    # 01h37 UTC + 6n, inclusive quando um job sai atrasado da fila.
    base = now.replace(hour=1, minute=37, second=0, microsecond=0)
    return base + ((now-base)//(6*HOUR))*(6*HOUR)


def decision(root, now):
    begin = slot(now)
    panels = (("forecasts", s.POINTS), ("forecasts-gauges", s.STATIONS),
              ("forecasts-cemaden", s.CEMADEN))
    hashes = {prefix: s.digest(panel.read_bytes()) for prefix, panel in panels}
    recent = {prefix: [] for prefix, _ in panels}
    used = 0
    for date in (now, now-24*HOUR):
        directory = root / date.strftime("%Y/%m/%d")
        path = directory / "quota.json"
        if path.exists():
            used += sum(x["cost"] for x in json.loads(path.read_bytes())
                        if now.timestamp()-x["time"] < 86400)
        # O nome indica o início de cada painel, que pode cair em outra
        # hora ou data. A decisão registrada indica quando o lote ficou pronto.
        for prefix, expected in hashes.items():
            for path in directory.glob(f"{prefix}-[0-9][0-9].json"):
                info = json.loads(path.read_bytes())
                when = utc(info["decision_at"])
                if when > now:
                    raise ValueError("relógio da coleta anterior está no futuro")
                if (when < begin or info["data_type"] != "forecasts" or
                        info["panel_sha256"] != expected or not info["records"] or info["errors"]):
                    continue
                verify(path)
                recent[prefix].append(when)
    # A fila de previsão é sequencial, na ordem dos três painéis acima.
    for first, gauges, cemaden in product(*recent.values()):
        if first <= gauges <= cemaden <= first + CAPTURE_LIMIT:
            return False, "rodada do período já disponível"
    batches = sum((len(s.read_panel(p))+9)//10 for _, p in panels)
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
        print(f'start={s.iso(now)}', file=out)


if __name__ == "__main__":
    main()
