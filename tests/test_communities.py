"""Tests for Leiden consensus, null models and roles."""

import numpy as np
import pytest
from sklearn.metrics import adjusted_rand_score

from redditnet import communities


@pytest.fixture
def blocks():
    """Return three dense blocks of 10 nodes joined by a bridge node."""
    rng = np.random.default_rng(3)
    n = 31
    w = np.zeros((n, n))
    truth = np.repeat([0, 1, 2], 10)
    for c in range(3):
        idx = np.arange(10 * c, 10 * c + 10)
        w[np.ix_(idx, idx)] = rng.uniform(1, 2, (10, 10))
    # Node 30 links to two nodes in every block.
    for c in range(3):
        w[[10 * c, 10 * c + 1], 30] = 1.5
    w = np.triu(w, k=1)
    w = w + w.T
    return w, truth


def test_consensus_recovers_blocks(blocks):
    """The consensus partition matches the planted blocks."""
    w, truth = blocks
    labels, runs = communities.consensus(w, seeds=5)
    assert len(runs) == 5
    assert adjusted_rand_score(truth, labels[:30]) == 1.0


def test_isolated_node_has_zero_participation():
    """A node with no edges is not a bridge."""
    w = np.zeros((3, 3))
    w[0, 1] = w[1, 0] = 1.0
    participation, _ = communities.roles(w, np.array([0, 0, 1]))
    assert participation.tolist() == [0.0, 0.0, 0.0]


def test_relabel_orders_by_size():
    """Label 0 is the largest community."""
    out = communities.relabel(np.array([5, 5, 2, 9, 9, 9]))
    assert out.tolist() == [1, 1, 2, 0, 0, 0]


def test_bridge_has_highest_participation(blocks):
    """The bridge node spreads its strength over all three blocks."""
    w, truth = blocks
    labels = np.append(truth, 0)
    participation, z = communities.roles(w, labels)
    assert participation.argmax() == 30
    assert participation[30] == pytest.approx(2 / 3)
    assert np.isfinite(z).all()


def test_nulls_keep_strength_or_degree(blocks):
    """Shuffling keeps the edges; rewiring keeps every degree."""
    w, _ = blocks
    rng = np.random.default_rng(0)
    shuffled = communities.shuffled_weights(w, rng)
    assert ((shuffled > 0) == (w > 0)).all()
    assert np.isclose(shuffled.sum(), w.sum())
    rewired = communities.rewired(w, rng)
    assert ((rewired > 0).sum(axis=1) == (w > 0).sum(axis=1)).all()


def test_modularity_beats_rewired(blocks):
    """The planted partition scores above a rewired graph."""
    w, truth = blocks
    labels = np.append(truth, 0)
    rng = np.random.default_rng(1)
    q = communities.modularity(w, labels)
    rewired = communities.rewired(w, rng)
    q_null = communities.modularity(
        rewired, communities.leiden(rewired, seed=0)
    )
    assert q > q_null
