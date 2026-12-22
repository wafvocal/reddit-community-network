"""Tests for the disparity-filter backbone."""

import numpy as np
import scipy.sparse as sp

from redditnet.backbone import disparity_filter, disparity_pvalues


def star_with_one_strong_edge(n_weak=40, strong=30.0, weak=1.0):
    """Hub 0 with one heavy edge to node 1 and many light edges."""
    n = n_weak + 2
    dense = np.zeros((n, n))
    dense[0, 1] = dense[1, 0] = strong
    for leaf in range(2, n):
        dense[0, leaf] = dense[leaf, 0] = weak
    return sp.csr_matrix(dense)


def test_keeps_the_strong_edge_and_drops_the_weak_ones():
    """The heavy hub edge is kept and the light ones are dropped."""
    kept = disparity_filter(star_with_one_strong_edge(), alpha=0.05)
    assert kept[0, 1] == 30.0
    assert kept[0, 2:].nnz == 0


def test_result_is_symmetric():
    """The kept-edge matrix is symmetric."""
    kept = disparity_filter(star_with_one_strong_edge(), alpha=0.05)
    assert (kept != kept.T).nnz == 0


def test_pvalue_matches_closed_form():
    """The p-value equals (1 - p) ** (k - 1) for the hub edge."""
    weights = star_with_one_strong_edge(n_weak=40)
    pvals = disparity_pvalues(weights).tocsr()
    k, s = 41, 30.0 + 40 * 1.0
    expected = (1 - 30.0 / s) ** (k - 1)
    assert np.isclose(pvals[0, 1], expected)


def test_v0_formula_would_have_kept_only_weak_edges():
    """Regression guard for the inverted test in the v0 notebook."""
    weights = star_with_one_strong_edge()
    pvals = disparity_pvalues(weights).tocsr()
    v0 = 1 - pvals[0, 1]
    assert v0 > 0.05  # v0 dropped the strongest edge
    assert pvals[0, 1] < 0.05  # the correct test keeps it
