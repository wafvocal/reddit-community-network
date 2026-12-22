"""Tests for the bot rules."""

import polars as pl
import pytest

from redditnet.bots import flag_bots

CASES = {
    "askscience-ModTeam": "modteam",
    "ELI5_Modteam": "modteam",
    "donut-bot": "botname",
    "MinecraftModBot": "botname",
    "MAGIC_EYE_BOT": "botname",
    "redquill_bot": "botname",
    "bot_9812": "botname",
    "VisualMod": "known",
    "Abbot": None,
    "robot_fan": None,
    "botanist": None,
    "Bottle_Rocket": None,
    "ann": None,
}


@pytest.mark.parametrize(("name", "rule"), CASES.items())
def test_rules(name, rule):
    """Each name gets the expected rule, and look-alikes get none."""
    frame = flag_bots(pl.DataFrame({"author": [name]}), known=["VisualMod"])
    assert frame["bot_rule"][0] == rule
