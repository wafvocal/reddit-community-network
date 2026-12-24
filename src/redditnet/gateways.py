"""Gateway edges: moves from one subreddit to a new one (RQ3).

For an origin month t, a move A to B is a user active in A at t who
joins B in t + 1. Under a null in which joins ignore where users were
active, the expected number of movers is

    E[A, B] = (users active in A at t) x (joins of B) / (active users)

counting only users active at t (the ``size`` null, as registered).
That null ignores that active users join more subreddits, so the
``activity`` null spreads each user's own joins over subreddits in
proportion to their share of all joins:

    E[A, B] = (joins by users active in A) x (joins of B) / (all joins)

Each pair gets a one-tailed Poisson test, and the p-values get a
Benjamini-Hochberg correction. An edge is a gateway when it passes
and at least ``min_movers`` users moved.
"""

import numpy as np
from scipy import stats

from redditnet.bicm import benjamini_hochberg


def gateway_test(
    current, joins, q=0.05, min_movers=20, null="size", test="poisson"
):
    """Return observed and expected movers and the gateway decision.

    Parameters
    ----------
    current : scipy.sparse matrix
        Boolean users by subreddits: active at t.
    joins : scipy.sparse matrix
        Boolean users by subreddits: joins in t + 1.
    q : float
        Benjamini-Hochberg false discovery rate.
    min_movers : int
        Smallest number of movers for a gateway.
    null : {"size", "activity"}
        Expected-count model (see the module docstring).
    test : {"poisson", "hypergeometric"}
        Tail test. The hypergeometric test is the exact version of the
        size null: of the active users, ``in A`` are drawn and the
        joiners of B are the successes. It applies to the size null
        only.

    Returns
    -------
    dict
        Square arrays ``observed``, ``expected``, ``log_p`` and
        ``gateway`` (bool), indexed [A, B]. The diagonal is never a
        gateway, since nobody joins a subreddit they were active in.
    """
    active = np.asarray(current.sum(axis=1)).ravel() > 0
    cur = current[active].astype(np.int64)
    jn = joins[active].astype(np.int64)
    observed = (cur.T @ jn).toarray().astype(float)
    in_a = np.asarray(cur.sum(axis=0)).ravel().astype(float)
    joins_b = np.asarray(jn.sum(axis=0)).ravel().astype(float)
    if null == "size":
        expected = np.outer(in_a, joins_b) / active.sum()
    elif null == "activity":
        per_user = np.asarray(jn.sum(axis=1)).ravel().astype(float)
        joins_by_a = cur.T @ per_user
        expected = np.outer(joins_by_a, joins_b) / joins_b.sum()
    else:
        raise ValueError(f"unknown null: {null}")

    if test == "poisson":
        # P(X >= observed) for X ~ Poisson(expected).
        log_p = stats.poisson.logsf(observed - 1, expected)
    elif test == "hypergeometric" and null == "size":
        total = int(active.sum())
        log_p = stats.hypergeom.logsf(
            observed - 1, total, in_a[:, None], joins_b[None, :]
        )
    else:
        raise ValueError(f"unsupported test: {test} with null {null}")
    off = ~np.eye(len(in_a), dtype=bool) & (expected > 0)
    keep = np.zeros_like(off)
    keep[off] = benjamini_hochberg(log_p[off], q)
    gateway = keep & (observed >= min_movers)
    return {
        "observed": observed,
        "expected": expected,
        "log_p": np.where(off, log_p, 0.0),
        "gateway": gateway,
    }


def gateway_score(gateway, labels):
    """Count each subreddit's gateway out-links into other communities.

    Parameters
    ----------
    gateway : numpy.ndarray
        Boolean [A, B] gateway matrix, possibly summed over origins.
    labels : numpy.ndarray
        Community of each subreddit.

    Returns
    -------
    numpy.ndarray
        Number of B outside A's community with a gateway A to B.
    """
    other = labels[:, None] != labels[None, :]
    return (np.asarray(gateway, dtype=bool) & other).sum(axis=1)
