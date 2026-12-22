"""Download the route-A monthly Parquet files and write a manifest.

    python scripts/download_data.py            # all months
    python scripts/download_data.py --month 2024-03
    python scripts/download_data.py --from-folder D:/reddit/data

With ``--from-folder``, files named ``comments_YYYY-MM.parquet`` and
``submissions_YYYY-MM.parquet`` are copied from a local folder (for
example the v0 working copy) instead of downloaded; a month missing
there is still downloaded.

Files go to data/raw/route_a/. Each file's size is checked against
data/sources.yaml where it is known, and its SHA-256 is recorded in
data/raw/route_a/MANIFEST.csv so later stages can prove which bytes
they read. Existing files are not downloaded again.
"""

import argparse
import csv
import datetime as dt
import hashlib
import shutil
from pathlib import Path

import polars as pl
import yaml

ROOT = Path(__file__).resolve().parent.parent
SOURCES = ROOT / "data" / "sources.yaml"
OUT = ROOT / "data" / "raw" / "route_a"


def sha256(path, chunk=2**20):
    """Return the SHA-256 hex digest of a file."""
    digest = hashlib.sha256()
    with Path(path).open("rb") as handle:
        while block := handle.read(chunk):
            digest.update(block)
    return digest.hexdigest()


def main():
    """Fetch or import each month, then write the manifest."""
    import gdown  # optional dependency: pip install ".[data]"

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--month", help="one month, e.g. 2024-03")
    parser.add_argument(
        "--from-folder", type=Path, help="copy matching files from this folder"
    )
    args = parser.parse_args()

    sources = yaml.safe_load(SOURCES.read_text(encoding="utf-8"))
    OUT.mkdir(parents=True, exist_ok=True)
    rows, problems = [], []
    for month, kinds in sources["route_a"].items():
        if args.month and month != args.month:
            continue
        for kind, entry in kinds.items():
            path = OUT / f"{kind}_{month}.parquet"
            local = args.from_folder / path.name if args.from_folder else None
            if not path.exists() and local is not None and local.exists():
                shutil.copy2(local, path)
            if not path.exists():
                try:
                    got = gdown.download(
                        id=entry["id"], output=str(path), quiet=False
                    )
                except Exception as error:  # gdown raises on private files
                    got = None
                    reason = str(error).splitlines()[0]
                else:
                    reason = "no file returned"
                if got is None:
                    problems.append(f"{month} {kind}: {reason}")
                    continue
            size = path.stat().st_size
            failed = len(problems)
            expected = entry.get("bytes")
            expected_rows = entry.get("rows")
            if expected_rows is not None:
                # Rebuilt files are checked by row count, because their
                # bytes depend on the library version that wrote them.
                got = pl.scan_parquet(path).select(pl.len()).collect()
                if got.item() != expected_rows:
                    problems.append(
                        f"{month} {kind}: {got.item()} rows, expected "
                        f"{expected_rows}; rebuild it with "
                        "scripts/rebuild_month.py"
                    )
            elif expected is not None and size != expected:
                problems.append(
                    f"{month} {kind}: {size} bytes, expected {expected}"
                )
            if len(problems) > failed:
                # Move a failing file out of the way of later steps.
                path.rename(path.with_suffix(".failed.parquet"))
                continue
            rows.append(
                [
                    month,
                    kind,
                    path.name,
                    size,
                    sha256(path),
                    dt.date.today().isoformat(),
                ]
            )

    manifest = OUT / "MANIFEST.csv"
    done = {(r[0], r[1]) for r in rows}
    if manifest.exists():
        with manifest.open(encoding="utf-8") as handle:
            old = list(csv.reader(handle))[1:]
        rows += [r for r in old if (r[0], r[1]) not in done]
        rows.sort(key=lambda r: (r[0], r[1]))
    with manifest.open("w", newline="", encoding="utf-8") as handle:
        out = csv.writer(handle)
        out.writerow(
            ["month", "kind", "file", "bytes", "sha256", "downloaded"]
        )
        out.writerows(rows)
    print(f"{len(rows)} files recorded in {OUT / 'MANIFEST.csv'}")
    for problem in problems:
        print("PROBLEM:", problem)
    if problems:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
