"""Test which backbone best predicts next-month joins (RQ2).

    python scripts/backbone_test.py

For each origin month t (February to May), every backbone is built
from January to t. A user's score for a candidate subreddit is the
summed edge weight from the subreddits the user was active in at t.
The scores are compared with the joins in t + 1 by AUC and recall at
10 for a sample of users, with paired bootstrap intervals and a Holm
correction over the ten pairs of methods. A popularity baseline, which
scores each candidate by its active users at t, is compared with each
method as a separate family of five pairs.

Writes ``results/backbone_test.csv`` (one row per origin and method)
and ``results/backbone_test_pairs.csv`` (one row per origin and pair).
"""

from itertools import combinations
from pathlib import Path

import numpy as np
import polars as pl

from redditnet import config
from redditnet.backbones import METHODS, build_all
from redditnet.evaluate import (
    holm,
    next_month,
    origin_sets,
    paired_bootstrap,
    user_metrics,
)
from redditnet.network import cooccurrence, degrees, incidence

ROOT = Path(__file__).resolve().parent.parent
CHUNK = 20_000
ALL = (*METHODS, "popularity")
FAMILIES = {
    "planned": list(combinations(METHODS, 2)),
    "popularity": [(m, "popularity") for m in METHODS],
}


def history_backbones(inter, n_users, n_subs, months, q, alpha):
    """Return every backbone built from the given months."""
    matrix = incidence(inter, n_users, n_subs, months)
    user_deg, sub_deg = degrees(matrix)
    hist = np.bincount(user_deg[user_deg > 0], minlength=n_subs + 1)
    return build_all(cooccurrence(matrix), sub_deg, hist, q=q, alpha=alpha)


def main():
    """Run the test for every origin and write the tables."""
    cfg = config.load()
    bt = cfg["backbone_test"]
    months = cfg["study"]["months"]
    # Separate streams: the user sample does not depend on how many
    # bootstrap draws come before it.
    sample_rng, boot_rng = (
        np.random.default_rng(s)
        for s in np.random.SeedSequence(cfg["study"]["seed"]).spawn(2)
    )
    inter = pl.read_parquet(
        ROOT / cfg["paths"]["interim"] / "interactions.parquet",
        columns=["user_id", "sub_id", "month"],
    )
    n_users = int(inter["user_id"].max()) + 1
    n_subs = cfg["universe"]["size"]

    rows, pair_rows = [], []
    for origin in bt["origins"]:
        seen = months[: months.index(origin) + 1]
        weights = history_backbones(
            inter,
            n_users,
            n_subs,
            seen,
            cfg["network"]["bh_q"],
            bt["disparity_alpha"],
        )
        history, current, joins = origin_sets(
            inter, n_users, n_subs, origin, months
        )
        n_joins = np.asarray(joins.sum(axis=1)).ravel()
        n_cand = n_subs - np.asarray(history.sum(axis=1)).ravel()
        active = np.asarray(current.sum(axis=1)).ravel() > 0
        eligible = np.nonzero(active & (n_joins > 0) & (n_joins < n_cand))[0]
        users = np.sort(
            sample_rng.choice(
                eligible,
                size=min(bt["users_per_origin"], eligible.size),
                replace=False,
            )
        )
        # Popularity baseline (not in the plan; see the deviations log):
        # every candidate scores its number of active users at t.
        popularity = np.asarray(current.sum(axis=0)).ravel().astype(float)
        metrics = {name: ([], []) for name in ALL}
        # Chunks of users keep the dense score matrices small.
        for start in range(0, users.size, CHUNK):
            part = users[start : start + CHUNK]
            x = current[part].astype(float)
            candidates = ~history[part].toarray()
            positives = joins[part].toarray()
            for name in ALL:
                if name == "popularity":
                    scores = np.broadcast_to(popularity, (part.size, n_subs))
                else:
                    scores = np.asarray(x @ weights[name])
                auc, recall = user_metrics(scores, candidates, positives)
                metrics[name][0].append(auc)
                metrics[name][1].append(recall)
        for name in ALL:
            auc = np.concatenate(metrics[name][0])
            recall = np.concatenate(metrics[name][1])
            metrics[name] = (auc, recall)
            rows.append(
                {
                    "origin": origin,
                    "target": next_month(origin, months),
                    "method": name,
                    "eligible_users": int(eligible.size),
                    "users": int(users.size),
                    "edges": (
                        int((weights[name] > 0).sum() // 2)
                        if name in weights
                        else None
                    ),
                    "auc": round(float(auc.mean()), 4),
                    "recall_at_10": round(float(recall.mean()), 4),
                }
            )
            print(rows[-1], flush=True)
        for metric, index in (("auc", 0), ("recall_at_10", 1)):
            for family, family_pairs in FAMILIES.items():
                pairs = []
                for a, b in family_pairs:
                    diff = metrics[a][index] - metrics[b][index]
                    mean, low, high, p = paired_bootstrap(
                        diff, bt["bootstrap"], boot_rng
                    )
                    pairs.append(
                        {
                            "origin": origin,
                            "metric": metric,
                            "family": family,
                            "method_a": a,
                            "method_b": b,
                            "difference": round(mean, 5),
                            "ci_low": round(low, 5),
                            "ci_high": round(high, 5),
                            "p": p,
                        }
                    )
                # Holm within each family, so the planned family of ten
                # pairs is corrected exactly as registered.
                adjusted = holm([r["p"] for r in pairs])
                for r, p_holm in zip(pairs, adjusted, strict=True):
                    r["p_holm"] = float(p_holm)
                pair_rows.extend(pairs)
        # Save after each origin so a failure keeps finished months.
        results = ROOT / cfg["paths"]["results"]
        pl.DataFrame(rows).write_csv(results / "backbone_test.csv")
        pl.DataFrame(pair_rows).write_csv(results / "backbone_test_pairs.csv")

    results = ROOT / cfg["paths"]["results"]
    pl.DataFrame(rows).write_csv(results / "backbone_test.csv")
    pl.DataFrame(pair_rows).write_csv(results / "backbone_test_pairs.csv")


if __name__ == "__main__":
    main()
