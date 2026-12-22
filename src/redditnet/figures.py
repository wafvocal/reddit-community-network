"""Study figures, drawn from files in ``results/`` with the house style.

Each function takes the numbers it shows as arguments, so a title can
be checked against the same values the figure draws.
"""

import numpy as np

from redditnet import viz


def activity_figure(ccdf, actions, tails, title, source):
    """Draw the activity CCDF beside the Lorenz curve.

    Parameters
    ----------
    ccdf : polars.DataFrame
        Columns ``actions`` and ``share_at_least``.
    actions : numpy.ndarray
        Actions per user, for the Lorenz curve.
    tails : dict
        One row of ``results/tails.csv``.
    title : str
        Takeaway title.
    source : str
        Source line.

    Returns
    -------
    matplotlib.figure.Figure
    """
    fig, (left, right) = viz.new_figure(viz.FULL, 3.4, ncols=2)

    left.loglog(
        ccdf["actions"], ccdf["share_at_least"], color=viz.CONTEXT, lw=1.6
    )
    xmin, alpha = tails["xmin"], tails["alpha"]
    tail_share = tails["n_tail"] / tails["users"]
    xs = np.logspace(np.log10(xmin), np.log10(ccdf["actions"].max()), 40)
    left.loglog(
        xs,
        tail_share * (xs / xmin) ** (1 - alpha),
        color=viz.ACCENT,
        lw=1.6,
        ls="--",
    )
    left.axvline(xmin, color=viz.MUTED, lw=0.6, ls=":")
    left.annotate(
        f"power-law fit from {xmin:.0f}\nalpha = {alpha:.2f}",
        (xs[8], tail_share * (xs[8] / xmin) ** (1 - alpha)),
        xytext=(10, 6),
        textcoords="offset points",
        fontsize=8,
        color=viz.ACCENT,
    )
    left.set_xlabel("actions per user, Jan-Jun 2024")
    left.set_ylabel("share of users with at least x")
    left.set_title("a  Activity per user (log scales)")
    left.grid(axis="both")
    left.tick_params(which="minor", length=0)

    x = np.sort(actions)
    cum = np.concatenate([[0], np.cumsum(x) / x.sum()])
    pop = np.linspace(0, 1, cum.size)
    step = max(1, cum.size // 2000)
    right.plot(pop[::step], cum[::step], color=viz.ACCENT, lw=1.8)
    right.plot([0, 1], [0, 1], color=viz.CONTEXT, lw=1, ls="--")
    right.annotate(
        f"Gini {tails['gini']:.3f}\n"
        f"(95% CI {tails['gini_low']:.3f} to {tails['gini_high']:.3f})",
        (0.03, 0.82),
        fontsize=8,
        color=viz.INK,
    )
    right.set_xlabel("share of users, least active first")
    right.set_ylabel("share of all actions")
    right.set_title("b  Lorenz curve")
    right.set_xlim(0, 1)
    right.set_ylim(0, 1)
    right.grid(axis="both")

    viz.headline(fig, title, "Comments and posts per user in 500 subreddits")
    viz.source_line(fig, source)
    return fig
