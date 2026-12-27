"""Rolling-origin joins and ranking metrics.

A join is a user's first action in a subreddit in month t + 1 with no
action there from January to t. Candidates are the subreddits the user
has not used from January to t. Every score and metric uses months up
to t only.
"""

import numpy as np
import polars as pl
import scipy.sparse as sp
from scipy import stats


def next_month(month, months):
    """Return the month after ``month`` in the study list."""
    return months[months.index(month) + 1]


def origin_sets(inter, n_users, n_subs, origin, months, min_actions=1):
    """Return history, origin-month and join matrices for one origin.

    Parameters
    ----------
    inter : polars.DataFrame
        Columns ``user_id``, ``sub_id`` and ``month``.
    n_users, n_subs : int
        Matrix shape.
    origin : str
        Month t.
    months : list of str
        Study months in order.
    min_actions : int
        Smallest number of actions in t + 1 for a join; values above 1
        need ``n_comments`` and ``n_posts`` columns.

    Returns
    -------
    history, current, joins : scipy.sparse.csr_matrix
        Boolean user-by-subreddit matrices: any action from January to
        t, any action in t, and joins in t + 1.
    """
    seen = months[: months.index(origin) + 1]
    target = next_month(origin, months)

    def matrix(frame):
        """Return the boolean user-by-subreddit matrix of ``frame``."""
        pairs = frame.select("user_id", "sub_id").unique()
        return sp.csr_matrix(
            (
                np.ones(pairs.height, dtype=bool),
                (pairs["user_id"].to_numpy(), pairs["sub_id"].to_numpy()),
            ),
            shape=(n_users, n_subs),
        )

    history = matrix(inter.filter(pl.col("month").is_in(seen)))
    current = matrix(inter.filter(pl.col("month") == origin))
    later = inter.filter(pl.col("month") == target)
    if min_actions > 1:
        later = later.filter(
            pl.col("n_comments") + pl.col("n_posts") >= min_actions
        )
    after = matrix(later)
    joins = after > history
    return history, current, joins.tocsr()


def user_metrics(scores, candidates, positives, k=10):
    """Return per-user AUC and recall at k over the candidates.

    Parameters
    ----------
    scores : numpy.ndarray
        Users by subreddits.
    candidates, positives : numpy.ndarray
        Boolean masks of the same shape; positives must be candidates.
    k : int
        Cut-off for recall.

    Returns
    -------
    auc, recall, ndcg : numpy.ndarray
        One value per user. Ties count half in the AUC, so a user whose
        candidates all score the same gets AUC 0.5. NDCG at k uses
        binary gains.
    """
    masked = np.where(candidates, scores, -np.inf)
    ranks = stats.rankdata(masked, axis=1)  # ascending, ties averaged
    n_out = (~candidates).sum(axis=1)
    ranks = ranks - n_out[:, None]  # ranks among candidates only
    n_pos = positives.sum(axis=1)
    n_neg = candidates.sum(axis=1) - n_pos
    rank_sum = np.where(positives, ranks, 0.0).sum(axis=1)
    auc = (rank_sum - n_pos * (n_pos + 1) / 2) / (n_pos * n_neg)

    # Top k by score; random tie-breaking would add noise, so ties are
    # broken by subreddit id, which is fixed and unrelated to joins.
    top = np.argsort(-masked, axis=1, kind="stable")[:, :k]
    hits = np.take_along_axis(positives, top, axis=1).sum(axis=1)
    recall = hits / n_pos
    discount = 1.0 / np.log2(np.arange(2, k + 2))
    gains = np.take_along_axis(positives, top, axis=1) @ discount
    ideal = np.cumsum(discount)[np.minimum(n_pos, k) - 1]
    ndcg = gains / ideal
    return auc, recall, ndcg


def paired_bootstrap(diff, reps=1000, rng=None, batch=100):
    """Return the mean difference, its 95% interval and a p-value.

    Resamples users with replacement. The two-sided p-value is twice
    the smaller share of resampled means on either side of zero.
    """
    rng = np.random.default_rng(rng)
    diff = np.asarray(diff, dtype=float)
    n = diff.size
    means = []
    for start in range(0, reps, batch):
        size = min(batch, reps - start)
        idx = rng.integers(0, n, size=(size, n))
        means.append(diff[idx].mean(axis=1))
    means = np.concatenate(means)
    low, high = np.percentile(means, [2.5, 97.5])
    share = min((means <= 0).mean(), (means >= 0).mean())
    p = min(1.0, 2 * max(share, 1 / reps))
    return float(diff.mean()), float(low), float(high), float(p)


def holm(pvalues):
    """Return Holm-adjusted p-values."""
    p = np.asarray(pvalues, dtype=float)
    order = np.argsort(p)
    m = p.size
    adjusted = np.empty(m)
    running = 0.0
    for rank, idx in enumerate(order):
        running = max(running, (m - rank) * p[idx])
        adjusted[idx] = min(1.0, running)
    return adjusted
