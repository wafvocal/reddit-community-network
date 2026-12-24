"""Test whether the bot-name rule changes the pooled backbone.

    python scripts/sensitivity_bots.py

The ``botname`` rule is imprecise by account
(results/bot_precision.csv), so this script puts those accounts back
into the pooled network and refits the BiCM. Their memberships are
added to the saved pooled counts, which avoids rebuilding the
interaction table. The same pass counts users in the 500 subreddits
before any bot is removed.

Writes ``results/bot_sensitivity.csv`` (one row per network: users,
kept edges, overlap with the main backbone) and adds the user count
before bot removal to ``results/flow.csv``.
"""

from pathlib import Path

import numpy as np
import polars as pl
import scipy.sparse as sp

from redditnet import config
from redditnet.bicm import fit_bicm, validated_projection
from redditnet.bots import flag_bots
from redditnet.load import aggregate_month, read_universe

ROOT = Path(__file__).resolve().parent.parent


def add_users(data, pairs, n_subs):
    """Return pooled counts with extra users' memberships added.

    Parameters
    ----------
    data : mapping
        Saved pooled network with ``cooc``, ``sub_degree`` and
        ``user_degree_hist``.
    pairs : polars.DataFrame
        Unique ``author`` and ``sub_id`` rows for the extra users.
    n_subs : int
        Number of subreddits.

    Returns
    -------
    dict
        The three arrays, updated.
    """
    codes = pairs["author"].cast(pl.Categorical).to_physical().to_numpy()
    cols = pairs["sub_id"].to_numpy()
    extra = sp.csr_matrix(
        (np.ones(len(codes), dtype=np.int32), (codes, cols)),
        shape=(int(codes.max()) + 1, n_subs),
    )
    user_deg = np.asarray(extra.sum(axis=1)).ravel()
    return {
        "cooc": data["cooc"] + (extra.T @ extra).toarray(),
        "sub_degree": data["sub_degree"]
        + np.asarray(extra.sum(axis=0)).ravel(),
        "user_degree_hist": data["user_degree_hist"]
        + np.bincount(user_deg, minlength=n_subs + 1),
    }


def summarise(label, users, fit, edges, main_keep):
    """Return one summary row comparing a backbone with the main one."""
    keep = edges["keep"].to_numpy()
    both = int((keep & main_keep).sum())
    return {
        "network": label,
        "users": users,
        "max_rel_degree_error": fit["max_rel_error"],
        "kept_edges": int(keep.sum()),
        "edges_in_both": both,
        "jaccard_with_main": round(both / int((keep | main_keep).sum()), 4),
    }


def main():
    """Run the sensitivity test and write the tables."""
    cfg = config.load()
    raw = ROOT / cfg["paths"]["raw"] / "route_a"
    processed = ROOT / cfg["paths"]["processed"]
    results = ROOT / cfg["paths"]["results"]
    n_subs = cfg["universe"]["size"]
    q = cfg["network"]["bh_q"]
    universe = read_universe(ROOT / "data" / "reference" / "universe_v0.csv")

    # Names stay in memory: only counts and the sensitivity table
    # are written.
    authors, botname = [], []
    for month in cfg["study"]["months"]:
        frame = aggregate_month(
            raw, month, cfg["users"]["excluded_authors"]
        ).join(universe, on="subreddit", how="inner")
        authors.append(frame.select("author").unique())
        flags = flag_bots(
            frame.select("author").unique(),
            known=cfg["users"]["known_bots"],
        ).filter(pl.col("bot_rule") == "botname")
        botname.append(
            frame.join(flags, on="author").select("author", "sub_id")
        )
        print(f"{month}: done", flush=True)
    users_before = pl.concat(authors).unique().height
    pairs = pl.concat(botname).unique()

    data = np.load(processed / "network_pooled.npz")
    main_edges = pl.read_parquet(processed / "bicm_pooled.parquet")
    main_keep = main_edges["keep"].to_numpy()
    main_users = int(data["user_degree_hist"].sum())
    main_fit = fit_bicm(data["user_degree_hist"], data["sub_degree"])

    kept = add_users(data, pairs, n_subs)
    fit = fit_bicm(kept["user_degree_hist"], kept["sub_degree"])
    edges = pl.DataFrame(validated_projection(kept["cooc"], fit, q=q))
    rows = [
        summarise("main", main_users, main_fit, main_edges, main_keep),
        summarise(
            "with botname accounts",
            int(kept["user_degree_hist"].sum()),
            fit,
            edges,
            main_keep,
        ),
    ]
    table = pl.DataFrame(rows).with_columns(
        pl.lit(pairs["author"].n_unique()).alias("botname_accounts_added")
    )
    table.write_csv(results / "bot_sensitivity.csv")
    print(table)

    flow = pl.read_csv(results / "flow.csv")
    flow = flow.with_columns(
        pl.when(pl.col("step") == "excluding [deleted] and AutoModerator")
        .then(users_before)
        .otherwise(pl.col("users"))
        .alias("users")
    )
    flow.write_csv(results / "flow.csv")
    print(flow)


if __name__ == "__main__":
    main()
