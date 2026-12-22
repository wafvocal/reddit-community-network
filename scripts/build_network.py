"""Build pooled and monthly co-occurrence counts.

    python scripts/build_network.py

For the pooled six months and for each month, writes
``data/processed/network_<label>.npz`` with the shared-user matrix
(``cooc``), the subreddit degrees (``sub_degree``) and the number of
users at each user degree (``user_degree_hist``), which is all the BiCM
needs. A summary goes to ``results/network_summary.csv``.
"""

from pathlib import Path

import numpy as np
import polars as pl

from redditnet import config
from redditnet.network import cooccurrence, degrees, incidence

ROOT = Path(__file__).resolve().parent.parent


def main():
    """Build and save every network."""
    cfg = config.load()
    interim = ROOT / cfg["paths"]["interim"]
    processed = ROOT / cfg["paths"]["processed"]
    processed.mkdir(parents=True, exist_ok=True)
    inter = pl.read_parquet(interim / "interactions.parquet")
    n_users = int(inter["user_id"].max()) + 1
    n_subs = cfg["universe"]["size"]

    labels = {"pooled": None} | {m: [m] for m in cfg["study"]["months"]}
    summary = []
    for label, months in labels.items():
        matrix = incidence(inter, n_users, n_subs, months)
        cooc = cooccurrence(matrix)
        user_deg, sub_deg = degrees(matrix)
        hist = np.bincount(user_deg, minlength=n_subs + 1)
        np.savez_compressed(
            processed / f"network_{label}.npz",
            cooc=cooc,
            sub_degree=sub_deg,
            user_degree_hist=hist,
        )
        off = cooc[np.triu_indices(n_subs, k=1)]
        summary.append(
            {
                "network": label,
                "users": len(user_deg),
                "memberships": int(matrix.nnz),
                "mean_subreddits_per_user": round(float(user_deg.mean()), 3),
                "pairs_with_shared_users": int((off > 0).sum()),
                "pairs": len(off),
            }
        )
        print(summary[-1], flush=True)
    results = ROOT / cfg["paths"]["results"]
    pl.DataFrame(summary).write_csv(results / "network_summary.csv")


if __name__ == "__main__":
    main()
