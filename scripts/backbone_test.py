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

import argparse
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


def merge(path, rows, origins):
    """Write rows, keeping rows of origins not rerun in this call."""
    new = pl.DataFrame(rows)
    if path.exists():
        old = pl.read_csv(path).filter(~pl.col("origin").is_in(origins))
        new = pl.concat([old, new], how="diagonal_relaxed")
    new.sort("origin").write_csv(path)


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
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--origin",
        action="append",
        help="run only these origin months; rows for others are kept",
    )
    parser.add_argument(
        "--min-actions",
        type=int,
        default=1,
        help="count a join only with at least this many actions in t + 1",
    )
    args = parser.parse_args()
    # The sensitivity run with stricter joins writes its own tables.
    suffix = "" if args.min_actions == 1 else f"_min{args.min_actions}"
    origins = args.origin or bt["origins"]
    inter = pl.read_parquet(
        ROOT / cfg["paths"]["interim"] / "interactions.parquet",
        columns=["user_id", "sub_id", "month", "n_comments", "n_posts"],
    )
    n_users = int(inter["user_id"].max()) + 1
    n_subs = cfg["universe"]["size"]

    rows, pair_rows = [], []
    results = ROOT / cfg["paths"]["results"]
    for origin in origins:
        # Streams depend on the origin only, so one origin can be rerun
        # alone, and the user sample does not depend on the bootstrap.
        key = bt["origins"].index(origin)
        sample_rng, boot_rng = (
            np.random.default_rng(s)
            for s in np.random.SeedSequence(
                cfg["study"]["seed"], spawn_key=(key,)
            ).spawn(2)
        )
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
            inter, n_users, n_subs, origin, months, args.min_actions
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
        metrics = {name: ([], [], []) for name in ALL}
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
                for store, value in zip(
                    metrics[name],
                    user_metrics(scores, candidates, positives),
                    strict=True,
                ):
                    store.append(value)
        for name in ALL:
            auc, recall, ndcg = (np.concatenate(m) for m in metrics[name])
            metrics[name] = (auc, recall, ndcg)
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
                    "ndcg_at_10": round(float(ndcg.mean()), 4),
                }
            )
            print(rows[-1], flush=True)
        for metric, index in (
            ("auc", 0),
            ("recall_at_10", 1),
            ("ndcg_at_10", 2),
        ):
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
        merge(results / f"backbone_test{suffix}.csv", rows, origins)
        merge(results / f"backbone_test_pairs{suffix}.csv", pair_rows, origins)


if __name__ == "__main__":
    main()
