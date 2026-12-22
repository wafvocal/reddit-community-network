"""Binary user-subreddit incidence and subreddit co-occurrence.

The incidence matrix B has one row per user and one column per
subreddit, with B[u, s] = 1 when user u acted (commented or posted) in
subreddit s during the chosen months. Its projection C = B^T B counts,
for every pair of subreddits, the users they share; the diagonal holds
each subreddit's number of users.
"""

import numpy as np
import polars as pl
import scipy.sparse as sp


def incidence(interactions, n_users, n_subs, months=None):
    """Return the binary user-by-subreddit matrix for some months.

    Parameters
    ----------
    interactions : polars.DataFrame
        Columns ``user_id``, ``sub_id`` and ``month``.
    n_users, n_subs : int
        Matrix shape (all ids, so every month shares the same rows).
    months : sequence of str, optional
        Months to include; all when omitted.

    Returns
    -------
    scipy.sparse.csr_matrix
        ``int32`` matrix of ones; users with no action are empty rows.
    """
    frame = interactions
    if months is not None:
        frame = frame.filter(pl.col("month").is_in(list(months)))
    pairs = frame.select("user_id", "sub_id").unique()
    rows = pairs["user_id"].to_numpy()
    cols = pairs["sub_id"].to_numpy()
    data = np.ones(len(rows), dtype=np.int32)
    return sp.csr_matrix((data, (rows, cols)), shape=(n_users, n_subs))


def cooccurrence(matrix):
    """Return the subreddit-by-subreddit shared-user counts.

    Parameters
    ----------
    matrix : scipy.sparse matrix
        Binary incidence (users by subreddits).

    Returns
    -------
    numpy.ndarray
        Dense ``int64`` array; entry (i, j) counts users active in both
        i and j, and the diagonal counts each subreddit's users.
    """
    product = matrix.T.astype(np.int64) @ matrix.astype(np.int64)
    return np.asarray(product.todense())


def degrees(matrix):
    """Return user degrees and subreddit degrees of an incidence matrix.

    Only users with at least one subreddit are returned.
    """
    users = np.asarray(matrix.sum(axis=1)).ravel()
    subs = np.asarray(matrix.sum(axis=0)).ravel()
    return users[users > 0], subs
