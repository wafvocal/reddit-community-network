"""Find communities and roles on the BiCM backbone (RQ1, RQ4).

    python scripts/build_communities.py

Steps:

1. Pooled backbone: Leiden consensus at three resolutions, each with
   20 seeds, and modularity against 20 weight-shuffled and 20 rewired
   graphs.
2. Roles: participation coefficient and within-community z at the
   primary resolution.
3. Stability: each month's consensus against the pooled one (ARI),
   next to the ARI between two random halves of that month's users,
   which is the floor of agreement the data allow.

Writes ``results/communities.csv`` (one row per subreddit),
``results/community_summary.csv`` and
``results/community_stability.csv``.
"""

from pathlib import Path

import numpy as np
import polars as pl
from sklearn.metrics import adjusted_rand_score

from redditnet import communities as cm
from redditnet import config
from redditnet.backbones import bicm
from redditnet.load import read_universe
from redditnet.network import cooccurrence, degrees, incidence

ROOT = Path(__file__).resolve().parent.parent
N_NULL = 20


def network_counts(inter, n_users, n_subs, months):
    """Return shared users, subreddit degrees and degree histogram."""
    matrix = incidence(inter, n_users, n_subs, months)
    user_deg, sub_deg = degrees(matrix)
    user_deg = user_deg[user_deg > 0]
    hist = np.bincount(user_deg, minlength=n_subs + 1)
    return cooccurrence(matrix), sub_deg, hist


def null_z(weights, q, resolution, rng):
    """Return modularity z-scores against the two null models."""
    out = {}
    for name, make in (
        ("shuffled", cm.shuffled_weights),
        ("rewired", cm.rewired),
    ):
        values = []
        for s in range(N_NULL):
            null = make(weights, rng)
            labels = cm.leiden(null, resolution, seed=s)
            values.append(cm.modularity(null, labels, resolution))
        values = np.array(values)
        out[f"q_{name}_mean"] = round(float(values.mean()), 4)
        # Leiden can put every null graph in one community, so every
        # null scores 1 - resolution and the spread is zero. A z-score
        # is then undefined; the null is reported as degenerate. Even
        # one collapsed run makes the spread meaningless, so z is left
        # out.
        sd = values.std(ddof=1)
        collapsed = np.isclose(values, 1 - resolution).any()
        out[f"z_vs_{name}"] = (
            round(float((q - values.mean()) / sd), 1)
            if sd > 1e-9 and not collapsed
            else None
        )
        out[f"null_{name}_one_community"] = int(
            np.isclose(values, 1 - resolution).sum()
        )
    return out


def main():
    """Run every step and write the tables."""
    cfg = config.load()
    lc = cfg["network"]["leiden"]
    seeds = lc["seeds"]
    q_bh = cfg["network"]["bh_q"]
    rng = np.random.default_rng(cfg["study"]["seed"])
    processed = ROOT / cfg["paths"]["processed"]
    results = ROOT / cfg["paths"]["results"]
    universe = read_universe(ROOT / "data" / "reference" / "universe_v0.csv")

    weights = np.load(processed / "backbones_pooled.npz")["bicm"]
    table = universe.sort("sub_id")
    summary = []
    for res in [lc["resolution"], *lc["resolution_sensitivity"]]:
        labels, runs = cm.consensus(weights, res, seeds)
        q = cm.modularity(weights, labels, res)
        aris = [
            adjusted_rand_score(runs[a], runs[b])
            for a in range(seeds)
            for b in range(a + 1, seeds)
        ]
        summary.append(
            {
                "resolution": res,
                "communities": int(labels.max() + 1),
                "largest_share": round(np.bincount(labels).max() / 500, 3),
                "modularity": round(q, 4),
                "seed_ari_min": round(min(aris), 3),
                "seed_ari_mean": round(float(np.mean(aris)), 3),
                **null_z(weights, q, res, rng),
            }
        )
        print(summary[-1], flush=True)
        table = table.with_columns(
            pl.Series(f"community_r{res}", labels, dtype=pl.Int32)
        )
        if res == lc["resolution"]:
            pooled = labels
            participation, z = cm.roles(weights, labels)
    table = table.with_columns(
        pl.Series("participation", participation.round(4)),
        pl.Series("within_z", z.round(3)),
        pl.Series("strength", weights.sum(axis=1).round(2)),
    )
    table.write_csv(results / "communities.csv")
    pl.DataFrame(summary).write_csv(results / "community_summary.csv")

    # Stability over months, against a split-half floor.
    inter = pl.read_parquet(
        ROOT / cfg["paths"]["interim"] / "interactions.parquet"
    )
    n_users = int(inter["user_id"].max()) + 1
    n_subs = cfg["universe"]["size"]
    # A random half of users, fixed by seed (ids follow hashes).
    half = rng.random(n_users) < 0.5
    rows = []
    for month in cfg["study"]["months"]:
        frame = inter.filter(pl.col("month") == month)
        w_month = bicm(*network_counts(frame, n_users, n_subs, [month]), q_bh)
        lab_month, _ = cm.consensus(w_month, lc["resolution"], seeds)
        halves = []
        for side in (True, False):
            part = frame.filter(
                pl.Series(half[frame["user_id"].to_numpy()]) == side
            )
            w_half = bicm(
                *network_counts(part, n_users, n_subs, [month]), q_bh
            )
            halves.append(cm.consensus(w_half, lc["resolution"], seeds)[0])
        rows.append(
            {
                "month": month,
                "communities": int(lab_month.max() + 1),
                "ari_with_pooled": round(
                    adjusted_rand_score(pooled, lab_month), 3
                ),
                "ari_split_half": round(adjusted_rand_score(*halves), 3),
            }
        )
        print(rows[-1], flush=True)
    stability = pl.DataFrame(rows).with_columns(
        (pl.col("ari_with_pooled") >= pl.col("ari_split_half")).alias(
            "within_floor"
        )
    )
    stability.write_csv(results / "community_stability.csv")
    print(stability)


if __name__ == "__main__":
    main()
