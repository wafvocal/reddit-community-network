import orjson
import polars as pl
import pytest
import zstandard

from redditnet.extract import extract, parse_name


def write_dump(path, lines):
    data = b"".join(lines)
    path.write_bytes(zstandard.ZstdCompressor().compress(data))


@pytest.fixture
def dump(tmp_path):
    rows = [
        {"id": "a1", "author": "u1", "subreddit": "AskReddit",
         "created_utc": 1709251200},
        {"id": "a2", "author": "u2", "subreddit": "nba",
         "created_utc": "1709251300"},
        {"id": "a3", "author": "u3", "subreddit": "other",
         "created_utc": 1709251400},
        {"id": "a4", "subreddit": "nba", "created_utc": 1709251500},
    ]
    lines = [orjson.dumps(r) + b"\n" for r in rows] + [b"{broken\n"]
    path = tmp_path / "RC_2024-03.zst"
    write_dump(path, lines)
    return path


def test_parse_name():
    assert parse_name("x/RS_2024-01.zst") == ("submissions", "2024-01")
    with pytest.raises(ValueError):
        parse_name("comments.zst")


def test_filters_counts_and_lowercases(dump, tmp_path):
    out = tmp_path / "out.parquet"
    report = extract(dump, out, subreddits={"askreddit", "nba"})
    frame = pl.read_parquet(out)
    assert sorted(frame["subreddit"]) == ["askreddit", "nba"]
    assert frame["created_utc"].dtype == pl.Int64
    assert set(frame["month"]) == {"2024-03"}
    assert report.lines == 5
    assert report.kept == 2
    assert report.bad_json == 1
    assert report.missing_fields == 1
    assert report.other_subreddit == 1


def test_count_only_writes_nothing(dump, tmp_path):
    out = tmp_path / "none.parquet"
    report = extract(dump, out, count_only=True)
    assert not out.exists()
    assert report.subreddits == {"askreddit": 1, "nba": 1, "other": 1}
