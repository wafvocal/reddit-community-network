"""Tests for joins and ranking metrics."""

import numpy as np
import polars as pl
import pytest
from sklearn.metrics import roc_auc_score

from redditnet import evaluate

MONTHS = ["2024-01", "2024-02", "2024-03"]


def test_joins_exclude_history():
    """A subreddit used before t + 1 is never a join."""
    inter = pl.DataFrame(
        {
            "user_id": [0, 0, 0, 0, 1],
            "sub_id": [1, 2, 1, 3, 2],
            "month": ["2024-01", "2024-02", "2024-03", "2024-03", "2024-03"],
        }
    )
    history, current, joins = evaluate.origin_sets(
        inter, 2, 4, "2024-02", MONTHS
    )
    assert history[0].toarray().ravel().tolist() == [0, 1, 1, 0]
    assert current[0].toarray().ravel().tolist() == [0, 0, 1, 0]
    # User 0 returns to 1 (not a join) and joins 3; user 1 joins 2.
    assert joins.toarray().tolist() == [[0, 0, 0, 1], [0, 0, 1, 0]]


def test_auc_matches_sklearn():
    """Per-user AUC equals scikit-learn's on the candidates."""
    rng = np.random.default_rng(0)
    scores = rng.normal(size=(20, 15))
    scores[:, :3] = np.round(scores[:, :3])  # some ties
    candidates = rng.random((20, 15)) < 0.8
    positives = candidates & (rng.random((20, 15)) < 0.3)
    positives[:, 0] = candidates[:, 0]
    keep = (positives.sum(1) > 0) & ((candidates & ~positives).sum(1) > 0)
    auc, recall, _ = evaluate.user_metrics(
        scores[keep], candidates[keep], positives[keep], k=5
    )
    for row, value in zip(np.nonzero(keep)[0], auc, strict=True):
        c = candidates[row]
        assert value == pytest.approx(
            roc_auc_score(positives[row][c], scores[row][c])
        )
    assert ((recall >= 0) & (recall <= 1)).all()


def test_recall_counts_top_k():
    """Recall at 2 is the share of positives in the top 2 candidates."""
    scores = np.array([[5.0, 4.0, 3.0, 2.0]])
    candidates = np.array([[False, True, True, True]])
    positives = np.array([[False, True, False, True]])
    _, recall, ndcg = evaluate.user_metrics(scores, candidates, positives, k=2)
    assert recall.tolist() == [0.5]
    # One hit at rank 1 of an ideal two: 1 / (1 + 1 / log2(3)).
    assert ndcg[0] == pytest.approx(1 / (1 + 1 / np.log2(3)))


def test_bootstrap_and_holm():
    """A clear difference excludes zero; Holm adjusts as expected."""
    diff = np.random.default_rng(1).normal(0.5, 1.0, 2000)
    mean, low, high, p = evaluate.paired_bootstrap(diff, reps=200, rng=2)
    assert 0 < low < mean < high
    assert p <= 0.01
    adjusted = evaluate.holm([0.01, 0.04, 0.03])
    assert adjusted.tolist() == pytest.approx([0.03, 0.06, 0.06])


def test_later_months_never_reach_history_or_current():
    """Rows after t change only joins; after t + 1, nothing."""
    months = ["2024-01", "2024-02", "2024-03", "2024-04"]
    base = pl.DataFrame(
        {
            "user_id": [0, 0, 1],
            "sub_id": [1, 2, 2],
            "month": ["2024-01", "2024-02", "2024-02"],
        }
    )
    late = pl.DataFrame(
        {
            "user_id": [0, 1, 1],
            "sub_id": [3, 0, 3],
            "month": ["2024-03", "2024-04", "2024-04"],
        }
    )
    before = evaluate.origin_sets(base, 2, 4, "2024-02", months)
    after = evaluate.origin_sets(
        pl.concat([base, late]), 2, 4, "2024-02", months
    )
    for a, b in zip(before[:2], after[:2], strict=True):
        assert (a != b).nnz == 0  # history and current unchanged
    # Only the March row becomes a join; the April rows are ignored.
    assert after[2].toarray().tolist() == [[0, 0, 0, 1], [0, 0, 0, 0]]
