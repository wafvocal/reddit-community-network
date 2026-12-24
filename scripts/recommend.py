"""Tune, re-rank and test the subreddit recommenders (RQ5).

Tuning: models fitted on January to April, scored on May joins. Each
tuned model gets six settings; the best by mean NDCG@10 is kept. The
re-ranking lambda is the largest whose May NDCG@10 stays within the
configured tolerance of lambda = 0, for the model with the best May
NDCG@10.

Test: every model refitted with its chosen setting on January to May
and scored once on June joins. The backbone, partition and gateways
used by the re-ranker are rebuilt from the same training months.

Both stages score a random sample of eligible users (see the analysis
plan's deviations log). Writes ``results/recommender_tuning.csv``,
``recommender_lambda.csv``, ``recommender_test.csv`` and
``recommender_pairs.csv``.
"""

from pathlib import Path

import numpy as np
import polars as pl

from redditnet import config
from redditnet import recommenders as rec
from redditnet.evaluate import holm, paired_bootstrap, user_metrics

ROOT = Path(__file__).resolve().parent.parent
CHUNK = 20_000
POOL = 50


def evaluate(model, train, joins, users, k, rerank=None):
    """Return per-user metrics of one model for ``users``.

    ``rerank`` is ``(structure, lam)`` to apply gateway MMR.
    """
    frames = []
    for start in range(0, users.size, CHUNK):
        part = users[start : start + CHUNK]
        rows = train[part]
        candidates = rows.toarray() == 0  # unused in training
        positives = joins[part].toarray()
        scores = rec.score(model, rows)
        auc, _, _ = user_metrics(scores, candidates, positives, k)
        masked = np.where(candidates, scores, -np.inf)
        if rerank is None:
            top = np.argsort(-masked, axis=1, kind="stable")[:, :k]
        else:
            st, lam = rerank
            top = rec.gateway_mmr(
                masked, rows, st["labels"], st["gateway"], lam, k, POOL
            )
        frames.append((top, positives, rows, auc))
    return frames


def summarise(frames, labels):
    """Return the per-user metric table from ``evaluate`` output."""
    tables = []
    for top, positives, rows, auc in frames:
        home = rec.home_community(rows, labels)
        t = rec.list_metrics(top, positives, home, labels)
        tables.append(t.with_columns(pl.Series("auc", auc)))
    return pl.concat(tables)


def run_stage(inter, n_users, n_subs, train_months, target, cfg, rng, best):
    """Fit, score and return per-user tables for one stage."""
    rc = cfg["recommender"]
    train, joins, eligible = rec.split(
        inter,
        n_users,
        n_subs,
        train_months,
        target,
        rc["min_train_subreddits"],
    )
    size = min(rc["users"], eligible.size)
    users = np.sort(rng.choice(eligible, size=size, replace=False))
    st = rec.structure(inter, n_users, n_subs, train_months, cfg)
    print(
        {
            "train": f"{train_months[0]}..{train_months[-1]}",
            "target": target,
            "eligible": int(eligible.size),
            "users": int(size),
            "communities": int(st["labels"].max()) + 1,
            "gateways": int(st["gateway"].sum()),
        },
        flush=True,
    )
    tables = {}
    for name, grid in rec.GRIDS.items():
        settings = grid if best is None else [best[name]]
        for params in settings:
            model = rec.fit(name, train, params)
            frames = evaluate(model, train, joins, users, rc["k"])
            tables[(name, str(params))] = (
                summarise(frames, st["labels"]),
                model,
                params,
            )
            print(
                name,
                params,
                round(tables[(name, str(params))][0]["ndcg"].mean(), 4),
                flush=True,
            )
    return train, joins, users, st, tables


def lambda_curve(model, train, joins, users, st, cfg):
    """Return the per-user tables of the re-ranker at every lambda."""
    rc = cfg["recommender"]
    out = {}
    for lam in rc["rerank"]["lambda_grid"]:
        frames = evaluate(model, train, joins, users, rc["k"], (st, lam))
        out[lam] = summarise(frames, st["labels"])
    return out


def main():
    """Tune on May, test on June, write the four result tables."""
    cfg = config.load()
    rc = cfg["recommender"]
    months = cfg["study"]["months"]
    results = ROOT / cfg["paths"]["results"]
    inter = pl.read_parquet(
        ROOT / cfg["paths"]["interim"] / "interactions.parquet",
        columns=["user_id", "sub_id", "month"],
    )
    n_users = int(inter["user_id"].max()) + 1
    n_subs = cfg["universe"]["size"]
    tune_rng, test_rng, boot_rng = (
        np.random.default_rng(s)
        for s in np.random.SeedSequence(
            cfg["study"]["seed"], spawn_key=(5,)
        ).spawn(3)
    )

    # Tuning on May.
    train_m = rc["train"]
    target = rc["validate"][0]
    train, joins, users, st, tables = run_stage(
        inter, n_users, n_subs, train_m, target, cfg, tune_rng, None
    )
    tuning = pl.DataFrame(
        [
            {
                "model": name,
                "params": key,
                "ndcg": t["ndcg"].mean(),
                "recall": t["recall"].mean(),
                "auc": t["auc"].mean(),
            }
            for (name, key), (t, _, _) in tables.items()
        ]
    )
    tuning.write_csv(results / "recommender_tuning.csv")
    best = {}
    for name in rec.GRIDS:
        rows = tuning.filter(pl.col("model") == name).sort(
            "ndcg", descending=True
        )
        key = rows["params"][0]
        best[name] = tables[(name, key)][2]
    lead = tuning.filter(
        pl.col("params").is_in([str(p) for p in best.values()])
    ).sort("ndcg", descending=True)["model"][0]
    lead_model = tables[(lead, str(best[lead]))][1]
    may = lambda_curve(lead_model, train, joins, users, st, cfg)
    base = may[0.0]["ndcg"].mean()
    tol = rc["rerank"]["rule_tolerance"]
    chosen = max(
        lam for lam, t in may.items() if t["ndcg"].mean() >= (1 - tol) * base
    )
    print({"rerank_model": lead, "lambda": chosen}, flush=True)
    del train, joins, tables

    # Test on June, once.
    train_m = rc["train"] + rc["validate"]
    target = rc["test"][0]
    assert months.index(target) == len(train_m)
    train, joins, users, st, tables = run_stage(
        inter, n_users, n_subs, train_m, target, cfg, test_rng, best
    )
    lead_model = tables[(lead, str(best[lead]))][1]
    june = lambda_curve(lead_model, train, joins, users, st, cfg)

    curve = []
    for stage, tabs in (("May", may), ("June", june)):
        for lam, t in tabs.items():
            curve.append(
                {
                    "stage": stage,
                    "model": lead,
                    "lambda": lam,
                    "chosen": lam == chosen,
                    "ndcg": t["ndcg"].mean(),
                    "recall": t["recall"].mean(),
                    "outside_share": t["outside_share"].mean(),
                    "outside_recall": t["outside_recall"].drop_nans().mean(),
                }
            )
    pl.DataFrame(curve).write_csv(results / "recommender_lambda.csv")

    per_user = {name: tables[(name, str(best[name]))][0] for name in best}
    per_user[f"{lead}_gateway_mmr"] = june[chosen]
    test_rows = []
    for name, t in per_user.items():
        test_rows.append(
            {
                "model": name,
                "params": str(best.get(name, {"lambda": chosen})),
                "users": t.height,
                "ndcg": t["ndcg"].mean(),
                "recall": t["recall"].mean(),
                # AUC scores the model's full ranking, which re-ranking
                # of the top 10 does not change, so it is left blank.
                "auc": t["auc"].mean() if name in best else None,
                "outside_share": t["outside_share"].mean(),
                "outside_recall": t["outside_recall"].drop_nans().mean(),
            }
        )
    pl.DataFrame(test_rows).write_csv(results / "recommender_test.csv")

    reps = rc["bootstrap"]
    pairs = []
    for name in ("item_knn", "ease", "rp3beta"):
        diff = per_user[name]["ndcg"] - per_user["popularity"]["ndcg"]
        mean, lo, hi, p = paired_bootstrap(diff.to_numpy(), reps, boot_rng)
        pairs.append(
            {
                "family": "vs_popularity",
                "a": name,
                "b": "popularity",
                "metric": "ndcg",
                "difference": mean,
                "ci_low": lo,
                "ci_high": hi,
                "p": p,
            }
        )
    rr, bs = per_user[f"{lead}_gateway_mmr"], per_user[lead]
    for metric in ("ndcg", "recall", "outside_share", "outside_recall"):
        diff = (rr[metric] - bs[metric]).to_numpy()
        diff = diff[~np.isnan(diff)]
        mean, lo, hi, p = paired_bootstrap(diff, reps, boot_rng)
        pairs.append(
            {
                "family": "rerank",
                "a": f"{lead}_gateway_mmr",
                "b": lead,
                "metric": metric,
                "difference": mean,
                "ci_low": lo,
                "ci_high": hi,
                "p": p,
            }
        )
    table = pl.DataFrame(pairs)
    adjusted = np.full(table.height, np.nan)
    for fam in ("vs_popularity", "rerank"):
        idx = np.nonzero((table["family"] == fam).to_numpy())[0]
        adjusted[idx] = holm(table["p"].to_numpy()[idx])
    table = table.with_columns(pl.Series("p_holm", adjusted))
    table.write_csv(results / "recommender_pairs.csv")
    print(pl.DataFrame(test_rows))
    print(table)


if __name__ == "__main__":
    main()
