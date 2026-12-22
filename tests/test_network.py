"""Tests for incidence and co-occurrence."""

import numpy as np
import polars as pl
import pytest

from redditnet.network import cooccurrence, degrees, incidence


@pytest.fixture
def interactions():
    """Three users, three subreddits, two months, one repeat."""
    return pl.DataFrame(
        {
            "user_id": [0, 0, 1, 1, 2, 0],
            "sub_id": [0, 1, 1, 2, 2, 0],
            "month": [
                "2024-01",
                "2024-01",
                "2024-01",
                "2024-02",
                "2024-02",
                "2024-02",
            ],
        }
    )


def test_incidence_is_binary_and_pooled(interactions):
    """Repeated pairs count once and every month is pooled."""
    matrix = incidence(interactions, n_users=4, n_subs=3).toarray()
    expected = np.array([[1, 1, 0], [0, 1, 1], [0, 0, 1], [0, 0, 0]])
    assert (matrix == expected).all()


def test_incidence_filters_months(interactions):
    """Only the chosen months enter the matrix."""
    matrix = incidence(interactions, 4, 3, months=["2024-01"]).toarray()
    assert matrix.sum() == 3


def test_cooccurrence_counts_shared_users(interactions):
    """Off-diagonals count shared users; the diagonal counts users."""
    cooc = cooccurrence(incidence(interactions, 4, 3))
    assert cooc.tolist() == [[1, 1, 0], [1, 2, 1], [0, 1, 2]]


def test_degrees_skip_empty_users(interactions):
    """Users with no subreddit are not in the degree sequence."""
    users, subs = degrees(incidence(interactions, 4, 3))
    assert sorted(users.tolist()) == [1, 2, 2]
    assert subs.tolist() == [1, 2, 2]
