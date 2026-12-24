"""The five backbones compared in RQ2, as dense weight matrices.

Each function takes the shared-user counts of one network and returns
a symmetric ``n_subs`` by ``n_subs`` array with a zero diagonal. A
zero entry means the pair is not in the backbone; a positive entry is
the edge weight used to score candidate subreddits.

- ``bicm``: pairs that pass the BiCM test (Saracco et al., 2017),
  weighted by log(observed / expected).
- ``noise_corrected``: the noise-corrected backbone of Coscia and
  Neffke (2017), weighted by its transformed lift.
- ``disparity``: the disparity filter of Serrano et al. (2009) on the
  shared-user counts, weighted by those counts.
- ``cosine``: every pair, weighted by cosine similarity of the
  subreddits' user sets; no null model.
- ``v0_inverted``: the v0 filter, which keeps the edges the disparity
  filter rejects. It is a known-bad control.
"""

import numpy as np
import scipy.sparse as sp
from scipy import stats

from redditnet.backbone import disparity_pvalues
from redditnet.bicm import fit_bicm, validated_projection

METHODS = ("bicm", "noise_corrected", "disparity", "cosine", "v0_inverted")


def _symmetric(n, i, j, values):
    """Return a dense symmetric matrix with ``values`` at (i, j)."""
    out = np.zeros((n, n))
    out[i, j] = values
    out[j, i] = values
    return out


def bicm(cooc, sub_degree, user_degree_hist, q=0.05):
    """Return the BiCM-validated backbone weighted by log-lift."""
    fit = fit_bicm(user_degree_hist, sub_degree)
    res = validated_projection(cooc, fit, q=q)
    keep = res["keep"] & (res["log_lift"] > 0)
    return _symmetric(
        cooc.shape[0], res["i"][keep], res["j"][keep], res["log_lift"][keep]
    )


def noise_corrected(cooc, delta=1.64):
    """Return the noise-corrected backbone of Coscia and Neffke (2017).

    Follows the authors' reference code for undirected networks. An
    edge is kept when its transformed lift exceeds ``delta`` standard
    deviations above zero (one-tailed 0.05 by default).

    Parameters
    ----------
    cooc : numpy.ndarray
        Shared-user counts; the diagonal is ignored.
    delta : float
        Number of standard deviations.

    Returns
    -------
    numpy.ndarray
        Kept edges weighted by the transformed lift, in (0, 1).
    """
    w = np.asarray(cooc, dtype=float).copy()
    np.fill_diagonal(w, 0.0)
    n_subs = w.shape[0]
    i, j = np.triu_indices(n_subs, k=1)
    nij = w[i, j]
    strength = w.sum(axis=1)
    ni, nj, n = strength[i], strength[j], strength.sum()
    ok = (nij > 0) & (ni > 0) & (nj > 0)
    i, j, nij, ni, nj = i[ok], j[ok], nij[ok], ni[ok], nj[ok]

    kappa = n / (ni * nj)
    score = (kappa * nij - 1) / (kappa * nij + 1)
    prior_mean = ni * nj / n**2
    prior_var = ni * nj * (n - ni) * (n - nj) / (n**4 * (n - 1))
    alpha_prior = prior_mean**2 / prior_var * (1 - prior_mean) - prior_mean
    beta_prior = prior_mean / prior_var * (1 - prior_mean**2) - (
        1 - prior_mean
    )
    alpha_post = alpha_prior + nij
    beta_post = n - nij + beta_prior
    p = alpha_post / (alpha_post + beta_post)
    var_nij = p * (1 - p) * n
    d = 1.0 / (ni * nj) - n * (ni + nj) / (ni * nj) ** 2
    var_score = var_nij * (2 * (kappa + nij * d) / (kappa * nij + 1) ** 2) ** 2
    keep = score - delta * np.sqrt(var_score) > 0
    return _symmetric(n_subs, i[keep], j[keep], score[keep])


def disparity(cooc, alpha=0.05):
    """Return the disparity-filter backbone weighted by shared users."""
    w = np.asarray(cooc, dtype=float).copy()
    np.fill_diagonal(w, 0.0)
    pvals = sp.csr_matrix(disparity_pvalues(sp.csr_matrix(w)))
    # Kept when significant from at least one endpoint.
    best = pvals.minimum(pvals.T).toarray()
    keep = (w > 0) & (best < alpha)
    return np.where(keep, w, 0.0)


def v0_inverted(cooc, alpha=0.05):
    """Return the edges the disparity filter rejects (the v0 bug)."""
    w = np.asarray(cooc, dtype=float).copy()
    np.fill_diagonal(w, 0.0)
    kept = disparity(cooc, alpha) > 0
    return np.where((w > 0) & ~kept, w, 0.0)


def cosine(cooc, sub_degree):
    """Return cosine similarity of user sets for every pair."""
    d = np.sqrt(np.asarray(sub_degree, dtype=float))
    with np.errstate(divide="ignore", invalid="ignore"):
        out = np.asarray(cooc, dtype=float) / np.outer(d, d)
    out = np.nan_to_num(out, nan=0.0, posinf=0.0)
    np.fill_diagonal(out, 0.0)
    return out


def build_all(cooc, sub_degree, user_degree_hist, q=0.05, alpha=0.05):
    """Return every backbone of one network, keyed by method name."""
    return {
        "bicm": bicm(cooc, sub_degree, user_degree_hist, q=q),
        "noise_corrected": noise_corrected(cooc, delta=stats.norm.isf(alpha)),
        "disparity": disparity(cooc, alpha=alpha),
        "cosine": cosine(cooc, sub_degree),
        "v0_inverted": v0_inverted(cooc, alpha=alpha),
    }
