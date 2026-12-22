"""Render tests for the study figures."""

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import polars as pl

from redditnet.figures import activity_figure


def test_activity_figure_renders(tmp_path):
    """The activity figure draws two panels and saves."""
    rng = np.random.default_rng(0)
    actions = np.floor(rng.pareto(1.5, 5000) * 3) + 1
    ccdf = pl.DataFrame(
        {"actions": [1.0, 10.0, 100.0], "share_at_least": [1.0, 0.2, 0.01]}
    )
    tails = {
        "xmin": 10.0,
        "alpha": 2.5,
        "n_tail": 1000,
        "users": 5000,
        "gini": 0.6,
        "gini_low": 0.59,
        "gini_high": 0.61,
    }
    fig = activity_figure(ccdf, actions, tails, "Title", "Source")
    assert len(fig.axes) == 2
    fig.savefig(tmp_path / "f.png")
    plt.close(fig)
