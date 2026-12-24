"""Draw the study figures from the files in results/.

    python scripts/make_figures.py

Each figure is saved as PNG, SVG and PDF with an alt-text file in
``figures/``.
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import numpy as np
import polars as pl

from redditnet import config, viz
from redditnet.figures import activity_figure

ROOT = Path(__file__).resolve().parent.parent


def fig01(cfg, results, out):
    """Draw figure 1: activity tail and inequality."""
    tails = pl.read_csv(results / "tails.csv").row(0, named=True)
    ccdf = pl.read_csv(results / "activity_ccdf.csv")
    actions = (
        pl.scan_parquet(
            ROOT / cfg["paths"]["interim"] / "interactions.parquet"
        )
        .group_by("user_id")
        .agg((pl.col("n_comments").sum() + pl.col("n_posts").sum()).alias("a"))
        .collect()["a"]
        .to_numpy()
    )
    top = round(100 * tails["top_1pct_share"])
    title = f"The most active 1% of users make {top}% of all actions"
    source = (
        f"Reddit comments and posts, Jan-Jun 2024, "
        f"{tails['users']:,} users after bot removal. "
        "Tail fit: discrete power law above x_min. A lognormal and a "
        "truncated power law both fit better (likelihood-ratio p < 1e-30)."
    )
    fig = activity_figure(ccdf, np.asarray(actions), tails, title, source)
    alt = (
        f"Left: log-log CCDF of actions per user with a power-law fit "
        f"from {tails['xmin']:.0f} (alpha {tails['alpha']:.2f}). Right: "
        f"Lorenz curve with Gini {tails['gini']:.3f}."
    )
    viz.save(fig, "fig01_activity", out, alt=alt)


def main():
    """Draw every figure whose results exist."""
    cfg = config.load()
    results = ROOT / cfg["paths"]["results"]
    out = ROOT / cfg["paths"]["figures"]
    fig01(cfg, results, out)


if __name__ == "__main__":
    main()
