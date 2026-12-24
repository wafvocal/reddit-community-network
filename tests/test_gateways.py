"""Tests for the gateway test."""

import numpy as np
import scipy.sparse as sp

from redditnet import gateways


def random_moves(rng, users=4000, subs=12):
    """Return activity and joins with no link between them."""
    current = sp.csr_matrix(rng.random((users, subs)) < 0.2)
    joins = sp.csr_matrix(rng.random((users, subs)) < 0.05) > current
    return current, joins.tocsr()


def test_null_gives_no_gateways():
    """Joins drawn independently of activity give no gateways."""
    current, joins = random_moves(np.random.default_rng(0))
    res = gateways.gateway_test(current, joins)
    assert not res["gateway"].any()
    assert not np.diag(res["gateway"]).any()


def test_planted_move_is_found():
    """Users of 0 who join 5 far more than chance make a gateway."""
    rng = np.random.default_rng(1)
    current, joins = random_moves(rng)
    current, joins = current.tolil(), joins.tolil()
    movers = np.nonzero(current[:, 0].toarray().ravel())[0][:150]
    for u in movers:
        if not current[u, 5]:
            joins[u, 5] = True
    res = gateways.gateway_test(current.tocsr(), joins.tocsr())
    assert res["gateway"][0, 5]
    assert res["observed"][0, 5] > 2 * res["expected"][0, 5]


def test_min_movers_applies():
    """A strong but tiny move is not a gateway."""
    rng = np.random.default_rng(2)
    current, joins = random_moves(rng)
    res = gateways.gateway_test(current, joins, min_movers=10**6)
    assert not res["gateway"].any()


def test_gateway_score_counts_other_communities():
    """Only out-links into another community count."""
    gateway = np.array(
        [[0, 1, 1, 0], [0, 0, 0, 1], [0, 0, 0, 0], [1, 0, 0, 0]], bool
    )
    labels = np.array([0, 0, 1, 1])
    assert gateways.gateway_score(gateway, labels).tolist() == [1, 1, 0, 1]


def test_activity_null_absorbs_heavy_users():
    """Heavy users who join everywhere make gateways only under size."""
    rng = np.random.default_rng(4)
    users, subs = 6000, 12
    heavy = rng.random(users) < 0.2
    # Heavy users are active in more subreddits and join more of them.
    current = sp.csr_matrix(
        rng.random((users, subs)) < np.where(heavy, 0.5, 0.1)[:, None]
    )
    draw = rng.random((users, subs)) < np.where(heavy, 0.3, 0.02)[:, None]
    joins = (sp.csr_matrix(draw) > current).tocsr()
    size = gateways.gateway_test(current, joins, null="size")
    activity = gateways.gateway_test(current, joins, null="activity")
    assert size["gateway"].sum() > 20
    assert activity["gateway"].sum() <= 2


def test_hypergeometric_agrees_with_poisson_on_planted_move():
    """Both tail tests find the planted gateway."""
    rng = np.random.default_rng(5)
    current, joins = random_moves(rng)
    current, joins = current.tolil(), joins.tolil()
    movers = np.nonzero(current[:, 0].toarray().ravel())[0][:150]
    for u in movers:
        if not current[u, 5]:
            joins[u, 5] = True
    current, joins = current.tocsr(), joins.tocsr()
    exact = gateways.gateway_test(current, joins, test="hypergeometric")
    approx = gateways.gateway_test(current, joins)
    assert exact["gateway"][0, 5] and approx["gateway"][0, 5]
