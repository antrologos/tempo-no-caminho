"""Gera somente diagnóstico. Saída temporária e substituição atômica."""
import argparse
from datetime import datetime
import json
from pathlib import Path

from .report import UTC, evaluate_archive, utc


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--data", type=Path, default=Path("lab/data"))
    cli.add_argument("--output", type=Path, default=Path("lab/reports/latest.json"))
    cli.add_argument("--as-of", type=utc, help="instante UTC exclusivo em ISO 8601")
    cli.add_argument("--train", action="store_true", help="ensaio em janelas temporais separadas")
    cli.add_argument("--holdout-corridor", help="corredor reservado só para o teste temporal")
    args = cli.parse_args()
    if args.holdout_corridor and not args.train:
        cli.error("--holdout-corridor exige --train")
    report = evaluate_archive(args.data, args.as_of or datetime.now(UTC),
                              args.train, args.holdout_corridor)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    tmp = args.output.with_suffix(".tmp")
    tmp.write_text(json.dumps(report, ensure_ascii=False, allow_nan=False, indent=2),
                   encoding="utf-8")
    tmp.replace(args.output)
    print(f"{len(report['scores'])} grupos. Relatório experimental salvo em {args.output}.")


if __name__ == "__main__":
    main()
