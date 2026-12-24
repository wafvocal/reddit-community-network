"""Tests for the recommenders, re-ranking and their leakage guards."""

from pathlib import Path

import numpy as np
import polars as pl
import pytest
import scipy.sparse as sp

from redditnet import recommenders as rec

ROOT = Path(__file__).resolve().parent.parent
TRAIN = ["2024-01", "2024-02"]


def toy(seed=0, users=300, subs=12):
    """Random interactions over three months."""
    rng = np.random.default_rng(seed)
    rows = []
    for month in ["2024-01", "2024-02", "2024-03"]:
        u = rng.integers(0, users, 1500)
        s = rng.integers(0, subs, 1500)
        rows.append(pl.DataFrame({"user_id": u, "sub_id": s, "month": month}))
    return pl.concat(rows), users, subs


def test_target_month_cannot_be_trained_on():
    """Asking to predict a training month is an error."""
    inter, n, m = toy()
    with pytest.raises(ValueError):
        rec.split(inter, n, m, TRAIN, "2024-02")


def test_target_rows_never_reach_training_statistics():
    """Target-month rows never change training statistics.

    Replacing every target-month row leaves the training matrix and
    every fitted model unchanged.
    """
    inter, n, m = toy()
    other = pl.concat(
        [
            inter.filter(pl.col("month") != "2024-03"),
            toy(seed=9)[0].filter(pl.col("month") == "2024-03"),
        ]
    )
    a, _, _ = rec.split(inter, n, m, TRAIN, "2024-03")
    b, _, _ = rec.split(other, n, m, TRAIN, "2024-03")
    assert (a != b).nnz == 0
    for name, grid in rec.GRIDS.items():
        wa, wb = rec.fit(name, a, grid[0]), rec.fit(name, b, grid[0])
        assert np.array_equal(wa, wb)


def test_recommender_code_never_reads_pooled_files():
    """The recommender module and script do not open pooled outputs."""
    for path in ["src/redditnet/recommenders.py", "scripts/recommend.py"]:
        text = (ROOT / path).read_text(encoding="utf-8")
        assert "pooled" not in text


def test_joins_exclude_training_subreddits():
    """A subreddit used in training is never a target join."""
    inter, n, m = toy()
    train, joins, eligible = rec.split(inter, n, m, TRAIN, "2024-03")
    assert (joins.multiply(train)).nnz == 0
    breadth = np.asarray(train[eligible].sum(axis=1)).ravel()
    assert breadth.min() >= 2


def test_ease_has_zero_diagonal_and_knn_keeps_k():
    """EASE has no self-weight; kNN keeps k neighbours per item."""
    inter, n, m = toy()
    train, _, _ = rec.split(inter, n, m, TRAIN, "2024-03")
    assert np.allclose(np.diag(rec.fit("ease", train, {"l2": 0.01})), 0)
    knn = rec.fit("item_knn", train, {"k": 3})
    assert ((knn > 0).sum(axis=0) <= 3 + 1).all()  # ties may add one


def test_mmr_at_zero_is_the_model_top_k():
    """With lambda 0 the re-ranker returns the model's own ranking."""
    rng = np.random.default_rng(1)
    scores = rng.normal(size=(30, 20))
    rows = sp.csr_matrix(rng.random((30, 20)) < 0.2)
    labels = rng.integers(0, 3, 20)
    gateway = rng.random((20, 20)) < 0.1
    top = rec.gateway_mmr(scores, rows, labels, gateway, 0.0, k=5, pool=10)
    assert np.array_equal(top, np.argsort(-scores, axis=1)[:, :5])


def test_mmr_moves_gateway_targets_up():
    """A large lambda puts reachable outside candidates first."""
    scores = np.array([[5.0, 4.0, 3.0, 1.0]])
    rows = sp.csr_matrix(np.array([[1, 0, 0, 0]], dtype=bool))
    scores[0, 0] = -np.inf  # already used
    labels = np.array([0, 0, 0, 1])
    gateway = np.zeros((4, 4), dtype=bool)
    gateway[0, 3] = True
    top = rec.gateway_mmr(scores, rows, labels, gateway, 0.9, k=2, pool=4)
    assert top[0, 0] == 3


def test_list_metrics_on_a_known_list():
    """NDCG, recall and the outside measures on a hand-made case."""
    top = np.array([[1, 2]])
    positives = np.array([[False, True, False, True]])
    labels = np.array([0, 0, 1, 1])
    out = rec.list_metrics(top, positives, np.array([0]), labels)
    row = out.row(0, named=True)
    assert row["recall"] == 0.5
    assert row["ndcg"] == pytest.approx(1 / (1 + 1 / np.log2(3)))
    assert row["outside_share"] == 0.5
    assert row["outside_recall"] == 0.0


def test_split_is_boolean_and_lists_skip_training_subreddits():
    """Training rows are boolean, so no list repeats a used subreddit.

    An int32 matrix would make ``~rows`` bitwise, mark every subreddit
    a candidate and let used subreddits fill the list.
    """
    inter, n, m = toy()
    train, joins, eligible = rec.split(inter, n, m, TRAIN, "2024-03")
    assert train.dtype == bool and joins.dtype == bool
    rows = train[eligible]
    model = rec.fit("item_knn", train, {"k": 5})
    scores = rec.score(model, rows)
    masked = np.where(rows.toarray() == 0, scores, -np.inf)
    top = np.argsort(-masked, axis=1, kind="stable")[:, :3]
    used = np.take_along_axis(rows.toarray(), top, axis=1)
    finite = np.isfinite(np.take_along_axis(masked, top, axis=1))
    assert not (used & finite).any()


def test_target_rows_never_reach_the_network_structure():
    """Backbone, partition and gateways ignore target-month rows."""
    inter, n, m = toy(users=600, subs=10)
    other = pl.concat(
        [
            inter.filter(pl.col("month") != "2024-03"),
            toy(seed=9, users=600, subs=10)[0].filter(
                pl.col("month") == "2024-03"
            ),
        ]
    )
    cfg = {
        "network": {"bh_q": 0.05, "leiden": {"resolution": 1.0, "seeds": 3}},
        "gateways": {
            "bh_q": 0.05,
            "min_movers": 1,
            "null_for_features": "activity",
        },
    }
    a = rec.structure(inter, n, m, TRAIN, cfg)
    b = rec.structure(other, n, m, TRAIN, cfg)
    for key in ("weights", "labels", "gateway"):
        assert np.array_equal(a[key], b[key])
