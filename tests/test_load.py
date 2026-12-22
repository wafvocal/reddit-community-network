"""Tests for loading monthly files and pseudonymising authors."""

import polars as pl
import pytest

from redditnet.load import (
    aggregate_month,
    get_salt,
    hash_names,
    pseudonymise,
    read_universe,
)


@pytest.fixture
def month_folder(tmp_path):
    """Write one synthetic month of comments and submissions."""
    comments = pl.DataFrame(
        {
            "author": ["ann", "ann", "bob", "[deleted]", "AutoModerator"],
            "subreddit": ["nba", "nba", "news", "nba", "news"],
            "count_comments": [1, 1, 1, 1, 1],
        }
    )
    posts = pl.DataFrame(
        {
            "author": ["ann", "cat"],
            "subreddit": ["news", "nba"],
            "count_posts": [1, 1],
        }
    )
    comments.write_parquet(tmp_path / "comments_2024-01.parquet")
    posts.write_parquet(tmp_path / "submissions_2024-01.parquet")
    return tmp_path


@pytest.fixture
def universe(tmp_path):
    """Write a two-subreddit reference list."""
    path = tmp_path / "universe.csv"
    pl.DataFrame({"rank": [2, 1], "subreddit": ["news", "nba"]}).write_csv(
        path
    )
    return read_universe(path)


def test_universe_ids_follow_rank(universe):
    """The top-ranked subreddit gets id 0."""
    assert universe.row(0) == ("nba", 0)


def test_aggregate_month_counts_and_excludes(month_folder):
    """Counts are summed per pair and excluded authors are dropped."""
    frame = aggregate_month(month_folder, "2024-01")
    got = {
        (r["author"], r["subreddit"]): (r["n_comments"], r["n_posts"])
        for r in frame.iter_rows(named=True)
    }
    assert got == {
        ("ann", "nba"): (2, 0),
        ("ann", "news"): (0, 1),
        ("bob", "news"): (1, 0),
        ("cat", "nba"): (0, 1),
    }


def test_pseudonymise_removes_names(month_folder, universe):
    """No author name survives and ids are stable for a salt."""
    frame = aggregate_month(month_folder, "2024-01")
    inter, users = pseudonymise([frame], "salt", universe)
    assert "author" not in inter.columns
    assert inter["user_id"].n_unique() == 3
    again, _ = pseudonymise([frame], "salt", universe)
    assert inter.equals(again)
    assert set(users["author_hash"]) == set(
        hash_names(["ann", "bob", "cat"], "salt")
    )


def test_different_salts_give_different_hashes():
    """The salt changes every hash."""
    assert hash_names(["ann"], "a") != hash_names(["ann"], "b")


def test_missing_salt_fails(monkeypatch):
    """A missing salt raises a clear error."""
    monkeypatch.delenv("REDDITNET_SALT", raising=False)
    with pytest.raises(RuntimeError, match="REDDITNET_SALT"):
        get_salt()
