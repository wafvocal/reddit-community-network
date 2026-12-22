"""Flag bot and moderator accounts by name rules and a short list.

Three rules, applied to author names before pseudonymisation:

- ``modteam``: names ending in "ModTeam" (moderator notice accounts);
- ``botname``: "bot" as a separate word at the end of a name
  (``-bot``, ``_bot``, ``_BOT``, CamelCase ``...Bot``), or a name that
  is or starts with "bot" followed by a separator;
- ``known``: moderator bots without such a name, listed in the config.

High volume alone is not a rule: the heaviest accounts without a bot
name look like human users, and the top-2% sensitivity run covers them.
"""

import polars as pl

MODTEAM = r"(?i)modteam$"
BOTNAME = r"([-_]bot$|[-_]BOT$|[a-z0-9]Bot$|^(?i)bot$|^(?i)bot[-_])"


def flag_bots(authors, known=()):
    """Return the bot rule that matches each author, or null.

    Parameters
    ----------
    authors : polars.DataFrame
        Must have an ``author`` column.
    known : sequence of str
        Exact names of known bots without a bot-like name.

    Returns
    -------
    polars.DataFrame
        The input with a ``bot_rule`` column: "modteam", "known",
        "botname" or null.
    """
    name = pl.col("author")
    return authors.with_columns(
        pl.when(name.str.contains(MODTEAM))
        .then(pl.lit("modteam"))
        .when(name.is_in(list(known)))
        .then(pl.lit("known"))
        .when(name.str.contains(BOTNAME))
        .then(pl.lit("botname"))
        .otherwise(None)
        .alias("bot_rule")
    )
