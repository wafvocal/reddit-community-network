# Getting the data

The study needs Reddit comments and submissions for January to June
2024. There are three ways to get them. **Route A is the default.**
Full research notes, sizes and sources are in
[audit/data_acquisition.md](audit/data_acquisition.md).

| Route | What you get | Size | Status (checked 2026-12-22) |
|---|---|---|---|
| **A. v0 Parquet extracts** | author, subreddit and a count per comment or submission, already limited to the 500 subreddits of the v0 list | about 3.5 GB (12 files) | Jan, Mar, Jun confirmed on Google Drive; Feb, Apr, May not visible to this account |
| B. Raw monthly dumps | every field of every comment and submission | 294 GB compressed (194 GB comments only) | Reddit asked for these to be taken down in July 2026; re-uploads exist; no licence |
| C. Reddit Data API | data under Reddit's own research terms | depends on approval | needs a separate agreement for research beyond normal rate limits |

## Route A (default)

```bash
pip install -e ".[data]"
python scripts/download_data.py
```

The files land in `data/raw/route_a/` (never committed). The script
checks each file's size against `data/sources.yaml` and records a
SHA-256 in `data/raw/route_a/MANIFEST.csv`.

If a month fails (February, April or May were not visible on
2026-12-22), ask the v0 co-author to re-share that file and put the new
ID in `data/sources.yaml`.

What route A can and cannot support:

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
