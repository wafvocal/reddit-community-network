"""Train and explain the join model (RQ6).

    python scripts/join_model.py

1. Builds the feature table of each origin month
   (:mod:`redditnet.joinfeatures`) and caches it in
   ``data/processed/join_features_<origin>.parquet``.
2. Trains LightGBM on origins February to April, with early stopping on
   a 10% hold-out of users, and tests on origin May (joins in June).
3. Ablation: the same model without the structure and role features.
   Sensitivity: logistic regression on the same features.
4. Paired bootstrap over test users of the AUC difference between the
   full and the ablated model.
5. SHAP values on a sample of test rows, summarised by feature and by
   feature group.

Writes ``results/join_model.csv``, ``results/join_model_ablation.csv``
and ``results/join_model_shap.csv``.
"""

import argparse
from pathlib import Path

import lightgbm as lgb
import numpy as np
import polars as pl
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, roc_auc_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from redditnet import config
from redditnet.joinfeatures import FEATURES, GROUPS, build_origin

ROOT = Path(__file__).resolve().parent.parent
PARAMS = {
    "objective": "binary",
    "learning_rate": 0.05,
    "num_leaves": 63,
    "min_data_in_leaf": 200,
    "feature_fraction": 0.9,
    "bagging_fraction": 0.8,
    "bagging_freq": 1,
    "verbose": -1,
}
BOOT_REPS = 200
SHAP_ROWS = 50_000


def features_for(origin, inter, n_users, n_subs, months, cfg, rng, cache):
    """Return the feature table of one origin, building it once."""
    path = cache / f"join_features_{origin}.parquet"
    if not path.exists():
        table = build_origin(inter, n_users, n_subs, origin, months, cfg, rng)
        table.write_parquet(path)
        print(f"{origin}: {table.height:,} pairs", flush=True)
    return pl.read_parquet(path)


def fit_lgb(train, columns, holdout, seed):
    """Fit LightGBM with early stopping on a hold-out of users."""
    users = train["user_id"].unique().to_numpy()
    rng = np.random.default_rng(seed)
    held = rng.choice(users, size=int(holdout * users.size), replace=False)
    is_held = train["user_id"].is_in(held).to_numpy()
    x = train.select(columns).to_numpy()
    y = train["joined"].to_numpy()
    fit = lgb.Dataset(x[~is_held], y[~is_held], feature_name=columns)
    val = lgb.Dataset(x[is_held], y[is_held], reference=fit)
    return lgb.train(
        {**PARAMS, "seed": seed},
        fit,
        num_boost_round=3000,
        valid_sets=[val],
        callbacks=[lgb.early_stopping(50, verbose=False)],
    )


def bootstrap_auc_difference(users, y, a, b, reps, rng):
    """Return the AUC difference a - b and a 95% interval over users.

    Each draw resamples users with replacement; a user drawn k times
    gives each of their rows weight k.
    """
    _, inverse = np.unique(users, return_inverse=True)
    n = inverse.max() + 1
    diffs = []
    for _ in range(reps):
        weight = rng.multinomial(n, np.full(n, 1.0 / n))[inverse]
        diffs.append(
            roc_auc_score(y, a, sample_weight=weight)
            - roc_auc_score(y, b, sample_weight=weight)
        )
    point = roc_auc_score(y, a) - roc_auc_score(y, b)
    low, high = np.percentile(diffs, [2.5, 97.5])
    return float(point), float(low), float(high)


def main():
    """Build features, fit, test, ablate and explain."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--build",
        metavar="ORIGIN",
        help="only build and cache the features of one origin month",
    )
    parser.add_argument(
        "--variant",
        choices=["april", "users_100k"],
        help="registered sensitivity check: test on April, or 100,000 "
        "users per origin; writes tables with the variant as suffix",
    )
    args = parser.parse_args()
    suffix = f"_{args.variant}" if args.variant else ""
    cfg = config.load()
    jm = cfg["join_model"]
    months = cfg["study"]["months"]
    seed = cfg["study"]["seed"]
    build_rng, boot_rng = (
        np.random.default_rng(s) for s in np.random.SeedSequence(seed).spawn(2)
    )
    processed = ROOT / cfg["paths"]["processed"]
    results = ROOT / cfg["paths"]["results"]
    n_subs = cfg["universe"]["size"]
    needed = jm["train_origins"] + jm["test_origins"]
    if args.build:
        needed = [args.build]
    missing = [
        o
        for o in needed
        if not (processed / f"join_features_{o}.parquet").exists()
    ]
    # The interactions table is only needed to build features.
    inter, n_users = None, 0
    if missing:
        inter = pl.read_parquet(
            ROOT / cfg["paths"]["interim"] / "interactions.parquet"
        )
        n_users = int(inter["user_id"].max()) + 1

    if args.build:
        # Seed from the origin, so each month can be built in its own
        # process and the result does not depend on the order.
        key = months.index(args.build)
        rng = np.random.default_rng(
            np.random.SeedSequence(seed, spawn_key=(key,))
        )
        features_for(
            args.build, inter, n_users, n_subs, months, cfg, rng, processed
        )
        return
    tables = {
        o: features_for(
            o, inter, n_users, n_subs, months, cfg, build_rng, processed
        )
        for o in jm["train_origins"] + jm["test_origins"]
    }
    del inter
    train_origins, test_origins = jm["train_origins"], jm["test_origins"]
    if args.variant == "april":
        train_origins = [o for o in train_origins if o < "2024-04"]
        test_origins = ["2024-04"]
    if args.variant == "users_100k":
        sample_rng = np.random.default_rng(
            np.random.SeedSequence(seed, spawn_key=(202,))
        )
        for o, t in tables.items():
            users = t["user_id"].unique().to_numpy()
            pick = sample_rng.choice(users, size=100_000, replace=False)
            tables[o] = t.filter(pl.col("user_id").is_in(pick.tolist()))
    train = pl.concat([tables[o] for o in train_origins])
    test = pl.concat([tables[o] for o in test_origins])
    # Test only on users never seen in training, so the held-out set
    # is new in both time and users.
    overlap = test["user_id"].is_in(train["user_id"].unique().implode())
    print(
        f"dropping {test.filter(overlap)['user_id'].n_unique():,} test "
        "users who also appear in training",
        flush=True,
    )
    test = test.filter(~overlap)
    y = test["joined"].to_numpy()
    ablated = [f for f in FEATURES if f in GROUPS["activity"]]

    scores, rows = {}, []
    for name, columns in (("full", FEATURES), ("ablated", ablated)):
        model = fit_lgb(train, columns, jm["early_stopping_holdout"], seed)
        scores[name] = model.predict(test.select(columns).to_numpy())
        rows.append(
            {
                "model": f"lightgbm_{name}",
                "features": len(columns),
                "trees": model.best_iteration,
                "train_pairs": train.height,
                "test_pairs": test.height,
                "test_users": test["user_id"].n_unique(),
                "test_join_rate": round(float(y.mean()), 4),
                "auc": round(roc_auc_score(y, scores[name]), 4),
                "average_precision": round(
                    average_precision_score(y, scores[name]), 4
                ),
            }
        )
        print(rows[-1], flush=True)
        if name == "full":
            full_model = model

    logistic = make_pipeline(
        StandardScaler(), LogisticRegression(max_iter=500)
    )
    logistic.fit(
        np.log1p(np.abs(train.select(FEATURES).to_numpy()))
        * np.sign(train.select(FEATURES).to_numpy()),
        train["joined"].to_numpy(),
    )
    x_test = test.select(FEATURES).to_numpy()
    p_log = logistic.predict_proba(np.log1p(np.abs(x_test)) * np.sign(x_test))[
        :, 1
    ]
    rows.append(
        {
            "model": "logistic_full",
            "features": len(FEATURES),
            "trees": None,
            "train_pairs": train.height,
            "test_pairs": test.height,
            "test_users": test["user_id"].n_unique(),
            "test_join_rate": round(float(y.mean()), 4),
            "auc": round(roc_auc_score(y, p_log), 4),
            "average_precision": round(average_precision_score(y, p_log), 4),
        }
    )
    print(rows[-1], flush=True)
    pl.DataFrame(rows).write_csv(results / f"join_model{suffix}.csv")

    point, low, high = bootstrap_auc_difference(
        test["user_id"].to_numpy(),
        y,
        scores["full"],
        scores["ablated"],
        BOOT_REPS,
        boot_rng,
    )
    pl.DataFrame(
        {
            "comparison": ["full minus ablated (structure and roles)"],
            "auc_difference": [round(point, 4)],
            "ci_low": [round(low, 4)],
            "ci_high": [round(high, 4)],
            "bootstrap_reps": [BOOT_REPS],
            "excludes_zero": [bool(low > 0 or high < 0)],
        }
    ).write_csv(results / f"join_model_ablation{suffix}.csv")
    print(point, low, high, flush=True)

    # SHAP from LightGBM's own tree explainer (pred_contrib).
    pick = boot_rng.choice(
        test.height, size=min(SHAP_ROWS, test.height), replace=False
    )
    contrib = full_model.predict(x_test[pick], pred_contrib=True)[:, :-1]
    mean_abs = np.abs(contrib).mean(axis=0)
    group_of = {f: g for g, fs in GROUPS.items() for f in fs}
    shap = pl.DataFrame(
        {
            "feature": FEATURES,
            "group": [group_of[f] for f in FEATURES],
            "mean_abs_shap": mean_abs.round(5),
            "share": (mean_abs / mean_abs.sum()).round(4),
        }
    ).sort("mean_abs_shap", descending=True)
    shap.write_csv(results / f"join_model_shap{suffix}.csv")
    print(shap, flush=True)


if __name__ == "__main__":
    main()
