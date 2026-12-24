"""Study figures, drawn from files in ``results/`` with the house style.

Each function takes the numbers it shows as arguments, so a title can
be checked against the same values the figure draws.
"""

import numpy as np
import polars as pl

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


def backbone_figure(table, title, source):
    """Draw next-month join AUC for each method and origin month.

    Parameters
    ----------
    table : polars.DataFrame
        ``results/backbone_test.csv``.
    title, source : str
        Takeaway title and source line.

    Returns
    -------
    matplotlib.figure.Figure
    """
    order = (
        table.group_by("method")
        .agg(pl.col("auc").mean().alias("mean"))
        .sort("mean")["method"]
        .to_list()
    )
    names = {
        "bicm": "BiCM (log-lift)",
        "noise_corrected": "Noise-corrected",
        "disparity": "Disparity filter",
        "cosine": "Cosine, no filter",
        "v0_inverted": "v0 inverted (control)",
        "popularity": "Popularity only",
    }
    colors = {"bicm": viz.ACCENT, "popularity": viz.SECOND}
    fig, ax = viz.new_figure(viz.FULL, 3.2)
    for y, method in enumerate(order):
        rows = table.filter(table["method"] == method)
        color = colors.get(method, viz.CONTEXT)
        ax.plot(
            [rows["auc"].min(), rows["auc"].max()],
            [y, y],
            color=color,
            lw=1.2,
            zorder=2,
        )
        ax.scatter(rows["auc"], [y] * rows.height, s=22, color=color, zorder=3)
        ax.annotate(
            f"{rows['auc'].mean():.3f}",
            (rows["auc"].max(), y),
            xytext=(6, 0),
            textcoords="offset points",
            va="center",
            fontsize=8,
            color=viz.INK,
        )
    ax.axvline(0.5, color=viz.MUTED, lw=0.8, ls=":")
    ax.annotate(
        "chance",
        (0.5, len(order) - 0.6),
        xytext=(3, 0),
        textcoords="offset points",
        fontsize=7.5,
        color=viz.MUTED,
    )
    ax.set_yticks(range(len(order)), [names[m] for m in order])
    ax.set_xlabel("AUC for next-month joins (each dot is one origin month)")
    ax.grid(axis="x")
    ax.grid(axis="y", visible=False)
    viz.headline(
        fig,
        title,
        "Score of a candidate subreddit: summed edge weight from the "
        "subreddits a user was active in",
    )
    viz.source_line(fig, source)
    return fig


def role_figure(table, labels, title, source, gateway_column):
    """Draw the role plane with point size set by gateway score.

    Parameters
    ----------
    table : polars.DataFrame
        ``results/communities.csv``.
    labels : int
        Number of subreddits to name, highest gateway score first.
    title, source : str
        Takeaway title and source line.
    gateway_column : str
        Column of the gateway score.

    Returns
    -------
    matplotlib.figure.Figure
    """
    fig, ax = viz.new_figure(viz.FULL, 3.6)
    p = table["participation"].to_numpy()
    z = table["within_z"].to_numpy()
    g = table[gateway_column].to_numpy().astype(float)
    size = 6 + 60 * g / max(g.max(), 1)
    top = np.argsort(-g)[:labels]
    ax.scatter(p, z, s=size, color=viz.CONTEXT, alpha=0.7, lw=0, zorder=2)
    ax.scatter(p[top], z[top], s=size[top], color=viz.ACCENT, lw=0, zorder=3)
    # Labels in a column right of the points, spaced so none overlap,
    # each joined to its point by a thin leader line.
    x_text = p.max() + 0.04
    order = top[np.argsort(-z[top])]
    gap = 0.07 * (z.max() - z.min())
    y_text = []
    for k in order:
        y = z[k] if not y_text else min(z[k], y_text[-1] - gap)
        y_text.append(y)
    for k, y in zip(order, y_text, strict=True):
        ax.annotate(
            table["subreddit"][int(k)],
            (p[k], z[k]),
            xytext=(x_text, y),
            textcoords="data",
            va="center",
            fontsize=8,
            color=viz.INK,
            arrowprops={"arrowstyle": "-", "color": viz.MUTED, "lw": 0.5},
        )
    ax.set_xlim(right=x_text + 0.17)
    # Guimera and Amaral (2005) role boundaries.
    ax.axvline(0.62, color=viz.MUTED, lw=0.6, ls=":")
    ax.axhline(2.5, color=viz.MUTED, lw=0.6, ls=":")
    ax.set_xlabel("participation coefficient (0: one community, 1: spread)")
    ax.set_ylabel("within-community z-score")
    ax.grid(axis="both")
    viz.headline(
        fig,
        title,
        "Each point is a subreddit; larger points have more gateway links "
        "into other communities",
    )
    viz.source_line(fig, source)
    return fig


def matrix_figure(weights, labels, title, source):
    """Draw the backbone as a matrix ordered by community.

    Parameters
    ----------
    weights : numpy.ndarray
        BiCM backbone weighted by log-lift.
    labels : numpy.ndarray
        Community of each subreddit, 0 the largest.
    title, source : str
        Takeaway title and source line.

    Returns
    -------
    matplotlib.figure.Figure
    """
    order = np.lexsort((-weights.sum(axis=1), labels))
    w = weights[np.ix_(order, order)]
    fig, ax = viz.new_figure(4.6, 4.4)
    shown = np.where(w > 0, w, np.nan)
    image = ax.imshow(
        shown,
        cmap=viz.SEQUENTIAL,
        interpolation="nearest",
        vmin=0,
        vmax=np.nanpercentile(shown, 99),
    )
    bounds = np.cumsum(np.bincount(labels))[:-1] - 0.5
    for b in bounds:
        ax.axhline(b, color=viz.INK, lw=0.5)
        ax.axvline(b, color=viz.INK, lw=0.5)
    ax.set_xticks([])
    ax.set_yticks([])
    ax.set_xlabel("subreddits, grouped by community")
    bar = fig.colorbar(image, ax=ax, shrink=0.7)
    bar.set_label("log(observed / expected shared users)")
    viz.headline(fig, title, "Blank cells: pairs not in the BiCM backbone")
    viz.source_line(fig, source)
    return fig
