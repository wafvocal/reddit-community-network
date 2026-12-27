"""Fit the BiCM and validate the pooled and monthly projections.

    python scripts/build_backbone.py

Writes ``data/processed/bicm_<label>.parquet`` with every subreddit
pair's observed and expected shared users, log p-value, BH decision
and log-lift. Three tables go to ``results/``:

- ``backbone_summary.csv``: fit error, kept edges, density and lift;
- ``bicm_exact_check.csv``: approximate against near-exact p-values
  (each binomial truncated at 14 standard deviations) for the 200
  pooled pairs nearest the BH cut-off;
- ``bicm_nemtropy_check.csv``: agreement with NEMtropy on a random
  subsample of 50,000 users.
"""

from pathlib import Path

import numpy as np
import polars as pl
from scipy import signal, stats

from redditnet import config
from redditnet.bicm import fit_bicm, validated_projection
from redditnet.network import incidence

ROOT = Path(__file__).resolve().parent.parent


def exact_log_tail(fit, i, j, v, width=14):
    """Return log P(V_ij >= v) by convolving binomials per class."""
    q = fit["p"][:, i] * fit["p"][:, j]
    pmf, offset = np.array([1.0]), 0
    for n, qk in zip(fit["n"].astype(int), q, strict=True):
        mean, sd = n * qk, np.sqrt(n * qk * (1 - qk))
        lo = max(0, int(mean - width * sd) - 2)
        hi = min(n, int(mean + width * sd) + 3)
        part = stats.binom.pmf(np.arange(lo, hi + 1), n, qk)
        pmf = signal.fftconvolve(pmf, part)
        pmf = np.clip(pmf, 0, None)
        offset += lo
    tail = pmf[max(0, v - offset) :].sum() / pmf.sum()
    return float(np.log(tail)) if tail > 0 else -np.inf


def nemtropy_check(inter, n_subs, seed, size=50_000):
    """Compare the grouped fit with NEMtropy on a user subsample."""
    import NEMtropy

    rng = np.random.default_rng(seed)
    users = inter["user_id"].unique().to_numpy()
    pick = np.sort(rng.choice(users, size=size, replace=False))
    sub = inter.filter(pl.col("user_id").is_in(pick.tolist()))
    remap = {int(u): k for k, u in enumerate(pick)}
    sub = sub.with_columns(
        pl.col("user_id").replace_strict(remap, return_dtype=pl.UInt32)
    )
    biadjacency = incidence(sub, size, n_subs).toarray()
    degree = biadjacency.sum(axis=1)
    biadjacency = biadjacency[(degree > 0) & (degree < n_subs)]
    biadjacency = biadjacency[:, biadjacency.sum(axis=0) > 0]
    hist = np.bincount(
        biadjacency.sum(axis=1), minlength=biadjacency.shape[1] + 1
    )
    fit = fit_bicm(hist, biadjacency.sum(axis=0))
    index = {int(k): r for r, k in enumerate(fit["k"])}
    ours = fit["p"][[index[int(k)] for k in biadjacency.sum(axis=1)]]
    model = NEMtropy.BipartiteGraph(biadjacency=biadjacency)
    model.solve_tool(
        # Fixed point needs no linear solve, so it avoids the singular
        # Jacobian that Newton meets under newer numpy builds.
        method="fixed-point",
        initial_guess="degrees",
        tol=1e-14,
        eps=1e-14,
        max_steps=5000,
        print_error=False,
    )
    theirs = np.asarray(model.get_bicm_matrix())
    return {
        "users": biadjacency.shape[0],
        "subreddits": biadjacency.shape[1],
        "max_abs_difference": float(np.abs(ours - theirs).max()),
        "ours_max_rel_degree_error": fit["max_rel_error"],
    }


def main():
    """Fit, validate and check every network."""
    cfg = config.load()
    net = cfg["network"]
    processed = ROOT / cfg["paths"]["processed"]
    results = ROOT / cfg["paths"]["results"]
    labels = ["pooled", *cfg["study"]["months"]]
    summary = []
    for label in labels:
        data = np.load(processed / f"network_{label}.npz")
        fit = fit_bicm(data["user_degree_hist"], data["sub_degree"])
        res = validated_projection(data["cooc"], fit, q=net["bh_q"])
        edges = pl.DataFrame(res)
        edges.write_parquet(processed / f"bicm_{label}.parquet")
        kept = edges.filter("keep")
        summary.append(
            {
                "network": label,
                "max_rel_degree_error": fit["max_rel_error"],
                "converged": fit["converged"],
                "iterations": fit["iterations"],
                "pairs": edges.height,
                "normal_tail_pairs": int(edges["normal_tail"].sum()),
                "normal_tail_kept": int(kept["normal_tail"].sum()),
                "kept_edges": kept.height,
                "density": round(kept.height / edges.height, 4),
                "median_log_lift_kept": round(kept["log_lift"].median(), 3),
                "median_lift_kept": round(
                    float(np.exp(kept["log_lift"].median())), 3
                ),
                "kept_at_q_0_01": int(
                    validated_projection(data["cooc"], fit, q=0.01)[
                        "keep"
                    ].sum()
                ),
            }
        )
        print(summary[-1], flush=True)
        if label == "pooled":
            pooled_fit, pooled_edges = fit, edges
    pl.DataFrame(summary).write_csv(results / "backbone_summary.csv")

    # Exact check near the BH cut-off of the pooled network.
    m = pooled_edges.height
    order = pooled_edges.with_row_index("row").sort("log_p")
    ranks = np.arange(1, m + 1)
    threshold = np.log(net["bh_q"] * ranks / m)
    cut = int(np.nonzero(order["log_p"].to_numpy() <= threshold)[0].max())
    near = order.slice(max(0, cut - 100), 200)
    rows = []
    for r in near.iter_rows(named=True):
        exact = exact_log_tail(pooled_fit, r["i"], r["j"], int(r["observed"]))
        rows.append(
            {
                "i": r["i"],
                "j": r["j"],
                "log_p_approx": r["log_p"],
                "log_p_exact": exact,
                "kept": r["keep"],
            }
        )
    check = pl.DataFrame(rows).with_columns(
        (pl.col("log_p_approx") - pl.col("log_p_exact"))
        .abs()
        .alias("abs_log_difference")
    )
    check.write_csv(results / "bicm_exact_check.csv")
    print(
        "exact check: max |log p difference| =",
        round(check["abs_log_difference"].max(), 4),
    )

    inter = pl.read_parquet(
        ROOT / cfg["paths"]["interim"] / "interactions.parquet"
    )
    nem = nemtropy_check(inter, cfg["universe"]["size"], cfg["study"]["seed"])
    pl.DataFrame([nem]).write_csv(results / "bicm_nemtropy_check.csv")
    print("NEMtropy check:", nem)


if __name__ == "__main__":
    main()
