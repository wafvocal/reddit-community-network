"""Tests for inequality and tail fits."""

import numpy as np
import pytest

from redditnet.tails import fit_tail, gini, gini_interval, top_share


def test_gini_extremes():
    """Equal values give 0; one holder of everything gives 1 - 1/n."""
    assert gini(np.ones(100)) == pytest.approx(0.0)
    x = np.zeros(100)
    x[0] = 5
    assert gini(x) == pytest.approx(0.99)


def test_gini_interval_contains_estimate():
    """The bootstrap interval brackets the point estimate."""
    rng = np.random.default_rng(0)
    x = rng.pareto(1.5, 5000) + 1
    g, low, high = gini_interval(x, n_boot=50)
    assert low <= g <= high


def test_top_share():
    """The top 10% of 1..10 hold 10 of 55."""
    assert top_share(np.arange(1, 11), 0.1) == pytest.approx(10 / 55)


def test_fit_recovers_alpha():
    """A discrete power law with alpha 2.5 is recovered within 0.1."""
    rng = np.random.default_rng(2)
    u = rng.random(20000)
    x = np.floor(5 * (1 - u) ** (-1 / 1.5)).astype(int)
    out = fit_tail(x)
    assert out["alpha"] == pytest.approx(2.5, abs=0.1)
    assert out["R_vs_exponential"] > 0
