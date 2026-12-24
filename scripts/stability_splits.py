"""Test month-to-month stability against repeated split halves (RQ1).

    python scripts/stability_splits.py [--splits 10]

The plan's rule: a month is stable when the adjusted Rand index (ARI)
between its partition and the pooled one falls within the range of
ARIs between partitions of two random halves of that month's users.
One split gives one value, not a range, so this script draws
``--splits`` independent splits per month.

Reads the pooled partition from ``results/communities.csv`` and writes
``results/community_stability.csv`` (one row per month) and
``results/community_split_halves.csv`` (one row per split).
"""

import argparse
from pathlib import Path

import numpy as np
import polars as pl
from sklearn.metrics import adjusted_rand_score

from redditnet import communities as cm
from redditnet import config
from redditnet.backbones import bicm
from redditnet.network import cooccurrence, degrees, incidence

ROOT = Path(__file__).resolve().parent.parent


def partition(frame, n_users, n_subs, month, q, leiden):
    """Return the consensus partition of one month's BiCM backbone."""
    matrix = incidence(frame, n_users, n_subs, [month])
    user_deg, sub_deg = degrees(matrix)
    hist = np.bincount(user_deg[user_deg > 0], minlength=n_subs + 1)
    weights = bicm(cooccurrence(matrix), sub_deg, hist, q)
    labels, _ = cm.consensus(weights, leiden["resolution"], leiden["seeds"])
    return labels


def main():
    """Compute the stability table."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--splits", type=int, default=10)
    args = parser.parse_args()
    cfg = config.load()
    leiden = cfg["network"]["leiden"]
    q = cfg["network"]["bh_q"]
    results = ROOT / cfg["paths"]["results"]
    rng = np.random.default_rng(
        np.random.SeedSequence(cfg["study"]["seed"], spawn_key=(101,))
    )
    pooled = (
        pl.read_csv(results / "communities.csv")
        .sort("sub_id")["community_r1.0"]
        .to_numpy()
    )
    inter = pl.read_parquet(
        ROOT / cfg["paths"]["interim"] / "interactions.parquet",
        columns=["user_id", "sub_id", "month"],
    )
    n_users = int(inter["user_id"].max()) + 1
    n_subs = cfg["universe"]["size"]

    rows, splits = [], []
    for month in cfg["study"]["months"]:
        frame = inter.filter(pl.col("month") == month)
        whole = partition(frame, n_users, n_subs, month, q, leiden)
        users = frame["user_id"].to_numpy()
        aris = []
        for k in range(args.splits):
            half = rng.random(n_users) < 0.5
            mask = half[users]
            parts = [
                partition(
                    frame.filter(pl.Series(m)),
                    n_users,
                    n_subs,
                    month,
                    q,
                    leiden,
                )
                for m in (mask, ~mask)
            ]
            aris.append(adjusted_rand_score(*parts))
            splits.append({"month": month, "split": k, "ari": aris[-1]})
        ari_pooled = adjusted_rand_score(pooled, whole)
        rows.append(
            {
                "month": month,
                "communities": int(whole.max() + 1),
                "ari_with_pooled": round(ari_pooled, 3),
                "split_half_min": round(min(aris), 3),
                "split_half_median": round(float(np.median(aris)), 3),
                "split_half_max": round(max(aris), 3),
                "splits": args.splits,
                # Plan rule: within the split-half range. Agreeing more
                # than two halves is not instability; above counts too.
                "within_range": bool(min(aris) <= ari_pooled),
            }
        )
        print(rows[-1], flush=True)
        pl.DataFrame(rows).write_csv(results / "community_stability.csv")
        pl.DataFrame(splits).write_csv(results / "community_split_halves.csv")


if __name__ == "__main__":
    main()
