# Getting the data

The study needs Reddit comments and submissions for January to June
2024. They can be obtained in three ways, of which route A is the
default.
Full research notes, sizes and sources are in
[audit/data_acquisition.md](audit/data_acquisition.md).

| Route | What you get | Size | Status (checked 2026-12-22) |
|---|---|---|---|
| **A. v0 Parquet extracts** | author, subreddit and a count per comment or submission, already limited to the 500 subreddits of the v0 list | 3.0 GB (12 files) | all 12 in hand; Jan, Mar, Jun on Google Drive, Feb, Apr, May from a local copy |
| B. Raw monthly dumps | every field of every comment and submission | 294 GB compressed (194 GB comments only) | Reddit asked for these to be taken down in July 2026; re-uploads exist; no licence |
| C. Reddit Data API | data under Reddit's own research terms | depends on approval | needs a separate agreement for research beyond normal rate limits |

## Route A (default)

```bash
pip install -e ".[data]"
python scripts/download_data.py
```

The files land in `data/raw/route_a/`, which is never committed, and
the script checks each file's size against `data/sources.yaml` and records a
SHA-256 in `data/raw/route_a/MANIFEST.csv`.

February, April and May are no longer shared on Google Drive. If you
have the v0 working copy, import them from it with the same checks:

```bash
python scripts/download_data.py --from-folder path/to/v0/data
```

Every file's size and SHA-256 is in [data/MANIFEST.csv](../data/MANIFEST.csv);
a copy that does not match is not the study's data. The March and April
row counts match the v0 notebook output exactly.

The May comments are rebuilt, because the v0 May comments file (on
Drive and in v0 working copies) holds only the first 32,987,387 rows of the raw dump:
it stops at 2024-05-25 02:20 UTC, so 25 to 31 May (9.26 million
comments, 22% of the month) are missing. Rebuild the month from the raw
dump with the same filters:

```bash
python scripts/rebuild_month.py --month 2024-05 --raw-dir RAW --kind comments
```

The rebuilt file has 42,244,296 rows from 4,439,510 users, in line with
the other months, and is checked by row count. May submissions already
matched the dump exactly (2,228,751 rows).
The rebuild drops rows whose author is `[deleted]` or AutoModerator,
as v0 did. In the May dump that filter removes 2,676,343 of 44,920,639
comments (6.0%) and 27,399 of 2,256,150 submissions (1.2%). Add
`--dry-run` to print these counts without writing files.

Route A supports some of the planned analyses and rules out others:

- Supported: the user-subreddit network, communities, segmentation, and
  a month-level temporal split for the recommender (train January to
  April, tune May, test June).
- Not supported: re-ranking the subreddit universe by activity, the
  1,000-subreddit sensitivity check, within-month timing, and a
  coverage audit of the raw dumps. The paper states these as
  limitations, or they move to route B.
- Bots: the extracts still hold bot accounts (only `[deleted]` and
  AutoModerator were dropped), so the bot audit runs as planned.

## Route B (raw dumps, only with approval)

Use this only after your adviser or lab approves it in writing, given
the July 2026 takedown request. Then follow sections 1 and 2 of
`audit/data_acquisition.md`:

1. In qBittorrent, open the combined torrent "Reddit comments/submissions
   2005-06 to 2024-12" (3.12 TB) and select only `RC_2024-01.zst` to
   `RC_2024-06.zst` and `RS_2024-01.zst` to `RS_2024-06.zst`.
2. Check each file: qBittorrent "Force recheck", then
   `zstd -t --long=31 <file>`, then record `Get-FileHash -Algorithm
   SHA256` in the manifest.
3. Stream each file through `redditnet.extract` (never decompress to
   disk: about 2 TB uncompressed). Plan for 350 GB free disk, or about
   60 GB if each month is deleted after extraction.

Raw dumps for February, April and May (about 145 GB) were kept from
v0. They are not needed for the main analysis, but they allow two
checks that route A cannot: ranking subreddits by activity instead of
member count, and a coverage audit with timestamps, for those three
months.

## Route C (Reddit's own channel)

Apply through Reddit's research channel and follow its Data API Terms
(last revised 2026-07-20): keep only what you need, delete the rest, no
redistribution, no model training without permission. This is the
long-term route if the study is extended to later months.

## What the paper says about the data

Whichever route is used, the data section states: the source and route,
the months, the fields kept (no post or comment text), that usernames
are replaced by salted hashes before analysis, that no data are
redistributed, and, for route B, the July 2026 takedown request.
