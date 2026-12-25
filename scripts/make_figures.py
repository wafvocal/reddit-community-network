"""Draw the study figures from the files in results/.

    python scripts/make_figures.py

Each figure is saved as PNG, SVG and PDF with an alt-text file in
``figures/``.
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import numpy as np
import polars as pl

from redditnet import config, viz
from redditnet.figures import (
    REC_NAMES,
    activity_figure,
    backbone_figure,
    lorenz_points,
    matrix_figure,
    metagraph_figure,
    pipeline_figure,
    recommender_figure,
    role_figure,
    shap_figure,
    tradeoff_figure,
)

ROOT = Path(__file__).resolve().parent.parent


def fig02(cfg, results, out):
    """Draw figure 2: activity tail and inequality.

    The Lorenz points are saved to ``results/lorenz.csv`` when the
    interaction table is present, so the figure can be redrawn from
    ``results/`` alone.
    """
    tails = pl.read_csv(results / "tails.csv").row(0, named=True)
    ccdf = pl.read_csv(results / "activity_ccdf.csv")
    table = ROOT / cfg["paths"]["interim"] / "interactions.parquet"
    if table.exists():
        actions = (
            pl.scan_parquet(table)
            .group_by("user_id")
            .agg(
                (pl.col("n_comments").sum() + pl.col("n_posts").sum()).alias(
                    "a"
                )
            )
            .collect()["a"]
            .to_numpy()
        )
        pop, cum = lorenz_points(actions)
        pl.DataFrame({"user_share": pop, "action_share": cum}).write_csv(
            results / "lorenz.csv"
        )
    elif (results / "lorenz.csv").exists():
        points = pl.read_csv(results / "lorenz.csv")
        pop = points["user_share"].to_numpy()
        cum = points["action_share"].to_numpy()
    else:
        return
    top = round(100 * tails["top_1pct_share"])
    title = f"The most active 1% of users make {top}% of all actions"
    source = (
        f"Reddit comments and posts, Jan-Jun 2024, "
        f"{tails['users']:,} users after bot removal.\n"
        "Tail fit: discrete power law above x_min. A lognormal and a "
        "truncated power law both fit better (likelihood-ratio p < 1e-30)."
    )
    fig = activity_figure(ccdf, None, tails, title, source, lorenz=(pop, cum))
    alt = (
        f"Left: log-log CCDF of actions per user with a power-law fit "
        f"from {tails['xmin']:.0f} (alpha {tails['alpha']:.2f}). Right: "
        f"Lorenz curve with Gini {tails['gini']:.3f}."
    )
    viz.save(fig, "fig02_activity", out, alt=alt)


def fig03(cfg, results, out):
    """Draw figure 3: the backbone ordered by community."""
    processed = ROOT / cfg["paths"]["processed"]
    path = processed / "backbones_pooled.npz"
    if not path.exists():
        return
    weights = np.load(path)["bicm"]
    table = pl.read_csv(results / "communities.csv")
    labels = table.sort("sub_id")["community_r1.0"].to_numpy()
    summary = (
        pl.read_csv(results / "community_summary.csv")
        .filter(pl.col("resolution") == 1.0)
        .row(0, named=True)
    )
    k = summary["communities"]
    upper = np.triu_indices(labels.size, 1)
    same = labels[upper[0]] == labels[upper[1]]
    kept = weights[upper] > 0
    inside = (kept & same).sum() / kept.sum()
    title = (
        f"{inside:.0%} of backbone links fall inside the {k} communities, "
        f"which hold {same.mean():.0%} of all pairs"
    )
    source = (
        f"BiCM backbone of Jan-Jun 2024 ({int((weights > 0).sum() // 2):,} "
        f"pairs). Leiden consensus of 20 seeds, modularity "
        f"{summary['modularity']:.3f}."
    )
    fig = matrix_figure(weights, labels, title, source)
    alt = (
        f"Matrix of 500 by 500 subreddits ordered into {k} communities; "
        "darker cells show higher log-lift, blank cells are pairs outside "
        "the backbone."
    )
    viz.save(fig, "fig03_backbone_matrix", out, alt=alt)


def fig04(cfg, results, out):
    """Draw figure 4: communities and the links between them."""
    path = ROOT / cfg["paths"]["processed"] / "backbones_pooled.npz"
    if not path.exists():
        return
    weights = np.load(path)["bicm"]
    table = pl.read_csv(results / "communities.csv").sort("sub_id")
    labels = table["community_r1.0"].to_numpy()
    k = int(labels.max()) + 1
    title = (
        "Communities are densest inside; C2 and C3 are the most "
        "closely linked pair"
    )
    source = (
        "BiCM backbone of Jan-Jun 2024, Leiden consensus at resolution "
        "1.0.\nEach community is named by its three largest subreddits "
        "(most users)."
    )
    users = np.load(ROOT / cfg["paths"]["processed"] / "network_pooled.npz")[
        "sub_degree"
    ]
    fig = metagraph_figure(
        weights,
        labels,
        table["subreddit"].to_list(),
        title,
        source,
        users=users[table["sub_id"].to_numpy()],
    )
    alt = (
        f"Network of {k} community nodes on a circle, sized by number of "
        "subreddits; line width shows the share of cross-community pairs "
        "kept in the backbone."
    )
    viz.save(fig, "fig04_communities", out, alt=alt)


def fig05(cfg, results, out):
    """Draw figure 5: which backbone predicts next-month joins."""
    path = results / "backbone_test.csv"
    if not path.exists():
        return
    table = pl.read_csv(path)
    mean = table.group_by("method").agg(pl.col("auc").mean()).sort("auc")
    best = mean.row(-1, named=True)
    bicm = mean.filter(pl.col("method") == "bicm")["auc"].item()
    pop = mean.filter(pl.col("method") == "popularity")["auc"].item()
    names = {"cosine": "Cosine", "disparity": "The disparity filter"}
    title = (
        f"{names.get(best['method'], best['method'])} predicts joins best; "
        f"BiCM ({bicm:.2f}) trails popularity alone ({pop:.2f})"
    )
    origins = table["origin"].n_unique()
    users = table["users"].max()
    source = (
        f"Reddit, 500 subreddits. Backbones built from January to t and "
        f"tested on joins in t + 1, {origins} origin months, {users:,} "
        "sampled users each. Numbers: mean AUC."
    )
    fig = backbone_figure(table, title, source)
    alt = (
        "Dot plot of AUC for next-month joins by backbone method, one dot "
        "per origin month. Means: "
        + "; ".join(
            f"{r['method']} {r['auc']:.3f}" for r in mean.iter_rows(named=True)
        )
        + "."
    )
    viz.save(fig, "fig05_backbone_test", out, alt=alt)


def fig06(cfg, results, out):
    """Draw figure 6: roles and gateways."""
    table = pl.read_csv(results / "communities.csv")
    column = "gateway_score_activity"
    if column not in table.columns:
        return
    rho = (
        pl.read_csv(results / "roles_gateways.csv")
        .filter(pl.col("null") == "activity")
        .row(0, named=True)
    )
    title = (
        "Subreddits that bridge communities tend to be gateways "
        f"(Spearman {rho['spearman_rho']:.2f})"
    )
    source = (
        f"BiCM backbone, Jan-Jun 2024; Leiden at resolution 1.0. Gateways: "
        f"activity null. 95% CI {rho['ci_low']:.2f} to "
        f"{rho['ci_high']:.2f}.\nDotted lines: role boundaries of "
        "Guimera and Amaral (2005)."
    )
    fig = role_figure(table, 8, title, source, column)
    alt = (
        "Scatter of 500 subreddits: participation coefficient against "
        "within-community z-score, point size by gateway edges into "
        "other communities. The eight "
        "largest gateways are named."
    )
    viz.save(fig, "fig06_roles_gateways", out, alt=alt)


def fig07(cfg, results, out):
    """Draw figure 7: what the join model relies on."""
    path = results / "join_model_shap.csv"
    if not path.exists():
        return
    table = pl.read_csv(path)
    groups = table.group_by("group").agg(pl.col("share").sum())
    share = dict(groups.iter_rows())
    title = (
        f"Subreddit size leads; network structure carries "
        f"{share['structure']:.0%} of the join model"
    )
    model = pl.read_csv(results / "join_model.csv")
    full = model.filter(pl.col("model") == "lightgbm_full").row(0, named=True)
    source = (
        f"LightGBM, origins Feb-Apr 2024, tested on {full['test_users']:,} "
        f"users new to the model (AUC {full['auc']:.3f}). SHAP values show "
        "what the model uses and do not measure cause."
    )
    fig = shap_figure(table, title, source)
    alt = "Bar chart of SHAP shares by feature: " + "; ".join(
        f"{r['feature']} {r['share']:.0%}" for r in table.iter_rows(named=True)
    )
    viz.save(fig, "fig07_join_model", out, alt=alt)


def fig08(cfg, results, out):
    """Draw figure 8: recommender accuracy and reach in June."""
    path = results / "recommender_test.csv"
    if not path.exists():
        return
    table = pl.read_csv(path)
    pairs = pl.read_csv(results / "recommender_pairs.csv")
    gains = pairs.filter(pl.col("family") == "vs_popularity").sort(
        "difference", descending=True
    )
    top, second = gains.row(0, named=True), gains.row(1, named=True)
    # The two leaders were not tested against each other, so a gap
    # under 0.005 names both.
    names = REC_NAMES[top["a"]]
    if top["difference"] - second["difference"] < 0.005:
        names += f" and {REC_NAMES[second['a']]}"
    title = (
        f"{names} rank June joins best, about "
        f"{second['difference']:.2f} NDCG@10 above popularity"
    )
    source = (
        f"Reddit, 500 subreddits. Trained on Jan-May 2024; "
        f"{table['users'][0]:,} sampled users with a June join. Re-ranking "
        "is in Figure 9."
    )
    fig = recommender_figure(table, pairs, title, source)
    alt = "NDCG@10 gain over popularity: " + "; ".join(
        f"{r['a']} {r['difference']:+.3f} ({r['ci_low']:.3f} to "
        f"{r['ci_high']:.3f})"
        for r in gains.iter_rows(named=True)
    )
    viz.save(fig, "fig08_recommenders", out, alt=alt)


def fig09(cfg, results, out):
    """Draw figure 9: the accuracy-discovery trade-off of re-ranking."""
    path = results / "recommender_lambda.csv"
    if not path.exists():
        return
    curve = pl.read_csv(path)
    june = curve.filter(pl.col("stage") == "June").sort("lambda")
    base = june.row(0, named=True)
    pick = june.filter(pl.col("chosen")).row(0, named=True)
    title = (
        f"Re-ranking lifts the share outside the home community from "
        f"{base['outside_share']:.0%} to {pick['outside_share']:.0%} "
        f"for {1 - pick['ndcg'] / base['ndcg']:.0%} less NDCG@10"
    )
    source = (
        f"Reddit, 500 subreddits. Model: {REC_NAMES[base['model']]}; "
        "re-ranking of the top 50 candidates by gateway MMR."
    )
    fig = tradeoff_figure(curve, title, source)
    alt = "Trade-off curve, June: " + "; ".join(
        f"lambda {r['lambda']:.1f}: NDCG {r['ndcg']:.3f}, outside "
        f"{r['outside_share']:.0%}"
        for r in june.iter_rows(named=True)
    )
    viz.save(fig, "fig09_rerank_tradeoff", out, alt=alt)


def fig01(cfg, results, out):
    """Draw figure 1: the pipeline overview of the study."""
    flow = pl.read_csv(results / "flow.csv")
    actions = flow["actions"][-1]
    bots = flow["users"][0] - flow["users"][-1]
    stages = [
        (
            "Reddit archives",
            f"{actions / 1e6:.0f} million comments and\nposts in 500 "
            "subreddits,\nJanuary to June 2024",
        ),
        (
            "Cleaning",
            f"hash authors; drop deleted\naccounts, AutoModerator\nand "
            f"{bots:,} bots",
        ),
        (
            "Bipartite network",
            "users by subreddits,\npooled and for each month",
        ),
        (
            "Five backbones",
            "BiCM (main), noise-corrected,\ndisparity, cosine,\n"
            "inverted control",
        ),
    ]
    analyses = [
        (
            "RQ1 Communities",
            "Leiden consensus,\nnull models,\nmonthly stability",
        ),
        (
            "RQ2 Backbone test",
            "predict next-month\njoins, origins\nFebruary to May",
        ),
        (
            "RQ3, RQ4 Gateways",
            "movers against\nnull models;\nbridges vs gateways",
        ),
        (
            "RQ5 Recommenders",
            "EASE, RP3beta, kNN;\ngateway re-ranking,\ntested on June",
        ),
        ("RQ6 Join model", "LightGBM with\nablation and SHAP,\nunseen users"),
    ]
    title = "From 274 million actions to six research questions"
    subtitle = (
        "Shared steps (blue) feed five analyses (orange); each analysis "
        "uses only months before the one it predicts"
    )
    source = (
        "Scripts in scripts/ run in this order; config/default.yaml holds "
        "every threshold and seed."
    )
    fig = pipeline_figure(stages, analyses, title, subtitle, source)
    alt = (
        "Flow diagram: Reddit archives, cleaning, bipartite network and "
        "five backbones lead to five analyses: communities, backbone "
        "test, gateways, recommenders and the join model."
    )
    viz.save(fig, "fig01_pipeline", out, alt=alt)


def main():
    """Draw every figure whose results exist."""
    cfg = config.load()
    results = ROOT / cfg["paths"]["results"]
    out = ROOT / cfg["paths"]["figures"]
    fig01(cfg, results, out)
    fig02(cfg, results, out)
    fig03(cfg, results, out)
    fig04(cfg, results, out)
    fig05(cfg, results, out)
    fig06(cfg, results, out)
    fig07(cfg, results, out)
    fig08(cfg, results, out)
    fig09(cfg, results, out)


if __name__ == "__main__":
    main()
