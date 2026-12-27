"""Study figures, drawn from files in ``results/`` with the house style.

Each function takes the numbers it shows as arguments, so a title can
be checked against the same values the figure draws.
"""

import matplotlib.patches as mpatches
import matplotlib.ticker as mticker
import numpy as np
import polars as pl

from redditnet import viz


def lorenz_points(actions, points=2000):
    """Return about ``points`` (share of users, share of actions) pairs.

    Users are sorted from least to most active. The subsample keeps
    both ends, so the curve runs from (0, 0) to (1, 1).
    """
    x = np.sort(np.asarray(actions))
    cum = np.concatenate([[0.0], np.cumsum(x) / x.sum()])
    pop = np.linspace(0, 1, cum.size)
    step = max(1, cum.size // points)
    keep = np.unique(np.r_[np.arange(0, cum.size, step), cum.size - 1])
    return pop[keep], cum[keep]


def activity_figure(ccdf, actions, tails, title, source, lorenz=None):
    """Draw the activity CCDF beside the Lorenz curve.

    Parameters
    ----------
    ccdf : polars.DataFrame
        Columns ``actions`` and ``share_at_least``.
    actions : numpy.ndarray
        Actions per user, for the Lorenz curve; may be None when
        ``lorenz`` is given.
    tails : dict
        One row of ``results/tails.csv``.
    lorenz : tuple of numpy.ndarray, optional
        Precomputed Lorenz points from ``lorenz_points``.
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

    pop, cum = lorenz_points(actions) if lorenz is None else lorenz
    right.plot(pop, cum, color=viz.ACCENT, lw=1.8)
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
    """Draw each method's AUC gap to the popularity baseline.

    Bars show the mean gap over the origin months and small dots the
    gap in each month, so the reader compares every backbone with the
    simplest predictor at a glance.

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
    wide = table.pivot(on="method", index="origin", values="auc")
    pop = wide["popularity"]
    names = {
        "cosine": "Cosine similarity",
        "disparity": "Disparity filter",
        "bicm": "BiCM (validated)",
        "noise_corrected": "Noise-corrected",
        "v0_inverted": "Inverted filter (control)",
    }
    colors = {
        "cosine": viz.ACCENT,
        "bicm": viz.SECOND,
        "noise_corrected": viz.SECOND,
    }
    gaps = {m: (wide[m] - pop).to_numpy() for m in names}
    order = sorted(names, key=lambda m: gaps[m].mean())
    fig, ax = viz.new_figure(viz.FULL, 3.0)
    for y, method in enumerate(order):
        gap = gaps[method]
        ax.barh(
            y,
            gap.mean(),
            height=0.55,
            color=colors.get(method, viz.CONTEXT),
            zorder=2,
        )
        ax.scatter(
            gap,
            [y] * gap.size,
            s=9,
            color=viz.INK,
            alpha=0.55,
            zorder=3,
            lw=0,
        )
        end = gap.mean()
        ax.annotate(
            f"{end:+.3f}",
            (min(end, gap.min()) if end < 0 else max(end, gap.max()), y),
            xytext=(-5 if end < 0 else 5, 0),
            textcoords="offset points",
            ha="right" if end < 0 else "left",
            va="center",
            fontsize=8,
            color=viz.INK,
        )
    ax.axvline(0, color=viz.INK, lw=0.9, zorder=4)
    ax.annotate(
        f"popularity alone\n(AUC {pop.mean():.3f})",
        (0, len(order) - 0.45),
        xytext=(4, 0),
        textcoords="offset points",
        va="center",
        fontsize=7.5,
        color=viz.MUTED,
    )
    ax.set_yticks(range(len(order)), [names[m] for m in order])
    ax.set_ylim(-0.6, len(order) - 0.1)
    ax.set_xlim(min(g.min() for g in gaps.values()) - 0.06, 0.1)
    ax.set_xlabel("AUC gap to a popularity-only ranking of next-month joins")
    ax.grid(axis="x")
    ax.grid(axis="y", visible=False)
    viz.headline(
        fig,
        title,
        "Bars: mean gap over four origin months; dots: each month. Right "
        "of the line predicts joins better than popularity alone",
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
        "Each point is a subreddit; larger points have more gateway edges "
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
    edges = np.r_[-0.5, bounds, len(labels) - 0.5]
    mids = (edges[:-1] + edges[1:]) / 2
    wide = np.diff(edges) >= 15  # skip labels on very small blocks
    ax.set_xticks(mids[wide], [f"C{c + 1}" for c in np.nonzero(wide)[0]])
    ax.set_yticks(mids[wide], [f"C{c + 1}" for c in np.nonzero(wide)[0]])
    ax.tick_params(length=0)
    ax.grid(False)
    ax.set_xlabel("subreddits, grouped by community (C1 largest)")
    bar = fig.colorbar(image, ax=ax, shrink=0.7)
    bar.set_label("log(observed / expected shared users)")
    viz.headline(
        fig,
        title,
        "Each cell is a pair of subreddits, ordered by community; blank "
        "cells are pairs outside the backbone",
    )
    viz.source_line(fig, source)
    return fig


def metagraph_figure(weights, labels, names, title, source, top=3, users=None):
    """Draw communities as nodes linked by backbone density.

    Parameters
    ----------
    weights : numpy.ndarray
        BiCM backbone weighted by log-lift.
    labels : numpy.ndarray
        Community of each subreddit, 0 the largest.
    names : sequence of str
        Subreddit names in the order of ``weights``.
    title, source : str
        Takeaway title and source line.
    top : int
        Subreddits named per community.
    users : numpy.ndarray, optional
        Users per subreddit; if given, communities are named by their
        largest subreddits, otherwise by summed log-lift.

    Returns
    -------
    matplotlib.figure.Figure
    """
    k = int(labels.max()) + 1
    onehot = np.eye(k)[labels]
    links = onehot.T @ (weights > 0) @ onehot  # backbone pairs between
    pairs = onehot.sum(0)[:, None] * onehot.sum(0)[None, :]
    np.fill_diagonal(pairs, onehot.sum(0) * (onehot.sum(0) - 1))
    density = np.divide(
        links, pairs, out=np.zeros_like(links), where=pairs > 0
    )
    angle = np.linspace(np.pi / 2, np.pi / 2 - 2 * np.pi, k, endpoint=False)
    xy = np.c_[np.cos(angle), np.sin(angle)]
    size = onehot.sum(0)
    strength = weights.sum(axis=1) if users is None else users

    fig, ax = viz.new_figure(viz.FULL, 3.9)
    off = density[np.triu_indices(k, 1)]
    scale = off.max() if off.size and off.max() > 0 else 1
    for a in range(k):
        for b in range(a + 1, k):
            if density[a, b] > 0:
                ax.plot(
                    *xy[[a, b]].T,
                    color=viz.ACCENT,
                    lw=0.4 + 5 * density[a, b] / scale,
                    alpha=0.25 + 0.6 * density[a, b] / scale,
                    zorder=1,
                    solid_capstyle="round",
                )
    ax.scatter(
        *xy.T,
        s=40 + 4 * size,
        color=viz.ACCENT,
        zorder=3,
        edgecolor=viz.PAPER,
        lw=2,
    )
    for c in range(k):
        members = np.nonzero(labels == c)[0]
        lead = members[np.argsort(-strength[members])][:top]
        n = int(size[c])
        head = f"C{c + 1}: {n} subreddit{'s' if n != 1 else ''}"
        if n > 1:
            head += f", {density[c, c]:.0%} of pairs linked"
        text = head + "\n" + ", ".join(names[m] for m in lead)
        ha = (
            "left"
            if xy[c, 0] > 0.05
            else "right"
            if xy[c, 0] < -0.05
            else "center"
        )
        ax.annotate(
            text,
            xy[c],
            xytext=(xy[c] * 1.28),
            ha=ha,
            va="center",
            fontsize=7.5,
            color=viz.INK,
        )
    ax.set_xlim(-2.0, 2.0)
    ax.set_ylim(-1.35, 1.3)
    ax.set_aspect("equal")
    ax.axis("off")
    viz.headline(
        fig,
        title,
        "Node size: subreddits in the community. Line width: share of "
        "pairs between two communities kept in the backbone",
    )
    viz.source_line(fig, source)
    return fig


def shap_figure(table, title, source):
    """Draw each feature's share of mean absolute SHAP value.

    Parameters
    ----------
    table : polars.DataFrame
        ``results/join_model_shap.csv``.
    title, source : str
        Takeaway title and source line.

    Returns
    -------
    matplotlib.figure.Figure
    """
    names = {
        "candidate_size": "Size of the candidate subreddit",
        "bicm_log_lift": "Shared-user excess with the user's subreddits",
        "gateway_edges": "Gateway links from the user's subreddits",
        "within_z": "Candidate's centrality in its community",
        "user_breadth": "Number of subreddits the user is in",
        "same_community_share": "User's subreddits in its community",
        "participation": "Candidate's spread across communities",
        "user_activity": "User's comments and posts",
        "candidate_growth": "Growth of the candidate since last month",
    }
    colors = {
        "activity": viz.CONTEXT,
        "structure": viz.ACCENT,
        "roles": viz.SECOND,
    }
    t = table.sort("share")
    fig, ax = viz.new_figure(viz.FULL, 3.4)
    y = np.arange(t.height)
    ax.barh(y, t["share"], color=[colors[g] for g in t["group"]], height=0.62)
    for yy, v in zip(y, t["share"], strict=True):
        ax.annotate(
            f"{v:.0%}",
            (v, yy),
            xytext=(4, 0),
            textcoords="offset points",
            va="center",
            fontsize=8,
        )
    ax.set_yticks(y, [names[f] for f in t["feature"]])
    ax.set_xlabel("share of the model's mean absolute SHAP value")
    ax.xaxis.set_major_formatter(mticker.PercentFormatter(1.0, decimals=0))
    ax.grid(axis="x")
    ax.grid(axis="y", visible=False)
    totals = t.group_by("group").agg(pl.col("share").sum())
    share = dict(totals.iter_rows())
    handles = [
        mpatches.Patch(color=colors[g], label=f"{g} ({share[g]:.0%})")
        for g in ("activity", "structure", "roles")
    ]
    ax.legend(handles=handles, loc="lower right", frameon=False, fontsize=8)
    viz.headline(
        fig,
        title,
        "Share of mean absolute SHAP value by feature, for joins in June "
        "predicted from activity up to May",
    )
    viz.source_line(fig, source)
    return fig


REC_NAMES = {
    "popularity": "Popularity",
    "item_knn": "Item kNN",
    "ease": "EASE",
    "rp3beta": "RP3beta",
}


def recommender_figure(table, pairs, title, source):
    """Draw June gains over popularity and reach for each recommender.

    Parameters
    ----------
    table : polars.DataFrame
        ``results/recommender_test.csv``.
    pairs : polars.DataFrame
        ``results/recommender_pairs.csv``; the ``vs_popularity`` rows
        give each model's NDCG@10 gain and its 95% interval.
    title, source : str
        Takeaway title and source line.

    Returns
    -------
    matplotlib.figure.Figure
    """
    gains = pairs.filter(pl.col("family") == "vs_popularity").sort(
        "difference"
    )
    order = gains["a"].to_list()
    fig, (left, right) = viz.new_figure(viz.FULL, 2.8, ncols=2, sharey=True)
    for y, row in enumerate(gains.iter_rows(named=True)):
        left.plot(
            [row["ci_low"], row["ci_high"]], [y, y], color=viz.ACCENT, lw=2
        )
        left.scatter(row["difference"], y, s=28, color=viz.ACCENT, zorder=3)
        left.annotate(
            f"+{row['difference']:.3f}",
            (row["ci_high"], y),
            xytext=(6, 0),
            textcoords="offset points",
            va="center",
            fontsize=8,
            color=viz.INK,
        )
    left.axvline(0, color=viz.MUTED, lw=0.8, ls=":")
    left.set_xlim(-0.004, gains["ci_high"].max() * 1.3)
    left.set_xlabel("NDCG@10 gain over popularity (95% CI)")
    left.set_title("a  Accuracy", loc="left", fontweight="bold")

    reach = {r["model"]: r for r in table.iter_rows(named=True)}
    pop = reach["popularity"]["outside_share"]
    for y, model in enumerate(order):
        value = reach[model]["outside_share"]
        right.plot([pop, value], [y, y], color=viz.CONTEXT, lw=1)
        right.scatter(value, y, s=28, color=viz.ACCENT, zorder=3)
        right.annotate(
            f"{value:.0%}",
            (value, y),
            xytext=(0, 7),
            textcoords="offset points",
            ha="center",
            fontsize=8,
            color=viz.INK,
        )
    right.axvline(pop, color=viz.SECOND, lw=1.2)
    right.annotate(
        f"popularity {pop:.0%}",
        (pop, len(order) - 0.55),
        xytext=(-4, 0),
        textcoords="offset points",
        ha="right",
        fontsize=7.5,
        color=viz.INK,
    )
    right.xaxis.set_major_formatter(mticker.PercentFormatter(1.0, decimals=0))
    right.set_xlim(0.4, 0.8)
    right.set_xlabel("top 10 outside the home community")
    right.set_title("b  Reach", loc="left", fontweight="bold")
    left.set_yticks(range(len(order)), [REC_NAMES[m] for m in order])
    left.set_ylim(-0.6, len(order) - 0.3)
    for ax in (left, right):
        ax.grid(axis="x")
        ax.grid(axis="y", visible=False)
    viz.headline(
        fig,
        title,
        "June 2024 joins; models tuned on May. The 0.001 gap between EASE "
        "and RP3beta was left untested",
    )
    viz.source_line(fig, source)
    return fig


def tradeoff_figure(curve, title, source):
    """Draw NDCG@10 against discovery for each re-ranking lambda.

    Parameters
    ----------
    curve : polars.DataFrame
        ``results/recommender_lambda.csv``.
    title, source : str
        Takeaway title and source line.

    Returns
    -------
    matplotlib.figure.Figure
    """
    fig, ax = viz.new_figure(viz.FULL, 3.4)
    for stage, color in (("May", viz.CONTEXT), ("June", viz.THIRD)):
        rows = curve.filter(pl.col("stage") == stage).sort("lambda")
        ax.plot(
            rows["outside_share"],
            rows["ndcg"],
            color=color,
            lw=1.6,
            marker="o",
            ms=4,
            zorder=2,
        )
        viz.label_end(
            ax,
            rows["outside_share"][-1],
            rows["ndcg"][-1],
            "May (tuning)" if stage == "May" else "June (test)",
            color=viz.MUTED if stage == "May" else viz.INK,
        )
        if stage == "June":
            for i, r in enumerate(rows.iter_rows(named=True)):
                first = i == 0  # keep the first label clear of the y axis
                ax.annotate(
                    f"\u03bb {r['lambda']:.1f}",
                    (r["outside_share"], r["ndcg"]),
                    xytext=(8, -4) if first else (-8, -4),
                    textcoords="offset points",
                    ha="left" if first else "right",
                    va="top",
                    fontsize=7,
                    color=viz.MUTED,
                )
            pick = rows.filter(pl.col("chosen"))
            ax.scatter(
                pick["outside_share"],
                pick["ndcg"],
                s=70,
                facecolor="none",
                edgecolor=viz.INK,
                lw=1.2,
                zorder=3,
            )
    ax.margins(y=0.12)  # room for the labels under the lowest point
    ax.set_xlabel("share of the top 10 outside the user's home community")
    ax.set_ylabel("NDCG@10")
    ax.xaxis.set_major_formatter(mticker.PercentFormatter(1.0, decimals=0))
    viz.headline(
        fig,
        title,
        "Each point is one re-ranking weight \u03bb; the circle marks the "
        "weight chosen on May by the 5% rule",
    )
    viz.source_line(fig, source)
    return fig


def pipeline_figure(stages, analyses, title, subtitle, source):
    """Draw the study pipeline as a flow of boxes.

    Parameters
    ----------
    stages : list of (str, str)
        Shared processing steps, left to right: a bold name and a short
        description.
    analyses : list of (str, str)
        The analyses that branch from the last stage, each a research
        question label and a short description.
    title, subtitle, source : str
        Takeaway title, reading guide and source line.

    Returns
    -------
    matplotlib.figure.Figure
    """
    fig, ax = viz.new_figure(viz.FULL, 2.9)
    ax.set_xlim(-1, 101)
    ax.set_ylim(3, 47)
    ax.axis("off")

    def box(x, y, w, h, head, body, color):
        """Draw one rounded box with a bold head and a muted body."""
        ax.add_patch(
            mpatches.FancyBboxPatch(
                (x, y),
                w,
                h,
                boxstyle="round,pad=0.3,rounding_size=1.0",
                facecolor=viz.PAPER,
                edgecolor=color,
                lw=1.2,
                zorder=2,
            )
        )
        ax.text(
            x + w / 2,
            y + h - 1.6,
            head,
            ha="center",
            va="top",
            fontsize=7.5,
            fontweight="semibold",
            color=viz.INK,
            zorder=3,
        )
        ax.text(
            x + w / 2,
            y + h - 5.6,
            body,
            ha="center",
            va="top",
            fontsize=6.5,
            color=viz.MUTED,
            linespacing=1.25,
            zorder=3,
        )

    def arrow(start, end):
        """Draw a gray arrow from ``start`` to ``end``."""
        ax.annotate(
            "",
            xy=end,
            xytext=start,
            arrowprops={
                "arrowstyle": "-|>",
                "color": viz.CONTEXT,
                "lw": 1.0,
                "shrinkA": 0,
                "shrinkB": 0,
            },
            zorder=1,
        )

    # Shared steps along the top, left to right.
    gap, top, high = 3.0, 33.0, 12.5
    width = (100 - (len(stages) - 1) * gap) / len(stages)
    for i, (head, body) in enumerate(stages):
        x = i * (width + gap)
        box(x, top, width, high, head, body, viz.ACCENT)
        if i:
            arrow((x - gap + 0.4, top + high / 2), (x - 0.4, top + high / 2))

    # One line down from the last step, then a short drop to each
    # analysis, so the branching reads as a bus.
    k = len(analyses)
    small = (100 - (k - 1) * 1.6) / k
    centres = [j * (small + 1.6) + small / 2 for j in range(k)]
    hub = (len(stages) - 1) * (width + gap) + width / 2
    bus, low, bottom = 26.0, 13.5, 5.0
    ax.plot([hub, hub], [top - 0.4, bus], color=viz.CONTEXT, lw=1.0)
    ax.plot(
        [centres[0], max(centres[-1], hub)],
        [bus, bus],
        color=viz.CONTEXT,
        lw=1.0,
    )
    for j, (head, body) in enumerate(analyses):
        x = centres[j] - small / 2
        box(x, bottom, small, low, head, body, viz.SECOND)
        arrow((centres[j], bus), (centres[j], bottom + low + 0.5))
    viz.headline(fig, title, subtitle)
    viz.source_line(fig, source)
    return fig
