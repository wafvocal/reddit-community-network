"""Load monthly route-A files and replace authors by salted hashes.

Each monthly file holds one row per comment or submission (author,
subreddit, count). ``aggregate_month`` collapses a month to one row per
(author, subreddit) with comment and post counts, still with author
names, because the bot rules need names. ``pseudonymise`` then replaces
every name by an integer user id derived from a salted SHA-256, so no
name is written to disk after that step.
"""

import hashlib
import os
from pathlib import Path

import numpy as np
import polars as pl

KINDS = {"comments": "count_comments", "submissions": "count_posts"}
SALT_VARIABLE = "REDDITNET_SALT"


def read_universe(path):
    """Return subreddit names and integer ids from the reference list.

    Parameters
    ----------
    path : str or Path
        CSV with columns ``rank`` and ``subreddit``.

    Returns
    -------
    polars.DataFrame
        Columns ``subreddit`` and ``sub_id`` (0 for rank 1).
    """
    universe = pl.read_csv(path).sort("rank")
    return universe.select(
        "subreddit",
        pl.int_range(pl.len(), dtype=pl.UInt16).alias("sub_id"),
    )


def aggregate_month(folder, month, excluded=("[deleted]", "AutoModerator")):
    """Collapse one month to (author, subreddit) counts.

    Parameters
    ----------
    folder : str or Path
        Folder with ``comments_YYYY-MM.parquet`` and
        ``submissions_YYYY-MM.parquet``.
    month : str
        Month as ``YYYY-MM``.
    excluded : sequence of str
        Author names dropped before aggregation.

    Returns
    -------
    polars.DataFrame
        Columns ``author``, ``subreddit``, ``n_comments``, ``n_posts``
        and ``month``.
    """
    parts = []
    for kind, count_col in KINDS.items():
        path = Path(folder) / f"{kind}_{month}.parquet"
        target = "n_comments" if kind == "comments" else "n_posts"
        parts.append(
            pl.scan_parquet(path)
            .filter(~pl.col("author").is_in(list(excluded)))
            .group_by("author", "subreddit")
            .agg(pl.col(count_col).sum().cast(pl.UInt32).alias(target))
        )
    merged = parts[0].join(
        parts[1], on=["author", "subreddit"], how="full", coalesce=True
    )
    return (
        merged.with_columns(
            pl.col("n_comments").fill_null(0),
            pl.col("n_posts").fill_null(0),
            pl.lit(month).alias("month"),
        )
        .collect()
        .sort("author", "subreddit")
    )


def get_salt():
    """Return the salt from the environment, or fail clearly."""
    salt = os.environ.get(SALT_VARIABLE)
    if not salt:
        raise RuntimeError(
            f"Set {SALT_VARIABLE} (see .env.example); the salt keeps "
            "user ids stable across runs and is never committed."
        )
    return salt


def hash_names(names, salt, chunk=1_000_000):
    """Return salted SHA-256 hashes, truncated to 64 bits, of names.

    Sixty-four bits keep the chance of any collision among 14 million
    names near 5 in a million, and an unsigned integer takes 8 bytes
    instead of a 64-character string.

    Parameters
    ----------
    names : sequence of str
        Author names.
    salt : str
        Secret salt.
    chunk : int
        Names hashed per batch, to bound memory.

    Returns
    -------
    numpy.ndarray
        One ``uint64`` per name.
    """
    key = salt.encode("utf-8")
    out = np.empty(len(names), dtype=np.uint64)
    for start in range(0, len(names), chunk):
        block = names[start : start + chunk]
        out[start : start + len(block)] = [
            int.from_bytes(
                hashlib.sha256(key + n.encode("utf-8")).digest()[:8], "big"
            )
            for n in block
        ]
    return out


def hash_month(frame, salt, universe):
    """Replace names in one month by a 64-bit hash and a subreddit id.

    Parameters
    ----------
    frame : polars.DataFrame
        Output of :func:`aggregate_month` (bots already removed).
    salt : str
        Secret salt for the hashes.
    universe : polars.DataFrame
        Output of :func:`read_universe`.

    Returns
    -------
    polars.DataFrame
        Columns ``author_hash``, ``sub_id``, ``month``, ``n_comments``
        and ``n_posts``; no names.
    """
    names = frame.select("author").unique()
    names = names.with_columns(
        pl.Series(
            "author_hash",
            hash_names(names["author"].to_list(), salt),
            dtype=pl.UInt64,
        )
    )
    if names["author_hash"].n_unique() != names.height:
        raise RuntimeError("hash collision: use a longer digest")
    return (
        frame.join(names, on="author", how="inner")
        .join(universe, on="subreddit", how="inner")
        .select("author_hash", "sub_id", "month", "n_comments", "n_posts")
    )


def assign_ids(hashed):
    """Give every hash a stable integer id across all months.

    Parameters
    ----------
    hashed : list of polars.DataFrame
        Outputs of :func:`hash_month`.

    Returns
    -------
    interactions : polars.DataFrame
        Columns ``user_id``, ``sub_id``, ``month``, ``n_comments``,
        ``n_posts``; no names.
    users : polars.DataFrame
        Columns ``user_id`` and ``author_hash`` (64-bit salted hash),
        sorted by hash so the ids do not follow the order of names.
    """
    users = (
        pl.concat([h.select("author_hash") for h in hashed])
        .unique()
        .sort("author_hash")
        .with_columns(pl.int_range(pl.len(), dtype=pl.UInt32).alias("user_id"))
    )
    interactions = (
        pl.concat(hashed)
        .join(users, on="author_hash", how="inner")
        .select("user_id", "sub_id", "month", "n_comments", "n_posts")
        .sort("month", "user_id", "sub_id")
    )
    return interactions, users.select("user_id", "author_hash")


def pseudonymise(frames, salt, universe):
    """Hash every month, then assign ids (see :func:`assign_ids`)."""
    return assign_ids([hash_month(f, salt, universe) for f in frames])
