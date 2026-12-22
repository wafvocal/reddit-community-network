"""Measure inequality and the tail of per-user activity.

    python scripts/build_tails.py

Activity is each user's comments plus posts over the six months, after
bots are removed. Writes ``results/tails.csv`` (Gini with a bootstrap
interval, top shares and the tail fit) and ``results/activity_ccdf.csv``
(the empirical CCDF on a log grid, for the figure).
"""

from pathlib import Path

import numpy as np
import polars as pl

from redditnet import config
from redditnet.tails import fit_tail, gini_interval, top_share

ROOT = Path(__file__).resolve().parent.parent


def main():
    """Compute and save the inequality and tail results."""
    cfg = config.load()
    inter = pl.scan_parquet(
        ROOT / cfg["paths"]["interim"] / "interactions.parquet"
    )
    actions = (
        inter.group_by("user_id")
        .agg((pl.col("n_comments").sum() + pl.col("n_posts").sum()).alias("a"))
        .collect()["a"]
        .to_numpy()
    )
    g, low, high = gini_interval(
        actions, n_boot=200, seed=cfg["study"]["seed"]
    )
    row = {
        "users": actions.size,
        "actions": int(actions.sum()),
        "median_actions": float(np.median(actions)),
        "gini": g,
        "gini_low": low,
        "gini_high": high,
        "top_1pct_share": top_share(actions, 0.01),
        "top_10pct_share": top_share(actions, 0.10),
    }
    row |= fit_tail(actions)
    results = ROOT / cfg["paths"]["results"]
    pl.DataFrame([row]).write_csv(results / "tails.csv")

    grid = np.unique(np.round(np.logspace(0, np.log10(actions.max()), 200)))
    ordered = np.sort(actions)
    share = 1 - np.searchsorted(ordered, grid, side="left") / ordered.size
    pl.DataFrame({"actions": grid, "share_at_least": share}).write_csv(
        results / "activity_ccdf.csv"
    )
    print(row)


if __name__ == "__main__":
    main()
