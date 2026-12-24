"""Tests for the join-model sampling."""

import numpy as np
import scipy.sparse as sp

from redditnet.joinfeatures import FEATURES, GROUPS, pair_sums, sample_pairs


def test_sample_keeps_joins_and_skips_history():
    """Every join is kept; no sampled pair is in the user's history."""
    rng = np.random.default_rng(0)
    history = sp.csr_matrix(rng.random((50, 40)) < 0.3)
    joins = (sp.csr_matrix(rng.random((50, 40)) < 0.1) > history).tocsr()
    users = np.arange(50)
    rows, cols, label = sample_pairs(history, joins, users, 5, rng)
    hist = history.toarray()
    assert not hist[rows, cols].any()
    assert label.sum() == joins.sum()
    assert (joins.toarray()[rows, cols] == label.astype(bool)).all()
    # At most five non-joins per user.
    negatives = np.bincount(rows[label == 0], minlength=50)
    assert negatives.max() <= 5


def test_feature_groups_partition_features():
    """Each feature is in exactly one group."""
    grouped = [f for group in GROUPS.values() for f in group]
    assert sorted(FEATURES) == sorted(grouped)
    assert len(set(FEATURES)) == len(FEATURES)


def test_pair_sums_match_full_product():
    """Chunked pair sums equal the matching cells of X @ W."""
    rng = np.random.default_rng(3)
    x = sp.csr_matrix((rng.random((30, 8)) < 0.4).astype(float))
    w = rng.random((8, 8))
    rows = rng.integers(0, 30, 100)
    cols = rng.integers(0, 8, 100)
    full = (x @ w)[rows, cols]
    assert np.allclose(pair_sums(x, w, rows, cols, chunk=7), full)
