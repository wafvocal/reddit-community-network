"""Study figures, drawn from files in ``results/`` with the house style.

Each function takes the numbers it shows as arguments, so a title can
be checked against the same values the figure draws.
"""

import matplotlib.patches as mpatches
import matplotlib.ticker as mticker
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
    viz.headline(fig, title, "Blank cells: pairs not in the BiCM backbone")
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

    fig, ax = viz.new_figure(viz.FULL, 4.6)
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
        text = (
            f"C{c + 1}: {n} subreddit{'s' if n != 1 else ''}, "
            f"{density[c, c]:.0%} of pairs linked\n"
            + ", ".join(names[m] for m in lead)
        )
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
    ax.set_xlim(-2.1, 2.1)
    ax.set_ylim(-1.5, 1.5)
    ax.set_aspect("equal")
    ax.axis("off")
    viz.headline(
        fig,
        title,
        "Each node is a community; line width is the share of subreddit "
        "pairs between two communities that are in the backbone",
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
        "Which signals the join model relies on (May "
        "activity predicting June joins)",
    )
    viz.source_line(fig, source)
    return fig


REC_NAMES = {
    "popularity": "Popularity",
    "item_knn": "Item kNN",
    "ease": "EASE",
    "rp3beta": "RP3beta",
}


def recommender_figure(table, lead, title, source):
    """Draw June accuracy and discovery for each recommender.

    Parameters
    ----------
    table : polars.DataFrame
        ``results/recommender_test.csv``.
    lead : str
        The re-ranked model's name, as in ``table``.
    title, source : str
        Takeaway title and source line.

    Returns
    -------
    matplotlib.figure.Figure
    """
    reranked = f"{lead}_gateway_mmr"
    names = dict(REC_NAMES)
    names[reranked] = f"{REC_NAMES[lead]} + gateway re-ranking"
    order = (
        table.filter(pl.col("model") != reranked)
        .sort("ndcg")["model"]
        .to_list()
    )
    order = [reranked, *order]  # re-ranked list at the bottom
    colors = {
        "popularity": viz.SECOND,
        lead: viz.ACCENT,
        reranked: viz.THIRD,
    }
    fig, axes = viz.new_figure(viz.FULL, 3.0, ncols=2, sharey=True)
    panels = [
        ("ndcg", "NDCG@10"),
        ("outside_share", "top 10 outside the home community"),
    ]
    for ax, (col, label) in zip(axes, panels, strict=True):
        for y, model in enumerate(order):
            value = table.filter(pl.col("model") == model)[col][0]
            ax.barh(y, value, height=0.6, color=colors.get(model, viz.CONTEXT))
            fmt = f"{value:.3f}" if col == "ndcg" else f"{value:.0%}"
            ax.annotate(
                fmt,
                (value, y),
                xytext=(4, 0),
                textcoords="offset points",
                va="center",
                fontsize=8,
                color=viz.INK,
            )
        ax.set_xlabel(label)
        ax.grid(axis="x")
        ax.grid(axis="y", visible=False)
        ax.set_xlim(0, table[col].max() * 1.22)
    axes[1].xaxis.set_major_formatter(
        mticker.PercentFormatter(1.0, decimals=0)
    )
    axes[0].set_yticks(range(len(order)), [names[m] for m in order])
    axes[0].set_title("a  Accuracy", loc="left", fontweight="bold")
    axes[1].set_title("b  Discovery", loc="left", fontweight="bold")
    viz.headline(
        fig,
        title,
        "June 2024 joins. NDCG@10 is higher when joined subreddits sit "
        "nearer the top of the list of 10",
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
            for r in rows.iter_rows(named=True):
                ax.annotate(
                    f"\u03bb {r['lambda']:.1f}",
                    (r["outside_share"], r["ndcg"]),
                    xytext=(0, -9),
                    textcoords="offset points",
                    ha="center",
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
