r"""Build data/reference/universe_v0.csv from the v0 member list.

The v0 list (archive/v0-baseline/data/Top500.csv) was scraped from a
ranking of subreddits by members, with values such as "58M\\n members".
This writes one clean row per subreddit: rank, lower-case name,
members (an integer) and the URL. The source and scrape date of the
list are not recorded in v0, which the paper states as a limitation.
"""

import re
from pathlib import Path

import polars as pl

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / "archive" / "v0-baseline" / "data" / "Top500.csv"
OUT = ROOT / "data" / "reference" / "universe_v0.csv"
SCALE = {"": 1, "K": 1_000, "M": 1_000_000}


def members(text):
    r"""Parse '58M\\n members' or '950K members' into an integer."""
    match = re.match(r"\s*([\d.]+)\s*([KM]?)", text)
    if match is None:
        raise ValueError(f"cannot read member count: {text!r}")
    return round(float(match.group(1)) * SCALE[match.group(2)])


def main():
    """Write the clean reference list."""
    raw = pl.read_csv(SOURCE)
    clean = raw.select(
        pl.col("Rank").alias("rank"),
        pl.col("Title")
        .str.replace(r"^r/", "")
        .str.to_lowercase()
        .alias("subreddit"),
        pl.col("Users")
        .map_elements(members, return_dtype=pl.Int64)
        .alias("members"),
        pl.col("Title_URL").alias("url"),
    )
    assert clean["subreddit"].n_unique() == len(clean), "duplicate names"
    OUT.parent.mkdir(parents=True, exist_ok=True)
    clean.write_csv(OUT)
    print(f"{len(clean)} subreddits -> {OUT}")


if __name__ == "__main__":
    main()
