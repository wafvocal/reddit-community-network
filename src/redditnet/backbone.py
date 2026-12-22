"""Backbone extraction for weighted, undirected networks.

The disparity filter follows Serrano, Boguna and Vespignani (2009),
PNAS 106(16), 6483-6488, doi:10.1073/pnas.0808904106. For an edge
between i and j with normalised weight p_ij = w_ij / s_i, the
probability of a weight at least this large under the null of
uniform random allocation of s_i over k_i edges is

    alpha_ij = (1 - p_ij) ** (k_i - 1)

An edge is kept when alpha_ij < alpha for at least one endpoint.
The v0 notebook computed 1 - (1 - p_ij) ** (k_i - 1), which keeps
the weakest edges instead; ``test_backbone.py`` guards against it.
"""

import numpy as np
import scipy.sparse as sp


def disparity_pvalues(weights):
    """Return the disparity-filter p-value of each edge, per endpoint.

    Parameters
    ----------
    weights : scipy.sparse matrix
        Symmetric non-negative weight matrix with a zero diagonal.

    Returns
    -------
    scipy.sparse.coo_matrix
        Same pattern as ``weights``. Entry (i, j) is alpha_ij seen
        from node i. Nodes with a single edge get 1.0, so their edge
        is judged only from the other endpoint.
    """
    coo = sp.coo_matrix(weights)
    coo.eliminate_zeros()
    degree = np.diff(sp.csr_matrix(coo).indptr)
    strength = np.asarray(coo.sum(axis=1)).ravel()
    k = degree[coo.row]
    p = coo.data / strength[coo.row]
    alpha = np.ones_like(p)
    many = k > 1
    alpha[many] = np.power(1.0 - p[many], k[many] - 1)
    return sp.coo_matrix((alpha, (coo.row, coo.col)), shape=coo.shape)


def disparity_filter(weights, alpha=0.05):
    """Keep the edges that are significant for at least one endpoint.

    Parameters
    ----------
    weights : scipy.sparse matrix
        Symmetric non-negative weight matrix with a zero diagonal.
    alpha : float
        Significance level.

    Returns
    -------
    scipy.sparse.csr_matrix
        Symmetric matrix holding the original weights of kept edges.
    """
    coo = sp.coo_matrix(weights)
    coo.eliminate_zeros()
    pvals = disparity_pvalues(coo)
    keep = pvals.data < alpha
    kept = sp.csr_matrix(
        (coo.data[keep], (coo.row[keep], coo.col[keep])), shape=coo.shape
    )
    return kept.maximum(kept.T).tocsr()
