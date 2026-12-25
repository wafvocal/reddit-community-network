"""Write the interactive companions to the static figures.

    python scripts/make_interactive.py

Writes HTML files to ``docs/interactive/`` from ``results/`` and the
gateway edge list in ``data/processed/gateways.parquet``. Only
subreddit-level aggregates appear in them.
"""

from pathlib import Path

import numpy as np
import polars as pl

from redditnet import config
from redditnet.interactive import (
    apply_layout,
    backbone_chart,
    community_names,
    gateway_sankey,
    role_chart,
    save_html,
)

ROOT = Path(__file__).resolve().parent.parent
NAMES = {
    "bicm": "BiCM (log-lift)",
    "noise_corrected": "Noise-corrected",
    "disparity": "Disparity filter",
    "cosine": "Cosine (all pairs)",
    "v0_inverted": "v0 inverted (control)",
    "popularity": "Popularity only",
}


def main():
    """Draw and save every interactive chart."""
    cfg = config.load()
    results = ROOT / cfg["paths"]["results"]
    out = ROOT / "docs" / "interactive"
    table = pl.read_csv(results / "communities.csv")

    test = pl.read_csv(results / "backbone_test.csv")
    fig, _ = backbone_chart(test, NAMES)
    apply_layout(
        fig,
        "Cosine predicts next-month joins best; BiCM trails popularity",
        "Each dot is one origin month; hover for AUC and recall at 10",
        "Reddit comments and posts, 500 subreddits, Feb-Jun 2024; "
        "200,000 sampled users per month",
    )
    save_html(fig, out / "backbone_test.html")

    fig = role_chart(table, "gateway_score_activity")
    apply_layout(
        fig,
        "Subreddits that bridge communities tend to be gateways",
        "Each point is a subreddit; larger points have more gateway edges "
        "into other communities",
        "BiCM backbone of Jan-Jun 2024; gateways under the activity null",
        height=560,
    )
    save_html(fig, out / "roles_gateways.html")

    edges = pl.read_parquet(
        ROOT / cfg["paths"]["processed"] / "gateways.parquet"
    ).filter(pl.col("null") == "activity")
    sizes = np.load(ROOT / cfg["paths"]["processed"] / "network_pooled.npz")[
        "sub_degree"
    ]
    fig = gateway_sankey(edges, table, community_names(table, sizes))
    fig.update_layout(margin={"b": 260})
    apply_layout(
        fig,
        "Gateway movers between communities, by community of origin",
        "Movers along gateway edges, summed over four origin months; left: "
        "community of origin, right: community joined",
        "Reddit, 500 subreddits, moves from Feb-May to Mar-Jun 2024",
        height=820,
        source_y=-0.42,
    )
    save_html(fig, out / "gateway_flows.html")
    print(f"wrote {len(list(out.glob('*.html')))} files to {out}")


if __name__ == "__main__":
    main()
