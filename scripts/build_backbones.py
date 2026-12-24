"""Build the five RQ2 backbones of the pooled network.

    python scripts/build_backbones.py

Writes ``data/processed/backbones_pooled.npz`` (one weight matrix per
method) and ``results/backbones_compared.csv`` with the edges, density
and overlap with the BiCM backbone of each method.
"""

from pathlib import Path

import numpy as np
import polars as pl

from redditnet import config
from redditnet.backbones import METHODS, build_all

ROOT = Path(__file__).resolve().parent.parent


def main():
    """Build, save and summarise the pooled backbones."""
    cfg = config.load()
    processed = ROOT / cfg["paths"]["processed"]
    data = np.load(processed / "network_pooled.npz")
    out = build_all(
        data["cooc"],
        data["sub_degree"],
        data["user_degree_hist"],
        q=cfg["network"]["bh_q"],
    )
    np.savez_compressed(processed / "backbones_pooled.npz", **out)

    n = data["cooc"].shape[0]
    upper = np.triu_indices(n, k=1)
    bicm = out["bicm"][upper] > 0
    rows = []
    for name in METHODS:
        kept = out[name][upper] > 0
        rows.append(
            {
                "method": name,
                "edges": int(kept.sum()),
                "density": round(kept.mean(), 4),
                "edges_shared_with_bicm": int((kept & bicm).sum()),
                "jaccard_with_bicm": round(
                    (kept & bicm).sum() / max((kept | bicm).sum(), 1), 4
                ),
            }
        )
    table = pl.DataFrame(rows)
    table.write_csv(ROOT / cfg["paths"]["results"] / "backbones_compared.csv")
    print(table)


if __name__ == "__main__":
    main()
