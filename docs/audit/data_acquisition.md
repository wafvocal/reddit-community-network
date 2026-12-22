# Data acquisition: Reddit 2024-01 to 2024-06 (RC_/RS_ monthly dumps)

All pages were opened on **2026-12-22** unless a row says otherwise. Nothing was downloaded except HTML pages, the GitHub README/script text and two tiny API status probes. **VERIFIED** means I opened the page and read the fact on it. **UNVERIFIED** means I only saw it in a search snippet, a secondary source, or my own estimate.

---

## 0. Read this first: the access situation changed in 2026

1. **Reddit asked for the Academic Torrents pages to be taken down, and the uploaders did so, in July 2026.**
   - SciOp's Reddit dataset page says the uploaders "were asked to take them down and complied" on 2026-07-23 (VERIFIED, sciop.net). It does not say who asked.
   - A third-party blog (chatterapi.com, "Updated November 12, 2026") says Watchful1 posted on 2026-07-24 that he was taking his pages down "Upon reddit's request" (VERIFIED that the blog says this; the Reddit post itself is UNVERIFIED because reddit.com cannot be fetched from here).
2. **As of 2026-12-22, several of these torrents are live on Academic Torrents again.** They carry 2026 citation years and "Added" dates of 2026-08-14 and 2026-12-12, which suggests re-uploads or mirrors (VERIFIED: the pages load with file lists). One per-month page, **2024-02** (`5969ae3e…`), returns **HTTP 404** (VERIFIED).
3. **The Arctic Shift website, API and download tool are down.**
   - `https://arctic-shift.photon-reddit.com/` and `/download-tool` show "Technical difficulties". The page says the site "won't be available for the next few days or weeks".
   - An API probe returned HTTP 500 with `{"error": "Technical difficulties"}`. The status page returned 502 (all VERIFIED 2026-12-22).
   - GitHub releases are still being published (latest `2026_11`, 2026-12-18; VERIFIED).
4. **Reddit's Data API Terms show "Last Revised July 20, 2026"** (VERIFIED). They say that "research in excess of rate limits" needs a separate agreement with Reddit (§3.1).

**Implication for the project:** the dumps are still obtainable. Their status is contested, though: Reddit asked for removal, and the files carry no licence. Before downloading, get a written OK from the course instructor or supervisor, and write the provenance and ethics paragraph in §7 into the paper. If they say no, use the official route (Reddit for Researchers, §7) or reuse the v0 parquet files you already have, documenting their provenance.

---

## 1. Recommended route and fallback

### Recommended: one combined torrent, selective download of the 12 files

| | |
|---|---|
| Torrent | **"Reddit comments/submissions 2005-06 to 2024-12"** — `https://academictorrents.com/details/ba051999301b109eab37d16f027b3f49ade2de13` (3.12 TB, 464 files, collected by "pushshift and u/RaiderBDev", credited to stuck_in_the_matrix, Watchful1, RaiderBDev). VERIFIED |
| Equivalent alternative | **"Reddit comments/submissions 2005-12 to 2025-12"** — `https://academictorrents.com/details/3d426c47c767d40f82c7ef0f47c3acacedd2bf44` (3.80 TB, 488 files; linked from Arctic Shift's `download_links.md`). Its 2024-01..06 file sizes are **byte-for-byte the same as displayed** as `ba051999…`. That they are identical files is UNVERIFIED, because no hashes are published for them. VERIFIED (sizes) |
| Files to select | `reddit/comments/RC_2024-01.zst` … `RC_2024-06.zst` and `reddit/submissions/RS_2024-01.zst` … `RS_2024-06.zst` |
| Download size | **294.28 GB** (RC 193.81 + RS 100.47), or **193.81 GB if you only need comments** (see §1.3) |
| Why | One consistent release for all six months (the 2024-02 per-month page is 404). Both big torrents select individual files. Seeding is likely better on the big torrents (UNVERIFIED; check the peer count in the client) |

### Fallback A: per-month Arctic Shift torrents and GitHub release SHA-256

| Month | Torrent (Academic Torrents infohash) | Status 2026-12-22 | Files and sizes as listed |
|---|---|---|---|
| 2024-01 | `ac88546145ca3227e2b90e51ab477c4527dd8b90` | live | `reddit/comments/RC_2024-01.zst` 33.30 GB; `reddit/submissions/RS_2024-01.zst` 17.24 GB (total 50.55 GB) |
| 2024-02 | `5969ae3e21bb481fea63bf649ec933c222c1f824` | **404** | — |
| 2024-03 | `deef710de36929e0aa77200fddda73c86142372c` | live | `reddit/comments/RC_2024-03.zst` 33.03 GB; `reddit/submissions/RS_2024-03.zst` 17.15 GB (50.18 GB) |
| 2024-04 | `ad4617a3e9c1f52405197fc088b28a8018e12a7a` | live | `comments/RC_2024-04.zst` **39.96 GB**; `submissions/RS_2024-04.zst` **18.71 GB** (58.67 GB) |
| 2024-05 | `4f60634d96d35158842cd58b495dc3b444d78b0d` | live | `comments/RC_2024-05.zst` 31.66 GB; `submissions/RS_2024-05.zst` 16.45 GB (48.11 GB) |
| 2024-06 | `dcdecc93ca9a9d758c045345112771cef5b4989a` | live | `comments/RC_2024-06.zst` 31.39 GB; `submissions/RS_2024-06.zst` 16.14 GB (47.53 GB) |

- **Different files:** for 2024-04, 05 and 06 the per-month files have **different sizes** from the combined torrents (32.06/16.89, 32.34/16.61, 32.06/16.28 GB). They are different encodings or versions of the same months.
  - Do not mix sources without noting it.
  - Do not check combined-torrent files against the per-month SHA-256 values.
- **Published SHA-256 (GitHub releases):**
  - 2024-04 to 2024-06 have SHA-256 for the `.zst` files.
  - 2024-01 to 2024-03 have SHA-256 only for the original `.zst_blocks` files, not for the re-encoded `.zst` (VERIFIED). See §5.
- **Direct download:** release pages also list a Filen.io direct-download folder (`https://drive.filen.io/f/fb67389b-2eb2-42e8-9d2f-474ca153e105#…`, "Download one file at a time … Normal download"). It is UNVERIFIED whether the link still works; it was not opened.
- **2024-02 has no live per-month page.** Get it from the combined torrent, or from the original `.zst_blocks` torrent `1dc131c38d09d8f3912a0040a9a7434ffccc1c78` (status not checked, UNVERIFIED; needs Arctic Shift's `zst_blocks` reader).

### Fallback B: per-subreddit torrent (only if your 500 subreddits are mostly small)

See §3. **Fallback C**, the Arctic Shift API, is down and not suitable for bulk use (§4).

### 1.3 Do you need RS (submissions) at all?

For a user×subreddit recommender built from `author, subreddit, created_utc, score`, **comments alone** usually carry the signal. Submissions add about 100 GB for a much smaller share of interactions.
- Download RS only if v0 used posts as interactions. `notebooks_dump.md` shows v0 extracted both RC and RS, so keep both if you want to replicate v0 exactly.
- `link_id` and `parent_id` exist only in RC.

---

## 2. Step-by-step on Windows 11 with Python 3.12

### 2.1 Disk and RAM

- **Never decompress to disk.** Watchful1's `filter_file.py` warns that output as text is "usually about 7 times as large as the compressed input", so about 2 TB for these 12 files.
- **Disk:** 294 GB of downloads plus a few GB of filtered output. Two options:
  - Plan for **≥ 350 GB free** on one NTFS drive.
  - Or go **month by month**: download one month, filter, verify, record the hash, delete, then the next month. Peak is then about 60 GB.
- **RAM:** each decompressing process may allocate up to a **2 GiB window**, because `max_window_size=2**31` is required.
  - Use `procs ≈ (RAM_GB − 4) / 2.5`: 2 on a 8 GB laptop, 4 on 16 GB, 10 on 32 GB.
  - That the window actually used is 2 GiB is UNVERIFIED, but it is the safe assumption.

### 2.2 Install the tools

```powershell
# qBittorrent (selective file download, piece-hash recheck)
winget install --id qBittorrent.qBittorrent -e
# zstd CLI (optional, for `zstd -t --long=31`) — package id UNVERIFIED; alternatively get the Windows build from github.com/facebook/zstd/releases
winget install --id Meta.Zstandard -e

# Python env (in the new repo)
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install zstandard orjson pandas pyarrow
```

### 2.3 Download only the 12 files in qBittorrent

1. Open `https://academictorrents.com/details/ba051999301b109eab37d16f027b3f49ade2de13`. Copy the **magnet link**, or download the small `.torrent` metadata file. Either way, it contains no Reddit data.
2. In qBittorrent go to **File → Add Torrent Link**, paste, and in the *Add new torrent* dialog:
   - set **Save at** to e.g. `D:\reddit_dumps`;
   - untick **Start torrent** until the selection is done;
   - in the file tree, **untick the top `reddit` folder** so nothing is selected;
   - type `2024-0` in the filter box and tick only the six `RC_2024-0[1-6].zst` and six `RS_2024-0[1-6].zst` entries (not 07–09);
   - check that the dialog's size readout is about 294 GB, then press **OK** and start.
3. Alternatively, add everything, then go to the **Content** tab, select all, choose **Priority → Do not download**, and set **Normal** on the 12 files.
4. qBittorrent may write a small hidden part file (`.parts`, `.unwanted`) for pieces shared with neighbouring files. This is normal (UNVERIFIED detail).
5. **Seed back** for a while if you can. The Arctic Shift page asks users to "seed the torrents for as long as possible".

### 2.4 Filter to your 500 subreddits (keep only the needed fields)

Save the list as `config/subreddits.txt`, one name per line, case-insensitive, without `r/`. Then run the script below (`src/data/extract.py`). It matches the methods audit's request for one CLI with a manifest.

```python
# src/data/extract.py
# Stream-filter Pushshift/Arctic-Shift monthly .zst dumps (RC_/RS_) to compact parquet.
# Usage: python -I src/data/extract.py --input D:\reddit_dumps\reddit --subs config\subreddits.txt --out data\raw --procs 4
import argparse, hashlib, json, os, re, time
from multiprocessing import Pool
import zstandard as zstd
import pyarrow as pa, pyarrow.parquet as pq

try:
    import orjson

    loads = orjson.loads
except ImportError:
    loads = json.loads

SUB_RE = re.compile(
    rb'"subreddit":\s*"([^"\\]+)"'
)  # exact key; not subreddit_id / _type
FIELDS = {
    "RC": [
        "id",
        "author",
        "subreddit",
        "created_utc",
        "score",
        "link_id",
        "parent_id",
    ],
    "RS": [
        "id",
        "author",
        "subreddit",
        "created_utc",
        "score",
        "num_comments",
    ],
}
INT_COLS = {"created_utc", "score", "num_comments"}


def iter_lines(path):
    with open(path, "rb") as fh:
        reader = zstd.ZstdDecompressor(max_window_size=2**31).stream_reader(
            fh, read_size=2**24
        )
        buf = b""
        while True:
            chunk = reader.read(
                2**26
            )  # bytes; split on b"\n" so UTF-8 is never cut mid-char
            if not chunk:
                break
            lines = (buf + chunk).split(b"\n")
            buf = lines.pop()
            yield (
                lines,
                fh.tell(),
            )  # (list of raw lines, compressed bytes read so far)
        if buf:
            yield [buf], fh.tell()


def work(args):
    path, subs, out_dir, max_lines = args
    kind = os.path.basename(path)[:2]  # "RC" or "RS"
    cols = FIELDS[kind]
    rows = {c: [] for c in cols}
    n = n_pre = n_keep = n_err = n_missing = 0
    t0 = time.time()
    tmp = os.path.join(
        out_dir, os.path.basename(path).replace(".zst", ".parquet.tmp")
    )
    writer = None

    def flush():
        nonlocal writer, rows
        if not rows[cols[0]]:
            return
        tbl = pa.table(
            rows,
            schema=pa.schema(
                [
                    (c, pa.int64() if c in INT_COLS else pa.string())
                    for c in cols
                ]
            ),
        )
        writer = writer or pq.ParquetWriter(
            tmp, tbl.schema, compression="zstd"
        )
        writer.write_table(tbl)
        rows = {c: [] for c in cols}

    for lines, pos in iter_lines(path):
        for line in lines:
            if not line:
                continue
            n += 1
            m = SUB_RE.search(line)
            if (
                not m
                or m.group(1).decode("utf-8", "replace").lower() not in subs
            ):
                continue
            n_pre += 1
            try:
                o = loads(line)
            except Exception:
                n_err += 1
                continue
            if str(o.get("subreddit", "")).lower() not in subs:
                continue
            for c in cols:
                v = o.get(c)
                if v is None and c in ("author", "created_utc"):
                    n_missing += 1
                if c == "created_utc" and v is not None:
                    v = int(float(v))
                if c in ("score", "num_comments") and v is not None:
                    v = int(v)
                rows[c].append(v)
            n_keep += 1
            if n_keep % 500_000 == 0:
                flush()
        if max_lines and n >= max_lines:
            break
        print(
            f"{os.path.basename(path)} {pos / 1e9:,.1f} GB read, {n:,} lines, {n_keep:,} kept, {time.time() - t0:,.0f}s",
            flush=True,
        )
    flush()
    if writer:
        writer.close()
        os.replace(tmp, tmp[:-4])
    return {
        "file": os.path.basename(path),
        "bytes": os.path.getsize(path),
        "lines": n,
        "prefilter_hits": n_pre,
        "kept": n_keep,
        "json_errors": n_err,
        "missing_author_or_time": n_missing,
        "seconds": round(time.time() - t0, 1),
    }


if __name__ == "__main__":  # required on Windows (spawn)
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", required=True)
    ap.add_argument("--subs", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--procs", type=int, default=4)
    ap.add_argument(
        "--months", default="2024-01,2024-02,2024-03,2024-04,2024-05,2024-06"
    )
    ap.add_argument(
        "--max-lines",
        type=int,
        default=0,
        help="benchmark: stop each file after N lines",
    )
    a = ap.parse_args()
    subs = {
        s.strip().lower().removeprefix("r/")
        for s in open(a.subs, encoding="utf-8")
        if s.strip()
    }
    want = {f"{k}_{m}.zst" for k in ("RC", "RS") for m in a.months.split(",")}
    files = [
        os.path.join(r, f)
        for r, _, fs in os.walk(a.input)
        for f in fs
        if f in want
    ]
    files.sort(
        key=os.path.getsize, reverse=True
    )  # biggest first = better load balance
    os.makedirs(a.out, exist_ok=True)
    print(f"{len(subs)} subreddits, {len(files)} files")
    with Pool(a.procs) as p:
        res = p.map(
            work, [(f, subs, a.out, a.max_lines) for f in files], chunksize=1
        )
    with open(os.path.join(a.out, "extract_manifest.json"), "w") as fh:
        json.dump(res, fh, indent=2)
```

**Smoke-tested (2026-12-22)** with Python 3.12.10, zstandard 0.26.0, pyarrow 27.0.0 and orjson, on a synthetic 300k-line `RC_2024-01.zst` compressed with `window_log=31` and long-distance matching:
- it kept exactly the 2/3 of rows from the listed subreddits;
- a body text containing `"subreddit":"datascience"` caused no false positives;
- multi-byte UTF-8 survived;
- the parquet schema came out typed;
- throughput was about 150k lines/s per process.

It has **not** been run on a real dump. Real lines are 1–2 KB, so expect a lower rate.

Run it:

```powershell
# 1) benchmark on ~5M lines per file to extrapolate time
python -I src\data\extract.py --input D:\reddit_dumps\reddit --subs config\subreddits.txt --out data\bench --procs 4 --max-lines 5000000
# 2) full run (safe to run one month at a time: --months 2024-01)
python -I src\data\extract.py --input D:\reddit_dumps\reddit --subs config\subreddits.txt --out data\raw --procs 4
```

**Using Watchful1's script instead (VERIFIED behaviour from the source):**
- `combine_folder_multiprocess.py <folder> --field subreddit --value_list subs.txt --output out --processes N --file_filter "^R[CS]_2024-0[1-6]"` lower-cases both sides. It writes one `<sub>_comments.zst` and `<sub>_submissions.zst` per subreddit.
  - It keeps **whole JSON lines**, with no field selection, so you still need a second pass.
  - It is resumable, and keeps its state in `pushshift_working`.
  - Use `--split_intermediate` with hundreds of values, and `--single_output` for one combined file.
- `filter_file.py` is configured by editing variables at the top (`input_file`, `output_format` = zst/txt/csv, `field`, `values`/`values_file`, `exact_match`, `from_date`/`to_date`, `single_field`).
- `single_file.py` is the minimal iterator.
- All three use `ZstdDecompressor(max_window_size=2**31)`.
- Note Arctic Shift PR #93 (2026-11-19): decoding each chunk to text separately corrupts multi-byte characters at chunk boundaries. The script above avoids this by splitting bytes before decoding. Watchful1's `read_and_decode` retries on decode errors instead.

---

## 3. Per-subreddit alternative (top 40k torrent)

| | |
|---|---|
| Torrent | **"Subreddit comments/submissions to 2024-12 (top 40k subreddits)"** — `https://academictorrents.com/details/1614740ac8c94505e4ecb9d88be8bed7b6afddd4`. Abstract: "split by subreddit through 2024, one comments and one submissions zst file for each of about 40,000 subreddits (79,925 files, 3.0 TB)". The button shows 3.28 TB. Files are named `subreddits24/<Name>_comments.zst` and `subreddits24/<Name>_submissions.zst`. VERIFIED |
| Newer | "Subreddit comments/submissions to 2025-12 (top 40k subreddits)" — `https://academictorrents.com/details/3e3f64dee22dc304cdd2546254ca1f8e8ae542b4` (the SciOp page links this one; file list not inspected). VERIFIED that it exists |
| Coverage | **Yes, it includes 2024-01..06**: each file is all-time from the subreddit's start through 2024-12. Because files are **all-time**, you still filter by `created_utc` |
| Example sizes (VERIFIED, `subreddits24/`) | AskReddit_comments **90.91 GB**, AskReddit_submissions 5.01 GB; politics 26.25 GB / 1.25 GB; worldnews 15.61 GB / 948.73 MB; funny 11.32 GB / 2.43 GB; learnpython 383.63 MB / 153.39 MB; datascience 167.08 MB / 37.09 MB |

**Is it smaller than six full months (294 GB)?** Only if your 500 subreddits are mostly mid or small.
- AskReddit plus politics alone come to about 123 GB of all-time files, and a typical "top-500" list contains dozens of subreddits of that size.
- For a top-500 by activity it will very likely be **larger** than 294 GB, and slower too, because 2005–2023 history is read and thrown away (UNVERIFIED estimate, not computed for your list).
- To decide, sum your list from the file listing. This fetches the HTML list page only, not data:

```powershell
Invoke-WebRequest "https://academictorrents.com/details/1614740ac8c94505e4ecb9d88be8bed7b6afddd4/tech&filelist=1" -OutFile filelist.html
python -I -c "import re,sys;h=open('filelist.html',encoding='utf-8').read();u={'kB':1e3,'MB':1e6,'GB':1e9,'TB':1e12};s={l.strip().lower() for l in open('config/subreddits.txt')};f=re.findall(r'filename\">subreddits24/([^<]+?)_(comments|submissions)\.zst</td>\s*<td[^>]*>([\d.]+)(kB|MB|GB|TB)',h);t=sum(float(v)*u[x] for n,k,v,x in f if n.lower() in s);print(f'{t/1e9:,.1f} GB for {len({n.lower() for n,*_ in f}&s)} of {len(s)} subs')"
```

Subreddits outside the top 40k have no file. Private and quarantined subreddits are excluded from all Arctic Shift data (VERIFIED, `file_content_explanations.md`).

---

## 4. Arctic Shift API and download tool

- **Base URL:** `https://arctic-shift.photon-reddit.com` ("No uptime or performance guarantees"). VERIFIED (api/README.md).
- **Endpoints:** `/api/posts/search` and `/api/comments/search`.
  - Params: `subreddit`, `author`, `after`, `before` (epoch s/ms, ISO, or offsets like `3m`), `sort=asc|desc` (by `created_utc`), `limit` 1–100 or `"auto"` (100–1000 depending on server capacity), and `fields` (e.g. `author,created_utc,id,subreddit,score,link_id,parent_id`).
  - Also `/api/{posts,comments}/search/aggregate`, `/api/comments/tree`, `/api/posts/ids` and `/api/comments/ids` (≤500 ids), and `/api/time_series`.
  - Paginate by moving `after` to the last `created_utc` with `sort=asc`.
- **Rate limits:** dynamic, "based on server load and request complexity". On HTTP 429, honour the `X-RateLimit-Reset` and `X-RateLimit-Reset-At` headers. The README says: "If you want to process massive amounts of data, use the monthly dumps instead." VERIFIED.
- **Feasibility for 500 subs × 6 months:** not appropriate. At ≤1000 items per call, the tens of millions of comments involved mean tens of thousands of calls or more (UNVERIFIED estimate). The maintainer told a researcher with about 50 subreddits that the API "only returns up 100 items per request" and pointed to the torrents (GitHub issue #13, 2024-05-02; VERIFIED).
- **Download tool (web UI):** `https://arctic-shift.photon-reddit.com/download-tool` downloads posts and comments per subreddit or user for a date range. The code is in the `arctic_shift_ui` repo. **Currently down** ("Technical difficulties", 2026-12-22; VERIFIED). Earlier descriptions of its features come from issue #13 and the README (VERIFIED existence; feature details UNVERIFIED).
- **Current state:** the API returned HTTP 500 "Technical difficulties", and the status page returned 502 (VERIFIED 2026-12-22). Use the API only for spot checks, e.g. counting one subreddit-day to validate the dump, once it is back up.

---

## 5. Size, time and disk

| Month | RC_.zst (combined torrent) | RS_.zst (combined) | Month total | Per-month AS torrent total |
|---|---|---|---|---|
| 2024-01 | 33.30 GB | 17.24 GB | 50.54 GB | 50.55 GB (same file sizes) |
| 2024-02 | 31.02 GB | 16.30 GB | 47.32 GB | page 404 |
| 2024-03 | 33.03 GB | 17.15 GB | 50.18 GB | 50.18 GB (same) |
| 2024-04 | 32.06 GB | 16.89 GB | 48.95 GB | 58.67 GB (39.96 + 18.71, different version) |
| 2024-05 | 32.34 GB | 16.61 GB | 48.95 GB | 48.11 GB (31.66 + 16.45) |
| 2024-06 | 32.06 GB | 16.28 GB | 48.34 GB | 47.53 GB (31.39 + 16.14) |
| **Total** | **193.81 GB** | **100.47 GB** | **294.28 GB** | — |

All sizes are as displayed by Academic Torrents; whether "GB" there means 10^9 or 2^30 is UNVERIFIED. Combined-torrent sizes are identical on `ba051999…` and `3d426c47…` (VERIFIED).

| Item | Estimate (UNVERIFIED unless noted) |
|---|---|
| Download time for 294 GB | ~33 h at 20 Mbit/s · ~13 h at 50 Mbit/s · ~6.5 h at 100 Mbit/s · ~2.2 h at 300 Mbit/s. Torrent speed depends on seeders. The AT page warns downloads are slow "shortly after release" (VERIFIED) |
| RC only (194 GB) | about two thirds of the above |
| Uncompressed equivalent | about 2 TB (7× rule, Watchful1, VERIFIED). Never materialise it |
| Filter run | CPU-bound on JSON. With the regex prefilter plus orjson, expect roughly **1–3 h per RC file per core** and **2–8 h wall clock** for all 12 files on 4–6 processes on a laptop SSD. Benchmark with `--max-lines` first and extrapolate using the GB/s it prints |
| Integrity checks | SHA-256 of a 33 GB file takes ~2–5 min on SSD and longer on HDD. `zstd -t --long=31` takes about the same as a decompress pass |
| Disk | ≥350 GB free for all at once, or about 60 GB peak if processed month by month. Filtered parquet for 500 subs × 7 columns is likely a few GB |
| RAM | ~2–2.5 GB per decompressing process (2 GiB window) |

---

## 6. Verification steps (put the results in `data/MANIFEST.csv`)

1. **Torrent piece hashes:** in qBittorrent, right-click the torrent and choose **Force recheck**. The 12 selected files must show 100%. This checks every piece against the torrent's SHA-1 piece hashes, so a file that passes recheck matches what was uploaded. For the dataset ID, record the **infohash** (`ba051999…` or `3d426c47…`).
2. **Stream test:** run `zstd -t --long=31 D:\reddit_dumps\reddit\comments\RC_2024-01.zst`, or the script's full pass, with zero `json_errors`. Assert `json_errors / lines < 1e-4`, as the methods audit asks.
3. **SHA-256 of your copy** (always record it, for reproducibility):
   `Get-FileHash D:\reddit_dumps\reddit\comments\RC_2024-01.zst -Algorithm SHA256` (or `certutil -hashfile <file> SHA256`).
4. **Published checksums:** available only from Arctic Shift GitHub releases, and only for its own per-month files. VERIFIED:

| File (per-month AS torrent / Filen) | SHA-256 |
|---|---|
| RC_2024-04.zst | `ed0ae1526427931a4b03bf81e70a6d5dc60252b7bf308be3f53e00ebe923bb21` |
| RS_2024-04.zst | `441a94bd1fe89eda58266526ee4bc7f3dfedbf122a7a860334bd887b951e0698` |
| RC_2024-05.zst | `410f0c6749f9564c27a3755d49c16f353678ee3b082c70bb4b8c216df333a813` |
| RS_2024-05.zst | `2e642ae23273aa8a00bf34a02462b9f7f167e2f6ae1f2a355dd189ba099daf74` |
| RC_2024-06.zst* | `087827bcd994a73dc101a0215ab650ea11b7bfc1f72ee0a633ff4fca31bb1466` |
| RS_2024-06.zst* | `f398b4185b27cab8fb62f8f10747e8149eaa72b4355a97557d23a146a958cf25` |
| RC/RS_2024-01..03 | hashes published only for `.zst_blocks` (e.g. RC_2024-01.zst_blocks `5968e4bf…097a9`), **not** for the re-encoded `.zst` |

\* The 2024_06 release table labels these rows "RC_2024-05/RS_2024-05", apparently a typo since the hashes differ from 2024_05.

These hashes **will not match** the combined-torrent 2024-04..06 files, which have different sizes. Only use them with Fallback A.

5. **Content sanity:**
   - Check that `min/max(created_utc)` per file falls inside the month (UTC).
   - Check that the share of `author == "[deleted]"` is reported per month.
   - Look for daily volume dips (ID or time-gap audit, following Gaffney & Matias 2018).
   - When the API is back, spot-check 3 subreddits × 3 days against `/api/comments/search/aggregate`.

---

## 7. Completeness caveats and ethics

### 7.1 Who made the 2024 data and how

- **Pushshift stopped public collection in 2023.** Files from **2023-04 onward are collected by Arctic Shift (u/RaiderBDev, Arthur Heitmann) "through the official reddit API"**. The 2024-06 Academic Torrents citation reads "RaiderBDev. (2024)" (VERIFIED). The combined torrent says "collected by pushshift and u/RaiderBDev" (VERIFIED).
  - That Pushshift was cut off in May 2023 after Reddit's API change is background (UNVERIFIED here).
  - That Watchful1 repackaged the files is from a mirror of his r/pushshift post (UNVERIFIED snippet).
- **Excluded:** content from private or quarantined subreddits (VERIFIED).
- **Format (2023-04+):** objects are sorted by `created_utc` then `id`, keys are sorted, `body_html` is removed, and `retrieved_on` is added (VERIFIED).
- **Score snapshot (2023-11+):** every item was re-fetched about **36 h after creation**. `score`, `ups`, `num_comments`, `upvote_ratio` and similar fields are overwritten with the second value, and `_meta.retrieved_2nd_on` holds that time (VERIFIED). So **`score` is a ~36-hour snapshot**, not a final score. Say this in the paper. v0's use of `_meta.retrieved_2nd_on` matches this.
- **Deletions:** `_meta.was_deleted_later`, `_meta.was_initially_deleted` (body restored) and `_meta.removal_type` exist (VERIFIED).
  - Deleted accounts appear as `author: "[deleted]"`. Drop them for user-based recommenders and report the share.
  - Users can ask Arctic Shift to remove their data via a Google Form, and the maintainer filters them from dumps (issue #4, VERIFIED). Later dump versions can therefore differ slightly.
- **Known gaps:** completeness for 2024 is not documented, and no 2024-specific gap report was found (UNVERIFIED either way). Related evidence:
  - Issue #34 reported missing r/texas comments for 2023-06-13..28 (closed).
  - Issue #92 found `upvote_ratio` outside 0–1 in RS_2026-10.
  - The per-month and combined versions of 2024-04..06 differ in size, so the content may differ slightly.
  - Pushshift-era corpora have documented missing data (Gaffney & Matias 2018).

### 7.2 Terms and what to write

**Reddit Data API Terms** (redditinc.com, "Last Revised July 20, 2026", VERIFIED):
- commercial use, or "research in excess of rate limits", needs a separate agreement (§3.1);
- you may not "use or retain any User Content … beyond your approved use case" and must delete data not needed;
- no right to use User Content "for training a machine learning or AI model" without rightsholders' permission.

These terms govern the **API**. The dumps are a third-party archive whose licence field is "No license specified, the work may be protected by copyright" (VERIFIED on every AT page checked).

**Public Content Policy (May 2024):**
- TechCrunch (2024-05-09, VERIFIED) reports that access stays open for "research and other non-commercial" uses, while commercial use needs a contract and partners must honour user deletions.
- The policy page itself (support.reddithelp.com) returned 403, so it is UNVERIFIED.

**Reddit for Researchers** (OpenMined partnership; VERIFIED that the programme exists):
- A support article (`support.reddithelp.com/hc/en-us/articles/49381918834964`, 403 here) reportedly limits access to sponsored academics, excludes deleted content, and forbids re-identification (UNVERIFIED snippet).
- It is the officially sanctioned route if your instructor requires one.

**Suggested paper paragraph:**

> Data were obtained from community-maintained archives of public Reddit content (Arctic Shift monthly dumps, collected via the official Reddit API, distributed on Academic Torrents; files RC/RS_2024-01..06, infohash ba051999…, SHA-256 in Appendix X). Reddit has requested that such archives be withdrawn (July 2026), and the archive carries no licence. Its use here is non-commercial, for coursework only. Only six metadata fields were retained (author, subreddit, created_utc, id, link_id/parent_id, score); no text was stored. Usernames were replaced by salted SHA-256 pseudonyms before analysis, `[deleted]` authors and items flagged `was_deleted_later` were excluded, and only aggregated results are reported. No raw or pseudonymised record-level data are redistributed; the repository publishes code and aggregate statistics only. Scores are snapshots taken about 36 hours after posting. Private and quarantined subreddits are absent. We follow Reddit's Data API Terms and Public Content Policy as far as they apply, and the study [was reviewed by / did not require review by] <institution>.

Also cite Baumgartner et al. 2020 (Pushshift), the Arctic Shift GitHub repository, and Watchful1/PushshiftDumps.

---

## Sources (all opened 2026-12-22 unless marked)

| # | URL | What it supports | Status |
|---|---|---|---|
| 1 | https://github.com/ArthurHeitmann/arctic_shift | README: dumps, API, download tool, removal form | VERIFIED |
| 2 | https://github.com/ArthurHeitmann/arctic_shift/blob/master/download_links.md | Per-month torrent links for 2024-01..06; combined 2005-12..2025-12 torrent; 2024-04+ released as .zst only | VERIFIED |
| 3 | https://raw.githubusercontent.com/ArthurHeitmann/arctic_shift/master/file_content_explanations.md | Collection via official API; 36 h re-fetch; `_meta` fields; private/quarantined excluded | VERIFIED |
| 4 | https://raw.githubusercontent.com/ArthurHeitmann/arctic_shift/master/api/README.md | API base URL, endpoints, limits, rate limiting, "use the monthly dumps instead" | VERIFIED |
| 5 | https://api.github.com/repos/ArthurHeitmann/arctic_shift/releases/tags/2024_01 … 2024_06 | Release dates, Filen links, SHA-256 hashes | VERIFIED |
| 6 | https://github.com/ArthurHeitmann/arctic_shift/issues/13 , /issues/4 , /issues/34 , /issues/37 , /issues/92 , /pull/93 | API unsuitable for bulk; removal form; gap report; checksum advice; schema anomaly; UTF-8 chunk bug | VERIFIED (titles and bodies read via the GitHub API) |
| 7 | https://academictorrents.com/details/ba051999301b109eab37d16f027b3f49ade2de13 (+ `/tech&filelist=1`) | 2005-06..2024-12 torrent, 3.12 TB, per-file sizes, sources, no licence | VERIFIED |
| 8 | https://academictorrents.com/details/3d426c47c767d40f82c7ef0f47c3acacedd2bf44 (+ `/tech&filelist=1`) | 2005-12..2025-12 torrent, 3.80 TB, 488 files, same 2024-01..06 sizes | VERIFIED |
| 9 | https://academictorrents.com/details/ac88546145ca3227e2b90e51ab477c4527dd8b90 , …/deef710de36929e0aa77200fddda73c86142372c , …/ad4617a3e9c1f52405197fc088b28a8018e12a7a , …/4f60634d96d35158842cd58b495dc3b444d78b0d , …/dcdecc93ca9a9d758c045345112771cef5b4989a | Per-month torrents and sizes | VERIFIED |
| 10 | https://academictorrents.com/details/5969ae3e21bb481fea63bf649ec933c222c1f824 | 2024-02 per-month torrent | VERIFIED **404** |
| 11 | https://academictorrents.com/details/1614740ac8c94505e4ecb9d88be8bed7b6afddd4 (+ `/tech&filelist=1`) | Top-40k per-subreddit torrent to 2024-12, 79,925 files, example sizes | VERIFIED |
| 12 | https://academictorrents.com/details/3e3f64dee22dc304cdd2546254ca1f8e8ae542b4 | Top-40k per-subreddit torrent to 2025-12 (exists; file list not inspected) | VERIFIED (existence) |
| 13 | https://github.com/Watchful1/PushshiftDumps (README, scripts/combine_folder_multiprocess.py, filter_file.py, single_file.py via raw.githubusercontent.com) | Script options, lower-casing, `max_window_size=2**31`, 7× size warning | VERIFIED |
| 14 | https://arctic-shift.photon-reddit.com/download-tool , /api/posts/search?… , https://status.arctic-shift.photon-reddit.com/ | Site, API and status page down | VERIFIED (2026-12-22) |
| 15 | https://sciop.net/datasets/reddit | Takedown on 2026-07-23, uploaders complied; re-posts | VERIFIED |
| 16 | https://chatterapi.com/blog/pushshift-vs-pullpush-vs-arctic-shift | Watchful1's 2026-07-24 takedown post ("Upon reddit's request"); Arctic Shift status as of Oct 2026 | VERIFIED (that the blog says it); underlying Reddit post UNVERIFIED |
| 17 | https://redditinc.com/policies/data-api-terms | Last revised 2026-07-20; §3.1 research beyond rate limits; retention and ML clauses | VERIFIED (HTML retrieved with curl; WebFetch blocked) |
| 18 | https://techcrunch.com/2024/05/09/reddit-locks-down-its-public-data-in-new-content-policy-says-use-now-requires-a-contract/ | Public Content Policy: research and non-commercial use open; deletions honoured | VERIFIED |
| 19 | https://support.reddithelp.com/hc/en-us/articles/26410290525844-Public-Content-Policy | Policy text | UNVERIFIED (403) |
| 20 | https://support.reddithelp.com/hc/en-us/articles/49381918834964-Reddit-for-Researchers-Program | R4R eligibility and deleted-data rules | UNVERIFIED (403; search snippet only) |
| 21 | https://openmined.org/blog/reddit-for-researchers-beta-program-is-growing/ | R4R programme exists (OpenMined and Reddit) | VERIFIED |
| 22 | r/pushshift posts "Dump files from 2005-06 to 2024-12" (1i4mlqu) and "Separate dump files for the top 40k subreddits" (1itme1k) | Watchful1 announcements; Pushshift before 2023-04 and RaiderBDev after | UNVERIFIED (reddit.com not fetchable; seen via mirror snippets) |
| 23 | winget ids `qBittorrent.qBittorrent`, `Meta.Zstandard`; qBittorrent part-file behaviour | Install commands | UNVERIFIED |
