"""Features for the join model (RQ6), one origin month at a time.

Each row is a (user, candidate subreddit) pair for origin month t; the
label says whether the user joins the candidate in t + 1. Every
feature uses months up to t only:

- structure: summed BiCM log-lift from the user's month-t subreddits
  to the candidate (backbone of January to t); the number of the
  user's subreddits with a gateway edge to the candidate, from moves
  t - 1 to t; the share of the user's subreddits in the candidate's
  community (partition of January to t);
- roles: the candidate's participation coefficient and within-module
  z on that partition;
- activity: the candidate's active users at t and their growth from
  t - 1, the user's actions at t and number of subreddits at t.
"""

import numpy as np
import polars as pl

from redditnet import communities as cm
from redditnet.backbones import bicm
from redditnet.evaluate import origin_sets
from redditnet.gateways import gateway_test
from redditnet.network import cooccurrence, degrees, incidence

GROUPS = {
    "structure": ["bicm_log_lift", "gateway_edges", "same_community_share"],
    "roles": ["participation", "within_z"],
    "activity": [
        "candidate_size",
        "candidate_growth",
        "user_activity",
        "user_breadth",
    ],
}
FEATURES = [f for group in GROUPS.values() for f in group]


def origin_structure(inter, n_users, n_subs, origin, months, cfg):
    """Return backbone, partition, roles and gateways for origin t."""
    seen = months[: months.index(origin) + 1]
    matrix = incidence(inter, n_users, n_subs, seen)
    user_deg, sub_deg = degrees(matrix)
    hist = np.bincount(user_deg[user_deg > 0], minlength=n_subs + 1)
    weights = bicm(
        cooccurrence(matrix), sub_deg, hist, q=cfg["network"]["bh_q"]
    )
    leiden = cfg["network"]["leiden"]
    labels, _ = cm.consensus(weights, leiden["resolution"], leiden["seeds"])
    participation, z = cm.roles(weights, labels)

    # Gateways from moves t - 1 to t: the joins they use are in t, which
    # the model may see. Moves t to t + 1 would leak the label.
    previous = months[months.index(origin) - 1]
    _, cur_prev, joins_prev = origin_sets(
        inter, n_users, n_subs, previous, months
    )
    gw = cfg["gateways"]
    gateway = gateway_test(
        cur_prev,
        joins_prev,
        gw["bh_q"],
        gw["min_movers"],
        null=gw["null_for_features"],
    )
    return {
        "weights": weights,
        "labels": labels,
        "participation": participation,
        "z": z,
        "gateway": gateway["gateway"].astype(float),
        "size_prev": np.asarray(cur_prev.sum(axis=0)).ravel(),
    }


def pair_sums(x, weights, rows, cols, chunk=200_000):
    """Return (x @ weights)[rows, cols] without the full product.

    Parameters
    ----------
    x : scipy.sparse.csr_matrix
        Users by subreddits.
    weights : numpy.ndarray
        Subreddits by subreddits.
    rows, cols : numpy.ndarray
        User and candidate of each pair.
    chunk : int
        Pairs per step.
    """
    out = np.empty(len(rows))
    for start in range(0, len(rows), chunk):
        r = rows[start : start + chunk]
        c = cols[start : start + chunk]
        users, inverse = np.unique(r, return_inverse=True)
        product = np.asarray(x[users] @ weights)
        out[start : start + chunk] = product[inverse, c]
    return out


def sample_pairs(history, joins, users, negatives, rng):
    """Return every join and ``negatives`` non-joins per user.

    Non-joins are drawn uniformly from the user's candidates, which
    keeps the AUC of a model unbiased.
    """
    rows, cols, labels = [], [], []
    hist = history[users].toarray()
    pos = joins[users].toarray()
    for k, user in enumerate(users):
        cand = np.nonzero(~hist[k])[0]
        yes = np.nonzero(pos[k])[0]
        no = np.setdiff1d(cand, yes, assume_unique=True)
        pick = rng.choice(no, size=min(negatives, no.size), replace=False)
        rows.extend([user] * (yes.size + pick.size))
        cols.extend(yes.tolist() + pick.tolist())
        labels.extend([1] * yes.size + [0] * pick.size)
    return np.array(rows), np.array(cols), np.array(labels, dtype=np.int8)


def build_origin(inter, n_users, n_subs, origin, months, cfg, rng):
    """Return the feature table of one origin month.

    Parameters
    ----------
    inter : polars.DataFrame
        Interactions with ``user_id``, ``sub_id``, ``month``,
        ``n_comments`` and ``n_posts``.
    n_users, n_subs : int
        Matrix shape.
    origin : str
        Month t.
    months : list of str
        Study months.
    cfg : dict
        Project configuration.
    rng : numpy.random.Generator
        Source of the user and non-join samples.

    Returns
    -------
    polars.DataFrame
        ``user_id``, ``sub_id``, ``origin``, ``joined`` and the features
        in :data:`FEATURES`.
    """
    jm = cfg["join_model"]
    s = origin_structure(inter, n_users, n_subs, origin, months, cfg)
    history, current, joins = origin_sets(
        inter, n_users, n_subs, origin, months
    )
    active = np.nonzero(np.asarray(current.sum(axis=1)).ravel() > 0)[0]
    users = np.sort(
        rng.choice(
            active,
            size=min(jm["users_per_origin"], active.size),
            replace=False,
        )
    )
    rows, cols, label = sample_pairs(
        history, joins, users, jm["negatives_per_user"], rng
    )

    cur = current.astype(float).tocsr()
    breadth = np.asarray(cur.sum(axis=1)).ravel()
    # Per-pair sums over the user's month-t subreddits, taken from the
    # row of X @ W for the candidate. Chunks keep the dense rows small.
    member = np.eye(int(s["labels"].max()) + 1)[s["labels"]]
    lift = pair_sums(cur, s["weights"], rows, cols)
    gateways = pair_sums(cur, s["gateway"], rows, cols)
    in_comm = pair_sums(cur, member @ member.T, rows, cols)

    acts = (
        inter.filter(pl.col("month") == origin)
        .group_by("user_id")
        .agg((pl.col("n_comments") + pl.col("n_posts")).sum().alias("a"))
    )
    activity = np.zeros(n_users)
    activity[acts["user_id"].to_numpy()] = acts["a"].to_numpy()
    size = np.asarray(current.sum(axis=0)).ravel().astype(float)

    return pl.DataFrame(
        {
            "user_id": rows.astype(np.uint32),
            "sub_id": cols.astype(np.uint16),
            "origin": origin,
            "joined": label,
            "bicm_log_lift": lift,
            "gateway_edges": gateways,
            "same_community_share": in_comm / breadth[rows],
            "participation": s["participation"][cols],
            "within_z": s["z"][cols],
            "candidate_size": size[cols],
            "candidate_growth": size[cols]
            / np.maximum(s["size_prev"][cols], 1),
            "user_activity": activity[rows],
            "user_breadth": breadth[rows],
        }
    )
