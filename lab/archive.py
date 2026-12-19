"""Converte instantâneos já verificados para Parquet privado sem tocar no app."""
import argparse
import os
from pathlib import Path

from .collect import verify


def export(root, out):
    import duckdb

    with duckdb.connect() as connection:
        for manifest in sorted(root.glob("*/*/*/*-*.json")):
            header = verify(manifest)
            target = out / manifest.relative_to(root).with_suffix(".parquet")
            target.parent.mkdir(exist_ok=True, parents=True)
            stage = target.with_suffix(".tmp")
            if stage.exists():
                stage.unlink()
            source = manifest.with_suffix(".jsonl.gz")
            if not header["records"]:
                continue
            rel = connection.read_json(str(source), format="newline_delimited", sample_size=-1)
            rel.write_parquet(str(stage), compression="zstd")
            if connection.read_parquet(str(stage)).count("*").fetchone()[0] != rel.count("*").fetchone()[0]:
                raise ValueError("falha de integridade Parquet")
            os.replace(stage, target)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--data", type=Path, default=Path("lab/data"))
    cli.add_argument("--output", type=Path, required=True)
    args = cli.parse_args()
    export(args.data, args.output)
