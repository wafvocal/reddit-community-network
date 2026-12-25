"""Count missing values in every route A source file.

Writes ``results/null_counts.csv``: size on disk, rows and nulls per
column for each monthly file, including the truncated v0 copy of May
kept for the record. The loader fills only the structural nulls of its
comment-post join (a user with comments but no posts gets 0 posts).
"""

from pathlib import Path

import polars as pl

from redditnet import config

ROOT = Path(__file__).resolve().parent.parent


def main():
    """Scan each Parquet file and write the null counts."""
    cfg = config.load()
    folder = ROOT / cfg["paths"]["raw"] / "route_a"
    rows = []
    for path in sorted(folder.rglob("*.parquet")):
        frame = pl.scan_parquet(path)
        cols = frame.collect_schema().names()
        counts = frame.select(
            [pl.len().alias("rows")]
            + [pl.col(c).null_count().alias(f"null_{c}") for c in cols]
        ).collect()
        rows.append(
            {
                "file": path.name,
                "bytes": path.stat().st_size,
                **counts.row(0, named=True),
            }
        )
    table = pl.DataFrame(rows, strict=False)
    table.write_csv(ROOT / cfg["paths"]["results"] / "null_counts.csv")
    print(table)


if __name__ == "__main__":
    main()
