"""Bipartite configuration model (BiCM) and its validated projection.

The BiCM (Saracco et al. 2015, Scientific Reports 5:10595; Saracco et
al. 2017, New Journal of Physics 19:053022) is the maximum-entropy
model of a bipartite graph that keeps every node's expected degree. A
user u and a subreddit s are linked with probability

    p_us = x_u y_s / (1 + x_u y_s).

Users with the same degree share x, so the fit has one unknown per
distinct user degree and one per subreddit. Under the model, the
number of users two subreddits share, V_ij, is a sum of independent
Bernoulli variables with probabilities p_ui p_uj, a Poisson-binomial
variable. Its mean, variance and third central moment are matrix
products over the degree classes, and its upper tail is approximated
with the refined normal approximation (Volkova 1996; Hong 2013), with
log p-values so that very small values do not underflow. Pairs are
kept when they pass Benjamini-Hochberg at level q, the procedure Neal
(2014) uses for the stochastic degree sequence model.
"""

import warnings

import numpy as np
from scipy import stats


def fit_bicm(user_degree_hist, sub_degree, tol=1e-12, max_iter=100_000):
    """Fit the grouped BiCM by fixed-point iteration.

    Parameters
    ----------
    user_degree_hist : numpy.ndarray
        Number of users at each degree; index k holds users of degree
        k (index 0 is ignored).
    sub_degree : numpy.ndarray
        Number of users of each subreddit.
    tol : float
        Largest allowed relative error in any expected degree.
    max_iter : int
        Iteration limit.

    Returns
    -------
    dict
        ``k`` (user degree classes), ``n`` (users per class), ``p``
        (link probability per class and subreddit, shape classes by
        subreddits), ``max_rel_error`` (largest relative error in
        the expected degrees), ``iterations`` and ``converged``.

    Warns
    -----
    RuntimeWarning
        If the iteration limit is reached before convergence.
    """
    hist = np.asarray(user_degree_hist, dtype=float)
    d = np.asarray(sub_degree, dtype=float)
    n_subs = len(d)
    k_all = np.nonzero(hist)[0]
    k_all = k_all[k_all > 0]
    full = k_all == n_subs
    k = k_all[~full].astype(float)
    n = hist[k.astype(int)]
    n_full = hist[n_subs] if full.any() else 0.0
    d_free = d - n_full  # users in every subreddit are certain links

    x = k / np.sqrt(d_free.sum())
    y = d_free / np.sqrt(d_free.sum())
    converged, iteration = False, 0
    while iteration < max_iter:
        iteration += 1
        xy = np.outer(x, y)
        x_new = k / (y / (1.0 + xy)).sum(axis=1)
        xy = np.outer(x_new, y)
        y_new = d_free / ((n * x_new)[:, None] / (1.0 + xy)).sum(axis=0)
        done = np.allclose(x_new, x, rtol=tol, atol=0) and np.allclose(
            y_new, y, rtol=tol, atol=0
        )
        x, y = x_new, y_new
        if done:
            converged = True
            break
    if not converged:
        warnings.warn(
            f"BiCM fit stopped after {max_iter} iterations without "
            f"reaching rtol={tol}",
            RuntimeWarning,
            stacklevel=2,
        )
    xy = np.outer(x, y)
    p = xy / (1.0 + xy)
    if n_full:
        k = np.append(k, n_subs)
        n = np.append(n, n_full)
        p = np.vstack([p, np.ones(n_subs)])
    user_err = np.abs(p.sum(axis=1) - k) / k
    sub_err = np.abs((n[:, None] * p).sum(axis=0) - d) / np.maximum(d, 1)
    return {
        "k": k,
        "n": n,
        "p": p,
        "max_rel_error": float(max(user_err.max(), sub_err.max())),
        "iterations": iteration,
        "converged": converged,
    }


def pair_moments(fit):
    """Return mean, variance and third central moment of V_ij.

    For each pair, with q_u = p_ui p_uj summed over users,
    mean = sum q, variance = sum q(1 - q) and third central moment =
    sum q(1 - q)(1 - 2q), each a matrix product over degree classes.
    """
    p, n = fit["p"], fit["n"][:, None]
    s1 = p.T @ (n * p)
    s2 = (p**2).T @ (n * p**2)
    s3 = (p**3).T @ (n * p**3)
    mean = s1
    var = s1 - s2
    third = s1 - 3 * s2 + 2 * s3
    return mean, var, third


def log_pvalues(observed, mean, var, third, return_fallback=False):
    """Return log P(V >= observed) by the refined normal approximation.

    Uses a continuity correction. Where the skew-corrected tail is not
    a valid probability (far in the tail), the plain normal tail is
    used; such pairs are far beyond any significance cut-off. With
    ``return_fallback``, also return the mask of pairs that used it.
    """
    sd = np.sqrt(np.maximum(var, 1e-300))
    z = (observed - 0.5 - mean) / sd
    gamma = third / sd**3
    sf = stats.norm.sf(z) - gamma * (1 - z**2) * stats.norm.pdf(z) / 6.0
    log_normal = stats.norm.logsf(z)
    use_refined = (sf > 1e-300) & (sf <= 1.0)
    out = np.where(use_refined, np.log(np.clip(sf, 1e-300, 1.0)), log_normal)
    out = np.minimum(out, 0.0)
    if return_fallback:
        return out, ~use_refined
    return out


def benjamini_hochberg(log_p, q):
    """Return a mask of tests that pass Benjamini-Hochberg at level q.

    Works on log p-values so that tiny p-values keep their order.
    """
    log_p = np.asarray(log_p, dtype=float)
    m = log_p.size
    order = np.argsort(log_p)
    ranks = np.arange(1, m + 1)
    passes = log_p[order] <= np.log(q * ranks / m)
    keep = np.zeros(m, dtype=bool)
    if passes.any():
        last = np.nonzero(passes)[0].max()
        keep[order[: last + 1]] = True
    return keep


def validated_projection(cooc, fit, q=0.05):
    """Test every subreddit pair and return the validated edges.

    Parameters
    ----------
    cooc : numpy.ndarray
        Shared-user counts (square, symmetric).
    fit : dict
        Output of :func:`fit_bicm` for the same users.
    q : float
        Benjamini-Hochberg false discovery rate.

    Returns
    -------
    dict
        ``i``, ``j`` (pair indices, i < j), ``observed``, ``expected``,
        ``log_p``, ``normal_tail`` (the plain normal tail was used),
        ``keep`` (passes BH) and ``log_lift`` (log(observed /
        expected)).
    """
    mean, var, third = pair_moments(fit)
    i, j = np.triu_indices(cooc.shape[0], k=1)
    obs = cooc[i, j].astype(float)
    log_p, fallback = log_pvalues(
        obs, mean[i, j], var[i, j], third[i, j], return_fallback=True
    )
    keep = benjamini_hochberg(log_p, q)
    with np.errstate(divide="ignore"):
        lift = np.log(obs / mean[i, j])
    return {
        "i": i,
        "j": j,
        "observed": obs,
        "expected": mean[i, j],
        "log_p": log_p,
        "normal_tail": fallback,
        "keep": keep,
        "log_lift": lift,
    }
