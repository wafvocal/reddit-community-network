"""Run the network sensitivity checks registered in the plan.

    python scripts/sensitivity.py

Each check changes one primary choice and compares the result with the
main analysis:

1. ``comments_only``: incidence from comments only.
2. ``no_top_2pct``: the 2% most active users removed.
3. ``q_0.01``: Benjamini-Hochberg at q = 0.01.
4. ``unweighted``: communities on the unweighted backbone.
5. ``roles_across_backbones``: participation coefficient of each
   backbone, on the main partition, ranked against BiCM's.

Writes ``results/sensitivity_network.csv`` (checks 1 to 4) and
``results/sensitivity_roles.csv`` (check 5).
"""

from pathlib import Path

import numpy as np
import polars as pl
from scipy import stats
from sklearn.metrics import adjusted_rand_score

from redditnet import communities as cm
from redditnet import config
from redditnet.backbones import METHODS, bicm
from redditnet.network import cooccurrence, degrees, incidence

ROOT = Path(__file__).resolve().parent.parent


def counts(inter, n_users, n_subs):
    """Return the inputs of the BiCM for one interaction table."""
    matrix = incidence(inter, n_users, n_subs)
    user_deg, sub_deg = degrees(matrix)
    hist = np.bincount(user_deg[user_deg > 0], minlength=n_subs + 1)
    return cooccurrence(matrix), sub_deg, hist


def compare(name, weights, main_weights, main_labels, leiden):
    """Return one row comparing a variant backbone with the main one."""
    upper = np.triu_indices(weights.shape[0], k=1)
    kept, main = weights[upper] > 0, main_weights[upper] > 0
    labels, _ = cm.consensus(weights, leiden["resolution"], leiden["seeds"])
    return {
        "check": name,
        "edges": int(kept.sum()),
        "edges_main": int(main.sum()),
        "jaccard_with_main": round(
            (kept & main).sum() / (kept | main).sum(), 4
        ),
        "communities": int(labels.max() + 1),
        "ari_with_main": round(adjusted_rand_score(main_labels, labels), 3),
    }


def main():
    """Run every check and write the tables."""
    cfg = config.load()
    leiden = cfg["network"]["leiden"]
    q = cfg["network"]["bh_q"]
    processed = ROOT / cfg["paths"]["processed"]
    results = ROOT / cfg["paths"]["results"]
    n_subs = cfg["universe"]["size"]
    backbones = np.load(processed / "backbones_pooled.npz")
    main_weights = backbones["bicm"]
    main_labels = (
        pl.read_csv(results / "communities.csv")
        .sort("sub_id")["community_r1.0"]
        .to_numpy()
    )

    inter = pl.read_parquet(
        ROOT / cfg["paths"]["interim"] / "interactions.parquet"
    )
    n_users = int(inter["user_id"].max()) + 1
    rows = []

    comments = inter.filter(pl.col("n_comments") > 0)
    w = bicm(*counts(comments, n_users, n_subs), q)
    rows.append(compare("comments_only", w, main_weights, main_labels, leiden))
    print(rows[-1], flush=True)
    del comments

    activity = inter.group_by("user_id").agg(
        (pl.col("n_comments") + pl.col("n_posts")).sum().alias("a")
    )
    cut = activity["a"].quantile(0.98)
    keep = activity.filter(pl.col("a") <= cut)["user_id"]
    trimmed = inter.filter(pl.col("user_id").is_in(keep.implode()))
    w = bicm(*counts(trimmed, n_users, n_subs), q)
    rows.append(compare("no_top_2pct", w, main_weights, main_labels, leiden))
    rows[-1]["note"] = f"users with more than {cut:.0f} actions removed"
    print(rows[-1], flush=True)
    del trimmed, inter

    data = np.load(processed / "network_pooled.npz")
    w = bicm(data["cooc"], data["sub_degree"], data["user_degree_hist"], 0.01)
    rows.append(compare("q_0.01", w, main_weights, main_labels, leiden))
    print(rows[-1], flush=True)

    binary = (main_weights > 0).astype(float)
    rows.append(
        compare("unweighted", binary, main_weights, main_labels, leiden)
    )
    print(rows[-1], flush=True)
    pl.DataFrame(rows, strict=False).write_csv(
        results / "sensitivity_network.csv"
    )

    # Roles of each backbone on the main partition.
    p_main, _ = cm.roles(main_weights, main_labels)
    role_rows = []
    for name in METHODS:
        p, _ = cm.roles(backbones[name], main_labels)
        rho = stats.spearmanr(p_main, p).statistic
        role_rows.append(
            {"backbone": name, "spearman_with_bicm": round(float(rho), 3)}
        )
    pl.DataFrame(role_rows).write_csv(results / "sensitivity_roles.csv")
    print(role_rows, flush=True)


if __name__ == "__main__":
    main()
