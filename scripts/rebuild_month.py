"""Rebuild one route-A monthly file from the raw monthly dump.

    python scripts/rebuild_month.py --month 2024-05 --raw-dir RAW

RAW is the folder that holds ``comments/RC_2024-05.zst`` and
``submissions/RS_2024-05.zst``.

The raw dumps are streamed with ``redditnet.extract`` (kept with
timestamps in data/raw/route_b/), then written in the route-A format:
one row per comment or submission with author, subreddit and a count
of 1, limited to the 500 reference subreddits, with ``[deleted]`` and
AutoModerator removed, as the v0 extraction did. An existing route-A
file is renamed ``*.v0-truncated.parquet`` rather than overwritten.
"""

import argparse
from pathlib import Path

import polars as pl

from redditnet.extract import extract

ROOT = Path(__file__).resolve().parent.parent
ROUTE_A = ROOT / "data" / "raw" / "route_a"
ROUTE_B = ROOT / "data" / "raw" / "route_b"
UNIVERSE = ROOT / "data" / "reference" / "universe_v0.csv"
EXCLUDED = ["[deleted]", "AutoModerator"]
KINDS = {
    "comments": ("RC", "count_comments"),
    "submissions": ("RS", "count_posts"),
}


def main():
    """Extract, filter and write the route-A files for one month."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--month", required=True, help="e.g. 2024-05")
    parser.add_argument(
        "--raw-dir",
        type=Path,
        required=True,
        help="folder holding comments/ and submissions/",
    )
    parser.add_argument(
        "--kind",
        choices=list(KINDS),
        action="append",
        help="limit to one kind; default both",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="report the filter counts without writing route-A files",
    )
    args = parser.parse_args()

    subreddits = set(pl.read_csv(UNIVERSE)["subreddit"].to_list())
    for kind in args.kind or list(KINDS):
        prefix, count_col = KINDS[kind]
        raw = args.raw_dir / kind / f"{prefix}_{args.month}.zst"
        full = ROUTE_B / f"{kind}_{args.month}.parquet"
        if not full.exists():
            report = extract(raw, full, subreddits=subreddits)
            print(
                f"{kind}: {report.lines} lines, {report.kept} kept, "
                f"{report.bad_json} unparsable"
            )
        rows_in = pl.scan_parquet(full).select(pl.len()).collect().item()
        rows = (
            pl.scan_parquet(full)
            .filter(~pl.col("author").is_in(EXCLUDED))
            .select(
                "author",
                "subreddit",
                pl.lit(1, dtype=pl.Int64).alias(count_col),
            )
            .collect()
        )
        print(
            f"{kind}: author filter kept {len(rows):,} of {rows_in:,} rows "
            f"({rows_in - len(rows):,} by {', '.join(EXCLUDED)})"
        )
        if args.dry_run:
            continue
        target = ROUTE_A / f"{kind}_{args.month}.parquet"
        if target.exists():
            old = target.with_suffix(".v0-truncated.parquet")
            if not old.exists():
                target.rename(old)
            else:
                target.unlink()
        rows.write_parquet(target)
        print(f"{kind}: wrote {len(rows):,} rows to {target.name}")


if __name__ == "__main__":
    main()
