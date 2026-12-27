"""Tests for the grouped BiCM and its validated projection."""

import numpy as np
import pytest

from redditnet.bicm import (
    benjamini_hochberg,
    fit_bicm,
    log_pvalues,
    pair_moments,
    validated_projection,
)


@pytest.fixture(scope="module")
def graph():
    """Return a random bipartite graph with heterogeneous degrees."""
    rng = np.random.default_rng(3)
    users, subs = 3000, 20
    weight = rng.pareto(1.5, subs) + 0.2
    activity = rng.pareto(1.2, users) + 0.3
    prob = np.clip(np.outer(activity, weight) / 12, 0, 0.95)
    b = (rng.random((users, subs)) < prob).astype(int)
    b[0, :] = 1  # one user in every subreddit
    b = b[b.sum(axis=1) > 0]
    return b


def fitted(b):
    """Fit the BiCM to an incidence matrix."""
    hist = np.bincount(b.sum(axis=1), minlength=b.shape[1] + 1)
    return fit_bicm(hist, b.sum(axis=0))


def expand(fit, b):
    """Return the per-user probability matrix from the grouped fit."""
    index = {int(k): i for i, k in enumerate(fit["k"])}
    return fit["p"][[index[int(k)] for k in b.sum(axis=1)]]


def test_fit_reproduces_degrees(graph):
    """Expected degrees equal observed degrees for users and subs."""
    fit = fitted(graph)
    assert fit["max_rel_error"] < 1e-8
    p = expand(fit, graph)
    assert np.allclose(p.sum(axis=0), graph.sum(axis=0), rtol=1e-8)


def test_moments_match_brute_force(graph):
    """Grouped moments equal sums over individual users."""
    fit = fitted(graph)
    mean, var, third = pair_moments(fit)
    p = expand(fit, graph)
    q = p[:, 2] * p[:, 5]
    assert np.isclose(mean[2, 5], q.sum())
    assert np.isclose(var[2, 5], (q * (1 - q)).sum())
    assert np.isclose(third[2, 5], (q * (1 - q) * (1 - 2 * q)).sum())


def exact_tail(probs, v):
    """Exact P(X >= v) for a Poisson-binomial by dynamic programming."""
    pmf = np.zeros(len(probs) + 1)
    pmf[0] = 1.0
    for p in probs:
        pmf[1:] = pmf[1:] * (1 - p) + pmf[:-1] * p
        pmf[0] *= 1 - p
    return pmf[v:].sum()


@pytest.mark.parametrize("extra", [0, 5, 15, 30])
def test_pvalues_match_exact_tail(extra):
    """The refined normal tail is within 20% of the exact tail."""
    rng = np.random.default_rng(1)
    probs = rng.beta(0.5, 8, 4000)
    mean = probs.sum()
    var = (probs * (1 - probs)).sum()
    third = (probs * (1 - probs) * (1 - 2 * probs)).sum()
    v = int(np.ceil(mean)) + extra
    exact = exact_tail(probs, v)
    approx = np.exp(log_pvalues(np.array([v]), mean, var, third))[0]
    assert approx == pytest.approx(exact, rel=0.2)


def test_benjamini_hochberg():
    """BH keeps the step-up set and works on log p-values."""
    p = np.array([0.001, 0.008, 0.039, 0.041, 0.042, 0.06, 0.074, 0.205])
    keep = benjamini_hochberg(np.log(p), q=0.05)
    assert keep.tolist() == [True, True] + [False] * 6


def test_projection_finds_planted_overlap():
    """Two subreddits that share many extra users form a kept edge."""
    rng = np.random.default_rng(5)
    b = (rng.random((5000, 12)) < 0.1).astype(int)
    b[:400, 0] = 1
    b[:400, 1] = 1
    b = b[b.sum(axis=1) > 0]
    fit = fitted(b)
    res = validated_projection(b.T @ b, fit, q=0.05)
    pair = np.nonzero((res["i"] == 0) & (res["j"] == 1))[0][0]
    assert res["keep"][pair]
    assert res["log_lift"][pair] > 0
    assert res["keep"].sum() < 10


def test_matches_nemtropy(graph):
    """Probabilities agree with NEMtropy's BiCM solver."""
    nemtropy = pytest.importorskip("NEMtropy")
    b = graph[graph.sum(axis=1) < graph.shape[1]]  # NEMtropy needs k < n
    model = nemtropy.BipartiteGraph(biadjacency=b)
    model.solve_tool(
        # Fixed point needs no linear solve, so it avoids the singular
        # Jacobian that Newton meets under newer numpy builds.
        method="fixed-point",
        initial_guess="degrees",
        tol=1e-14,
        eps=1e-14,
        max_steps=5000,
        print_error=False,
    )
    ours = expand(fitted(b), b)
    theirs = np.asarray(model.get_bicm_matrix())
    assert np.abs(ours - theirs).max() < 1e-6


def test_warns_when_not_converged(graph):
    """The fit warns and says so when it hits the iteration limit."""
    hist = np.bincount(graph.sum(axis=1), minlength=graph.shape[1] + 1)
    with pytest.warns(RuntimeWarning, match="without"):
        fit = fit_bicm(hist, graph.sum(axis=0), max_iter=1)
    assert not fit["converged"]
    assert fitted(graph)["converged"]


def test_normal_tail_fallback_is_flagged():
    """Pairs far in the tail are marked as using the normal tail."""
    mean = np.array([10.0, 10.0])
    var = np.array([9.0, 9.0])
    third = np.array([8.0, 8.0])
    log_p, fallback = log_pvalues(
        np.array([12.0, 400.0]), mean, var, third, return_fallback=True
    )
    assert fallback.tolist() == [False, True]
    assert log_p[1] < log_p[0] < 0
