"""Gera somente diagnóstico. Saída temporária e substituição atômica."""
import argparse
from datetime import datetime
import json
from pathlib import Path

from .report import UTC, evaluate_archive, utc
from ..collect import atomic
from . import point, seasonal


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--data", type=Path, default=Path("lab/data"))
    cli.add_argument("--output", type=Path, default=Path("lab/reports/latest.json"))
    cli.add_argument("--seasonal-output", type=Path, help="Markdown no mesmo diretório do relatório JSON")
    cli.add_argument("--as-of", type=utc, help="instante UTC exclusivo em ISO 8601")
    cli.add_argument("--days", type=int, help="janela de decisões, em dias. 0 para todo o arquivo")
    cli.add_argument("--train", action="store_true", help="ensaio em janelas temporais separadas")
    cli.add_argument("--regions", action="store_true", help="reservar cada macrorregião por vez")
    cli.add_argument("--holdout-corridor", help="corredor reservado só para o teste temporal")
    args = cli.parse_args()
    point_output = (args.output.with_name("point.md")
                    if not args.train and args.output.name == "latest.json" else None)
    if args.seasonal_output and (args.seasonal_output.resolve().parent != args.output.resolve().parent
                                 or args.seasonal_output.suffix != ".md"
                                 or args.seasonal_output.resolve() == args.output.resolve()):
        cli.error("informe um .md distinto ao lado do relatório JSON")
    if point_output and args.seasonal_output and point_output.resolve() == args.seasonal_output.resolve():
        cli.error("point.md é reservado ao diagnóstico do Tempo no Ponto")
    if args.regions and (not args.train or args.holdout_corridor):
        cli.error("--regions exige --train sem --holdout-corridor")
    if args.holdout_corridor and not args.train:
        cli.error("--holdout-corridor exige --train")
    if args.days is not None and (args.days < 0 or args.train and 0 < args.days < 240):
        cli.error("--days aceita 0 para o arquivo completo ou ao menos 240 dias para treino")
    report = evaluate_archive(args.data, args.as_of or datetime.now(UTC),
                              args.train, args.holdout_corridor, args.days, regions=args.regions)
    atomic(args.output, json.dumps(report, ensure_ascii=False, allow_nan=False,
                                   separators=(",", ":")).encode("utf-8"))
    if args.seasonal_output:
        atomic(args.seasonal_output, seasonal.markdown(report, args.output.name).encode("utf-8"))
    if point_output:
        atomic(point_output, point.markdown(report, args.output.name).encode("utf-8"))
    print(f"{len(report['scores'])} grupos. Relatório experimental salvo em {args.output}.")


if __name__ == "__main__":
    main()
