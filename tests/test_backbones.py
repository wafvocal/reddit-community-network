"""Tests for the five RQ2 backbones."""

import numpy as np
import pytest

from redditnet import backbones


@pytest.fixture
def network():
    """Return counts for a random graph with one planted pair."""
    rng = np.random.default_rng(7)
    users, subs = 3000, 30
    prob = np.clip(
        np.outer(rng.pareto(1.2, users) + 0.3, rng.pareto(1.5, subs) + 0.2)
        / 12,
        0,
        0.9,
    )
    b = (rng.random((users, subs)) < prob).astype(int)
    # Users 0-799 all use subreddits 3 and 4: a pair far above chance.
    b[:800, [3, 4]] = 1
    b = b[b.sum(axis=1) > 0]
    cooc = b.T @ b
    hist = np.bincount(b.sum(axis=1), minlength=subs + 1)
    return cooc, b.sum(axis=0), hist


def test_shapes_and_symmetry(network):
    """Backbones are square, symmetric, non-negative, zero diagonal."""
    out = backbones.build_all(*network)
    assert set(out) == set(backbones.METHODS)
    for name, w in out.items():
        assert w.shape == (30, 30), name
        assert np.allclose(w, w.T), name
        assert (w >= 0).all(), name
        assert not np.diag(w).any(), name


def test_planted_pair_kept(network):
    """The validated backbones keep the planted pair."""
    cooc, degree, hist = network
    for name in ("bicm", "noise_corrected", "disparity"):
        w = backbones.build_all(cooc, degree, hist)[name]
        assert w[3, 4] > 0, name


def test_v0_inverted_is_the_complement(network):
    """The v0 control holds exactly the pairs disparity drops."""
    cooc, degree, hist = network
    out = backbones.build_all(cooc, degree, hist)
    linked = cooc.astype(bool)
    np.fill_diagonal(linked, False)
    kept, inverted = out["disparity"] > 0, out["v0_inverted"] > 0
    assert not (kept & inverted).any()
    assert ((kept | inverted) == linked).all()


def test_cosine_range(network):
    """Cosine weights lie in [0, 1] and cover every linked pair."""
    cooc, degree, _ = network
    w = backbones.cosine(cooc, degree)
    assert w.max() <= 1.0 + 1e-12
    off = ~np.eye(30, dtype=bool)
    assert ((w > 0) == (cooc > 0))[off].all()
