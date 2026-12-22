"""Build the pseudonymised interaction table from the monthly files.

    python scripts/build_interactions.py

Steps: aggregate each month to (author, subreddit) counts, flag bots by
name, drop them, replace authors by salted-hash ids, and write
``data/interim/interactions.parquet`` (no names) and
``data/interim/users.parquet`` (ids and hashes). Two aggregate tables go
to ``results/``: the rows, users and actions kept at each step
(``flow.csv``) and the accounts and actions removed by each bot rule
(``bot_rules.csv``). Author names stay in memory only.
"""

import os
from pathlib import Path

import polars as pl

from redditnet import config
from redditnet.bots import flag_bots
from redditnet.load import (
    aggregate_month,
    assign_ids,
    get_salt,
    hash_month,
    read_universe,
)

ROOT = Path(__file__).resolve().parent.parent


def load_env(path):
    """Read KEY=value lines from a .env file into the environment."""
    if not path.exists():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        if "=" in line and not line.lstrip().startswith("#"):
            key, value = line.split("=", 1)
            os.environ.setdefault(key.strip(), value.strip())


def main():
    """Run the steps and write the outputs."""
    load_env(ROOT / ".env")
    cfg = config.load()
    raw = ROOT / cfg["paths"]["raw"] / "route_a"
    months = cfg["study"]["months"]
    excluded = cfg["users"]["excluded_authors"]

    known = cfg["users"]["known_bots"]
    universe = read_universe(ROOT / "data" / "reference" / "universe_v0.csv")
    salt = get_salt()

    # One month at a time: the bot rules use names only, so no step
    # needs all months at once, and names never leave memory.
    flow = {
        "excluding [deleted] and AutoModerator": [0, 0],
        "excluding bots": [0, 0],
    }
    bot_accounts = {}
    hashed = []
    for month in months:
        frame = aggregate_month(raw, month, excluded)
        actions = frame["n_comments"].sum() + frame["n_posts"].sum()
        flow["excluding [deleted] and AutoModerator"][0] += frame.height
        flow["excluding [deleted] and AutoModerator"][1] += int(actions)
        names = flag_bots(frame.select("author").unique(), known=known)
        names = names.filter(pl.col("bot_rule").is_not_null())
        for name, rule in names.iter_rows():
            bot_accounts[name] = rule
        bot_actions = (
            frame.join(names, on="author")
            .group_by("bot_rule")
            .agg(
                (pl.col("n_comments").sum() + pl.col("n_posts").sum()).alias(
                    "actions"
                )
            )
        )
        for rule, value in bot_actions.iter_rows():
            flow.setdefault(f"actions by {rule}", [0, 0])[1] += int(value)
        frame = frame.filter(
            ~pl.col("author").is_in(names["author"].implode())
        )
        flow["excluding bots"][0] += frame.height
        flow["excluding bots"][1] += int(
            frame["n_comments"].sum() + frame["n_posts"].sum()
        )
        hashed.append(hash_month(frame, salt, universe))
        del frame
        print(f"{month}: done", flush=True)

    interactions, users = assign_ids(hashed)
    rules = (
        pl.DataFrame(
            {"bot_rule": list(bot_accounts.values())},
            schema={"bot_rule": pl.Utf8},
        )
        .group_by("bot_rule")
        .agg(pl.len().alias("accounts"))
        .join(
            pl.DataFrame(
                [
                    {
                        "bot_rule": k.removeprefix("actions by "),
                        "actions": v[1],
                    }
                    for k, v in flow.items()
                    if k.startswith("actions by ")
                ]
            ),
            on="bot_rule",
        )
        .sort("bot_rule")
    )
    flow = pl.DataFrame(
        [
            {"step": k, "user_subreddit_month_rows": v[0], "actions": v[1]}
            for k, v in flow.items()
            if not k.startswith("actions by ")
        ]
    ).with_columns(pl.Series("users", [None, users.height], dtype=pl.UInt32))

    interim = ROOT / cfg["paths"]["interim"]
    interim.mkdir(parents=True, exist_ok=True)
    interactions.write_parquet(interim / "interactions.parquet")
    users.write_parquet(interim / "users.parquet")

    results = ROOT / cfg["paths"]["results"]
    results.mkdir(parents=True, exist_ok=True)
    flow.write_csv(results / "flow.csv")
    rules.write_csv(results / "bot_rules.csv")
    print(flow)
    print(rules)
    print(f"{interactions.height:,} rows, {users.height:,} users")


if __name__ == "__main__":
    main()
