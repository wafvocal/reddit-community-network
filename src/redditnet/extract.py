"""Stream monthly Reddit dumps (.zst, one JSON object per line).

The RC_YYYY-MM.zst (comments) and RS_YYYY-MM.zst (submissions) files
are zstandard-compressed with a long window, so the decompressor needs
``max_window_size=2**31``. Each call streams one file once, keeps a
few fields, optionally filters to a set of subreddits, and writes
Parquet in chunks so memory stays flat. Every line that cannot be
parsed is counted, never silently skipped.
"""

import io
import re
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path

import orjson
import polars as pl
import zstandard

FIELDS = ("id", "author", "subreddit", "created_utc")
NAME = re.compile(r"R([CS])_(\d{4})-(\d{2})\.zst$")


@dataclass
class ExtractReport:
    """Counts kept for the provenance manifest."""

    path: str
    lines: int = 0
    kept: int = 0
    bad_json: int = 0
    missing_fields: int = 0
    other_subreddit: int = 0
    subreddits: Counter = field(default_factory=Counter)


def parse_name(path):
    """Return ``(kind, month)`` from an RC_/RS_ file name.

    >>> parse_name("RC_2024-03.zst")
    ('comments', '2024-03')
    """
    match = NAME.search(Path(path).name)
    if match is None:
        raise ValueError(f"not a monthly dump name: {path}")
    kind = "comments" if match.group(1) == "C" else "submissions"
    return kind, f"{match.group(2)}-{match.group(3)}"


def iter_records(path):
    """Yield each decoded JSON line of a dump, or None if unparsable."""
    decompressor = zstandard.ZstdDecompressor(max_window_size=2**31)
    with (
        Path(path).open("rb") as raw,
        decompressor.stream_reader(raw, read_size=2**24) as reader,
    ):
        text = io.TextIOWrapper(reader, encoding="utf-8", errors="replace")
        for line in text:
            try:
                yield orjson.loads(line)
            except orjson.JSONDecodeError:
                yield None


def extract(
    path, out_path, subreddits=None, chunk_rows=2_000_000, count_only=False
):
    """Stream one dump to Parquet and return an :class:`ExtractReport`.

    Parameters
    ----------
    path : str or Path
        RC_/RS_ .zst file.
    out_path : str or Path
        Parquet file to write (ignored when ``count_only``).
    subreddits : set of str, optional
        Lower-case subreddit names to keep. ``None`` keeps all.
    chunk_rows : int
        Rows buffered before each Parquet chunk is written.
    count_only : bool
        Only count records per subreddit (pass 1, used to rank the
        universe by activity); write nothing.
    """
    kind, month = parse_name(path)
    report = ExtractReport(path=str(path))
    buffer = {name: [] for name in FIELDS}
    parts = []

    def flush():
        """Move the buffered rows into a finished part."""
        if buffer["id"]:
            parts.append(
                pl.DataFrame(buffer).with_columns(
                    pl.lit(kind).alias("kind"), pl.lit(month).alias("month")
                )
            )
            for name in FIELDS:
                buffer[name] = []

    for record in iter_records(path):
        report.lines += 1
        if record is None:
            report.bad_json += 1
            continue
        sub = record.get("subreddit")
        if not sub or not record.get("author") or not record.get("id"):
            report.missing_fields += 1
            continue
        sub = sub.lower()
        report.subreddits[sub] += 1
        if count_only:
            continue
        if subreddits is not None and sub not in subreddits:
            report.other_subreddit += 1
            continue
        buffer["id"].append(str(record["id"]))
        buffer["author"].append(str(record["author"]))
        buffer["subreddit"].append(sub)
        buffer["created_utc"].append(int(float(record["created_utc"])))
        report.kept += 1
        if len(buffer["id"]) >= chunk_rows:
            flush()
    flush()

    if not count_only:
        Path(out_path).parent.mkdir(parents=True, exist_ok=True)
        frame = (
            pl.concat(parts)
            if parts
            else pl.DataFrame(
                schema={
                    **dict.fromkeys(FIELDS, pl.Utf8),
                    "created_utc": pl.Int64,
                    "kind": pl.Utf8,
                    "month": pl.Utf8,
                }
            )
        )
        frame.write_parquet(out_path, compression="zstd")
    return report
