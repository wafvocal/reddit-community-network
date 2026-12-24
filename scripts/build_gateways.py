"""Find gateway subreddits and test whether bridges are gateways.

    python scripts/build_gateways.py

RQ3: for each origin month, a Poisson test of every move A to B under
two nulls, the registered size null and the activity null
(:mod:`redditnet.gateways`). RQ4: the Spearman correlation between a
subreddit's participation coefficient and its gateway score, with a
bootstrap interval over subreddits.

Writes ``data/processed/gateways.parquet`` (every gateway edge),
``results/gateways_top.csv`` (the 500 activity-null gateways with the
most movers among those found in every origin month),
``results/gateway_summary.csv`` (per origin) and
``results/roles_gateways.csv`` (the RQ4 test). Gateway scores are
added to ``results/communities.csv``.
"""

from pathlib import Path

import numpy as np
import polars as pl
from scipy import stats

from redditnet import config
from redditnet.evaluate import next_month, origin_sets
from redditnet.gateways import gateway_score, gateway_test

ROOT = Path(__file__).resolve().parent.parent
# "size" is the registered null; "activity" is the logged deviation.
NULLS = (
    ("size", "poisson"),
    ("activity", "poisson"),
    ("size", "hypergeometric"),  # registered sensitivity check
)


def top_edges(edges, n=500):
    """Return the activity-null gateways found in every origin month."""
    origins = edges["origin"].n_unique()
    return (
        edges.filter(pl.col("null") == "activity")
        .group_by("from", "to")
        .agg(
            pl.len().alias("origins"),
            pl.col("movers").sum(),
            pl.col("expected").sum().round(1),
        )
        .with_columns(
            (pl.col("movers") / pl.col("expected")).round(3).alias("lift")
        )
        .filter(pl.col("origins") == origins)
        .sort("movers", descending=True)
        .head(n)
    )


def spearman_interval(x, y, reps, rng):
    """Return Spearman's rho and a bootstrap 95% interval."""
    rho = stats.spearmanr(x, y).statistic
    n = len(x)
    draws = []
    for _ in range(reps):
        idx = rng.integers(0, n, n)
        draws.append(stats.spearmanr(x[idx], y[idx]).statistic)
    low, high = np.nanpercentile(draws, [2.5, 97.5])
    return float(rho), float(low), float(high)


def main():
    """Run the gateway test for every origin and the RQ4 test."""
    cfg = config.load()
    gw = cfg["gateways"]
    months = cfg["study"]["months"]
    rng = np.random.default_rng(cfg["study"]["seed"])
    results = ROOT / cfg["paths"]["results"]
    inter = pl.read_parquet(
        ROOT / cfg["paths"]["interim"] / "interactions.parquet",
        columns=["user_id", "sub_id", "month"],
    )
    n_users = int(inter["user_id"].max()) + 1
    n_subs = cfg["universe"]["size"]
    table = pl.read_csv(results / "communities.csv")
    names = table["subreddit"].to_numpy()

    edges, summary, roles = [], [], []
    labels = table["community_r1.0"].to_numpy()
    participation = table["participation"].to_numpy()
    for null, test in NULLS:
        label = null if test == "poisson" else f"{null}_{test}"
        any_gateway = np.zeros((n_subs, n_subs), dtype=bool)
        for origin in cfg["backbone_test"]["origins"]:
            _, current, joins = origin_sets(
                inter, n_users, n_subs, origin, months
            )
            res = gateway_test(
                current,
                joins,
                gw["bh_q"],
                gw["min_movers"],
                null=null,
                test=test,
            )
            gate = res["gateway"]
            any_gateway |= gate
            a, b = np.nonzero(gate)
            obs, exp = res["observed"][a, b], res["expected"][a, b]
            edges.append(
                pl.DataFrame(
                    {
                        "null": label,
                        "origin": origin,
                        "target": next_month(origin, months),
                        "from": names[a],
                        "to": names[b],
                        "movers": obs.astype(int),
                        "expected": exp.round(2),
                        "lift": (obs / exp).round(3),
                        "log_p": res["log_p"][a, b],
                    }
                )
            )
            tested = (~np.eye(n_subs, dtype=bool)) & (res["expected"] > 0)
            summary.append(
                {
                    "null": label,
                    "origin": origin,
                    "pairs_tested": int(tested.sum()),
                    "gateways": int(gate.sum()),
                    "share_of_pairs": round(gate.sum() / tested.sum(), 4),
                    "movers_on_gateways": int(res["observed"][gate].sum()),
                    "all_moves": int(res["observed"][tested].sum()),
                }
            )
            print(summary[-1], flush=True)

        # RQ4 on the pooled partition at the primary resolution.
        score = gateway_score(any_gateway, labels)
        column = (
            "gateway_score" if label == "size" else f"gateway_score_{label}"
        )
        table = table.with_columns(pl.Series(column, score))
        rho, low, high = spearman_interval(
            participation, score.astype(float), 1000, rng
        )
        roles.append(
            {
                "null": label,
                "test": "participation vs gateway score",
                "subreddits": n_subs,
                "spearman_rho": round(rho, 3),
                "ci_low": round(low, 3),
                "ci_high": round(high, 3),
                "excludes_zero": bool(low > 0 or high < 0),
            }
        )
        print(roles[-1], flush=True)
    edges = pl.concat(edges)
    # The full list is large; it stays out of git.
    edges.write_parquet(ROOT / cfg["paths"]["processed"] / "gateways.parquet")
    top_edges(edges).write_csv(results / "gateways_top.csv")
    pl.DataFrame(summary).write_csv(results / "gateway_summary.csv")
    pl.DataFrame(roles).write_csv(results / "roles_gateways.csv")
    table.write_csv(results / "communities.csv")


if __name__ == "__main__":
    main()
