"""Subreddit recommenders and gateway-aware re-ranking (RQ5).

Every function here takes a training matrix built from the training
months only, so no statistic can see the month being predicted:

- ``split`` builds the training incidence, the target-month joins and
  the eligible users from an explicit list of training months;
- ``structure`` builds the BiCM backbone, its consensus partition and
  the gateway edges from the training months alone (moves between the
  last two training months);
- the four models (popularity, item kNN, EASE, RP3beta) are fitted on
  the training incidence;
- ``gateway_mmr`` re-ranks a model's top candidates towards
  subreddits outside the user's home community that a gateway edge
  leads to.
"""

import numpy as np
import polars as pl
import scipy.sparse as sp

from redditnet import communities as cm
from redditnet.backbones import bicm
from redditnet.gateways import gateway_test
from redditnet.network import cooccurrence, degrees, incidence

# Equal tuning budget: six settings per tuned model.
GRIDS = {
    "popularity": [{}],
    "item_knn": [{"k": k} for k in (10, 25, 50, 100, 200, 499)],
    "ease": [{"l2": c} for c in (0.001, 0.003, 0.01, 0.03, 0.1, 0.3)],
    "rp3beta": [
        {"alpha": a, "beta": b} for a in (0.5, 1.0) for b in (0.0, 0.25, 0.5)
    ],
}


def split(inter, n_users, n_subs, train_months, target, min_train=2):
    """Return the training matrix, target joins and eligible users.

    Parameters
    ----------
    inter : polars.DataFrame
        Columns ``user_id``, ``sub_id`` and ``month``.
    n_users, n_subs : int
        Matrix shape.
    train_months : list of str
        Months the models may see.
    target : str
        Month whose joins are predicted; must not be in
        ``train_months``.
    min_train : int
        Fewest distinct training subreddits for an eligible user.

    Returns
    -------
    train : scipy.sparse.csr_matrix
        Boolean users by subreddits, any action in ``train_months``.
    joins : scipy.sparse.csr_matrix
        Boolean, first action in ``target`` in a subreddit the user
        never used in training.
    eligible : numpy.ndarray
        User ids with at least ``min_train`` training subreddits and
        at least one join.
    """
    if target in train_months:
        raise ValueError("the target month is a training month")
    # Boolean, not int32: callers negate these matrices.
    train = incidence(inter, n_users, n_subs, train_months).astype(bool)
    after = incidence(inter, n_users, n_subs, [target]).astype(bool)
    train, after = train.tocsr(), after.tocsr()
    joins = (after > train).tocsr()
    breadth = np.asarray(train.sum(axis=1)).ravel()
    n_joins = np.asarray(joins.sum(axis=1)).ravel()
    eligible = np.nonzero((breadth >= min_train) & (n_joins > 0))[0]
    return train, joins, eligible


def structure(inter, n_users, n_subs, train_months, cfg):
    """Return backbone, partition and gateways from training months.

    Gateways use moves from the second-to-last to the last training
    month, so the joins they count are inside the training window.
    """
    matrix = incidence(inter, n_users, n_subs, train_months)
    user_deg, sub_deg = degrees(matrix)
    hist = np.bincount(user_deg[user_deg > 0], minlength=n_subs + 1)
    weights = bicm(
        cooccurrence(matrix), sub_deg, hist, q=cfg["network"]["bh_q"]
    )
    leiden = cfg["network"]["leiden"]
    labels, _ = cm.consensus(weights, leiden["resolution"], leiden["seeds"])

    before, last = train_months[-2], train_months[-1]
    seen = incidence(inter, n_users, n_subs, train_months[:-1]).tocsr()
    current = incidence(inter, n_users, n_subs, [before]).tocsr()
    after = incidence(inter, n_users, n_subs, [last]).tocsr()
    moves = (after > seen).tocsr()
    gw = cfg["gateways"]
    gateway = gateway_test(
        current,
        moves,
        gw["bh_q"],
        gw["min_movers"],
        null=gw["null_for_features"],
    )["gateway"]
    return {"weights": weights, "labels": labels, "gateway": gateway}


def _gram(train):
    """Return the item-by-item co-occurrence counts as floats."""
    x = train.astype(np.float64)
    return (x.T @ x).toarray()


def fit(name, train, params):
    """Return an item weight matrix W, or popularity counts.

    Scores for users with training rows ``X_u`` are ``X_u @ W``; for
    popularity they are the counts, the same for every user.

    Parameters
    ----------
    name : {"popularity", "item_knn", "ease", "rp3beta"}
    train : scipy.sparse.csr_matrix
        Boolean training incidence (users by subreddits).
    params : dict
        One setting from ``GRIDS[name]``.
    """
    if name == "popularity":
        return np.asarray(train.sum(axis=0)).ravel().astype(float)
    if name == "item_knn":
        g = _gram(train)
        norm = np.sqrt(np.diag(g))
        norm[norm == 0] = 1.0
        sim = g / np.outer(norm, norm)
        np.fill_diagonal(sim, 0.0)
        k = params["k"]
        if k < sim.shape[0] - 1:
            # Keep the k most similar neighbours of each target item.
            cut = -np.sort(-sim, axis=0)[k - 1]
            sim = np.where(sim >= cut[None, :], sim, 0.0)
        return sim
    if name == "ease":
        g = _gram(train)
        l2 = params["l2"] * np.mean(np.diag(g))
        p = np.linalg.inv(g + l2 * np.eye(g.shape[0]))
        w = -p / np.diag(p)[None, :]
        np.fill_diagonal(w, 0.0)
        return w
    if name == "rp3beta":
        alpha, beta = params["alpha"], params["beta"]
        x = train.astype(np.float64).tocsr()
        user_deg = np.asarray(x.sum(axis=1)).ravel()
        item_deg = np.asarray(x.sum(axis=0)).ravel()
        user_w = np.zeros_like(user_deg)
        user_w[user_deg > 0] = user_deg[user_deg > 0] ** -alpha
        # Two-step walk item -> user -> item, transition probabilities
        # raised to alpha, then divided by target popularity^beta.
        walk = (x.T @ sp.diags(user_w) @ x).toarray()
        item_w = np.zeros_like(item_deg)
        item_w[item_deg > 0] = item_deg[item_deg > 0] ** -alpha
        w = item_w[:, None] * walk
        pop = np.where(item_deg > 0, item_deg, 1.0) ** beta
        w = w / pop[None, :]
        np.fill_diagonal(w, 0.0)
        return w
    raise ValueError(f"unknown model: {name}")


def score(model, rows):
    """Return dense scores (users by items) for training ``rows``."""
    if model.ndim == 1:
        return np.broadcast_to(model, (rows.shape[0], model.size)).copy()
    return np.asarray(rows.astype(np.float64) @ model)


def home_community(rows, labels):
    """Return each user's home community.

    It is the community holding most of the user's training
    subreddits; ties go to the lower label.
    """
    k = int(labels.max()) + 1
    onehot = sp.csr_matrix(np.eye(k)[labels])
    counts = (rows.astype(np.float64) @ onehot).toarray()
    return counts.argmax(axis=1)


def gateway_mmr(scores, rows, labels, gateway, lam, k=10, pool=50):
    """Re-rank each user's top ``pool`` candidates by gateway MMR.

    The next pick maximises
    ``(1 - lam) * relevance + lam * (outside - redundancy)``, where
    relevance is the model score scaled to [0, 1] within the pool,
    ``outside`` is 1 for a candidate outside the user's home community
    that a gateway edge from one of the user's subreddits leads to,
    and ``redundancy`` is 1 if a pick from the same community is
    already in the list. ``lam = 0`` returns the model's own top k.

    Parameters
    ----------
    scores : numpy.ndarray
        Users by items, with non-candidates at ``-inf``.
    rows : scipy.sparse.csr_matrix
        The users' training rows.
    labels : numpy.ndarray
        Community of each subreddit.
    gateway : numpy.ndarray
        Boolean gateway edges [A, B].
    lam : float
        Weight of the discovery term, 0 to 1.

    Returns
    -------
    numpy.ndarray
        Users by k item ids, in rank order.
    """
    n = scores.shape[0]
    top = np.argsort(-scores, axis=1, kind="stable")[:, :pool]
    rel = np.take_along_axis(scores, top, axis=1)
    finite = np.isfinite(rel)
    lo = np.where(finite, rel, np.inf).min(axis=1, keepdims=True)
    hi = np.where(finite, rel, -np.inf).max(axis=1, keepdims=True)
    span = np.where(hi > lo, hi - lo, 1.0)
    rel = np.where(finite, (rel - lo) / span, -np.inf)

    home = home_community(rows, labels)
    reach = (rows.astype(np.float64) @ gateway.astype(np.float64)) > 0
    reach = np.take_along_axis(reach, top, axis=1)
    pool_comm = labels[top]
    outside = (reach & (pool_comm != home[:, None])).astype(float)

    chosen = np.zeros((n, k), dtype=np.int64)
    taken = np.zeros_like(rel, dtype=bool)
    seen_comm = np.zeros((n, int(labels.max()) + 1), dtype=bool)
    users = np.arange(n)
    for step in range(k):
        redundancy = np.take_along_axis(seen_comm, pool_comm, axis=1)
        value = (1 - lam) * rel + lam * (outside - redundancy)
        value = np.where(taken | ~finite, -np.inf, value)
        pick = value.argmax(axis=1)
        taken[users, pick] = True
        chosen[:, step] = top[users, pick]
        seen_comm[users, pool_comm[users, pick]] = True
    return chosen


def list_metrics(top, positives, home, labels):
    """Return per-user NDCG@k, recall@k and the discovery measures.

    Parameters
    ----------
    top : numpy.ndarray
        Users by k recommended item ids, in rank order.
    positives : numpy.ndarray
        Boolean users by items: the target-month joins.
    home : numpy.ndarray
        Each user's home community.
    labels : numpy.ndarray
        Community of each subreddit.

    Returns
    -------
    polars.DataFrame
        ``ndcg``, ``recall``, ``outside_share`` (share of the list
        outside the home community) and ``outside_recall`` (joins
        found outside the home community over all such joins; NaN for
        users with none).
    """
    k = top.shape[1]
    hit = np.take_along_axis(positives, top, axis=1)
    n_pos = positives.sum(axis=1)
    discount = 1.0 / np.log2(np.arange(2, k + 2))
    ideal = np.cumsum(discount)[np.minimum(n_pos, k) - 1]
    out_list = labels[top] != home[:, None]
    out_pos = positives & (labels[None, :] != home[:, None])
    n_out = out_pos.sum(axis=1)
    out_hits = (hit & out_list).sum(axis=1)
    return pl.DataFrame(
        {
            "ndcg": (hit @ discount) / ideal,
            "recall": hit.sum(axis=1) / n_pos,
            "outside_share": out_list.mean(axis=1),
            "outside_recall": np.where(
                n_out > 0, out_hits / np.maximum(n_out, 1), np.nan
            ),
        }
    )
