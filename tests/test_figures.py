"""Render tests for the study figures."""

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import polars as pl

from redditnet import interactive
from redditnet.figures import (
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
from redditnet.joinfeatures import GROUPS


def test_activity_figure_renders(tmp_path):
    """The activity figure draws two panels and saves."""
    rng = np.random.default_rng(0)
    actions = np.floor(rng.pareto(1.5, 5000) * 3) + 1
    ccdf = pl.DataFrame(
        {"actions": [1.0, 10.0, 100.0], "share_at_least": [1.0, 0.2, 0.01]}
    )
    tails = {
        "xmin": 10.0,
        "alpha": 2.5,
        "n_tail": 1000,
        "users": 5000,
        "gini": 0.6,
        "gini_low": 0.59,
        "gini_high": 0.61,
    }
    fig = activity_figure(ccdf, actions, tails, "Title", "Source")
    assert len(fig.axes) == 2
    fig.savefig(tmp_path / "f.png")
    plt.close(fig)


METHODS = ["bicm", "noise_corrected", "disparity", "cosine", "v0_inverted"]


def backbone_table():
    """AUC per method and origin month, popularity included."""
    rows = []
    for i, origin in enumerate(["2024-02", "2024-03"]):
        for j, method in enumerate([*METHODS, "popularity"]):
            rows.append(
                {
                    "origin": origin,
                    "method": method,
                    "auc": 0.5 + 0.05 * j + 0.01 * i,
                    "recall_at_10": 0.1 + 0.01 * j,
                }
            )
    return pl.DataFrame(rows)


def community_table(n=30, k=3):
    """Subreddits with communities, roles and a gateway score."""
    rng = np.random.default_rng(1)
    return pl.DataFrame(
        {
            "sub_id": np.arange(n),
            "subreddit": [f"s{i}" for i in range(n)],
            "community_r1.0": np.arange(n) % k,
            "participation": rng.random(n),
            "within_z": rng.normal(size=n),
            "gateway_score_activity": rng.integers(0, 9, n),
        }
    )


def weights_and_labels(n=30, k=3):
    """Return a symmetric backbone with a block structure."""
    rng = np.random.default_rng(2)
    labels = np.arange(n) % k
    w = rng.random((n, n)) * (labels[:, None] == labels[None, :])
    w = np.triu(w, 1)
    return w + w.T, labels


def save_and_close(fig, tmp_path):
    """Save a figure to disk, which fails on layout errors."""
    fig.savefig(tmp_path / "f.png")
    plt.close(fig)


def test_lorenz_points_span_both_ends():
    """The Lorenz curve runs from (0, 0) to (1, 1)."""
    pop, cum = lorenz_points(np.arange(1, 10_001), points=50)
    assert (pop[0], cum[0]) == (0.0, 0.0)
    assert (pop[-1], cum[-1]) == (1.0, 1.0)
    assert np.all(np.diff(cum) >= 0)


def test_backbone_figure_renders(tmp_path):
    """The gap-to-popularity chart draws one bar per method."""
    fig = backbone_figure(backbone_table(), "Title", "Source")
    assert len(fig.axes[0].patches) == len(METHODS)
    save_and_close(fig, tmp_path)


def test_role_figure_renders(tmp_path):
    """The role plane draws and names the top gateways."""
    fig = role_figure(
        community_table(), 3, "Title", "Source", "gateway_score_activity"
    )
    save_and_close(fig, tmp_path)


def test_matrix_and_metagraph_render(tmp_path):
    """The backbone matrix and community meta-graph both draw."""
    weights, labels = weights_and_labels()
    save_and_close(matrix_figure(weights, labels, "T", "S"), tmp_path)
    names = [f"s{i}" for i in range(labels.size)]
    users = np.arange(labels.size, 0, -1)
    fig = metagraph_figure(weights, labels, names, "T", "S", users=users)
    save_and_close(fig, tmp_path)


def test_shap_figure_renders(tmp_path):
    """The SHAP chart draws one bar per feature."""
    rows = [
        {"feature": f, "group": g, "share": 0.1}
        for g, features in GROUPS.items()
        for f in features
    ]
    fig = shap_figure(pl.DataFrame(rows), "Title", "Source")
    assert len(fig.axes[0].patches) >= len(rows)
    save_and_close(fig, tmp_path)


def test_recommender_and_tradeoff_render(tmp_path):
    """The recommender comparison and re-ranking curve both draw."""
    test = pl.DataFrame(
        {
            "model": ["popularity", "item_knn", "ease", "rp3beta"],
            "outside_share": [0.74, 0.56, 0.50, 0.60],
        }
    )
    pairs = pl.DataFrame(
        {
            "family": ["vs_popularity"] * 3,
            "a": ["item_knn", "ease", "rp3beta"],
            "difference": [0.011, 0.039, 0.038],
            "ci_low": [0.010, 0.038, 0.037],
            "ci_high": [0.012, 0.040, 0.039],
        }
    )
    save_and_close(recommender_figure(test, pairs, "T", "S"), tmp_path)
    curve = pl.DataFrame(
        {
            "stage": ["May"] * 3 + ["June"] * 3,
            "lambda": [0.0, 0.1, 0.2] * 2,
            "chosen": [False, True, False] * 2,
            "ndcg": [0.18, 0.17, 0.15, 0.18, 0.17, 0.14],
            "outside_share": [0.5, 0.6, 0.7, 0.5, 0.6, 0.7],
        }
    )
    save_and_close(tradeoff_figure(curve, "T", "S"), tmp_path)


def test_pipeline_figure_renders(tmp_path):
    """The pipeline diagram draws every box."""
    stages = [("A", "a"), ("B", "b")]
    analyses = [("RQ1", "x"), ("RQ2", "y"), ("RQ3", "z")]
    fig = pipeline_figure(stages, analyses, "T", "Subtitle", "S")
    assert len(fig.axes[0].patches) == len(stages) + len(analyses)
    save_and_close(fig, tmp_path)


def test_interactive_charts_write_html(tmp_path):
    """Each Plotly chart builds and saves as HTML with LF endings."""
    names = {m: m for m in [*METHODS, "popularity"]}
    fig, _ = interactive.backbone_chart(backbone_table(), names)
    interactive.apply_layout(fig, "Title", "Subtitle", "Source")
    interactive.save_html(fig, tmp_path / "b.html")
    table = community_table()
    interactive.save_html(
        interactive.role_chart(table, "gateway_score_activity"),
        tmp_path / "r.html",
    )
    labels = interactive.community_names(table, np.arange(30, 0, -1))
    assert labels[0].startswith("C1")
    edges = pl.DataFrame(
        {
            "from": ["s0", "s1", "s2"],
            "to": ["s1", "s2", "s0"],
            "movers": [5, 3, 2],
        }
    )
    fig = interactive.gateway_sankey(edges, table, labels)
    interactive.save_html(fig, tmp_path / "g.html")
    text = (tmp_path / "g.html").read_text(encoding="utf-8")
    assert text.endswith("\n") and "\r\n" not in text
