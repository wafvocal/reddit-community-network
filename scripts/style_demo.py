"""Render the house style on synthetic data (docs/style/*.png).

These figures show the look of three planned figure types. Their data
are simulated and every figure says so in its source line.
"""

from pathlib import Path

import numpy as np

from redditnet import viz

OUT = Path(__file__).resolve().parent.parent / "docs" / "style"
NOTE = "Illustrative only: simulated data, not study results."


def ccdf(rng):
    """Draw the heavy-tail CCDF demo."""
    activity = np.floor(rng.lognormal(3.1, 1.45, 200_000)) + 1
    values = np.sort(activity)
    tail = 1.0 - np.arange(len(values)) / len(values)
    xmin = 600.0
    fig, ax = viz.new_figure(viz.FULL, 3.6)
    ax.loglog(values, tail, color=viz.CONTEXT, linewidth=1.4)
    over = values >= xmin
    alpha = 1 + over.sum() / np.log(values[over] / (xmin - 0.5)).sum()
    xs = np.logspace(np.log10(xmin), np.log10(values.max()), 50)
    share = over.mean()
    ax.loglog(
        xs,
        share * (xs / xmin) ** (1 - alpha),
        color=viz.ACCENT,
        linestyle="--",
        linewidth=1.6,
    )
    ax.axvline(xmin, color=viz.MUTED, linewidth=0.6, linestyle=":")
    ax.annotate(
        f"x_min = {xmin:.0f}",
        (xmin, 0.5),
        xytext=(4, 0),
        textcoords="offset points",
        fontsize=8,
        color=viz.MUTED,
    )
    ax.annotate(
        f"power-law fit, alpha = {alpha:.2f}",
        (xs[20], share * (xs[20] / xmin) ** (1 - alpha)),
        xytext=(10, 8),
        textcoords="offset points",
        fontsize=8,
        color=viz.ACCENT,
    )
    ax.annotate(
        "all users",
        (20, (values >= 20).mean()),
        xytext=(-6, -14),
        textcoords="offset points",
        fontsize=8,
        color=viz.MUTED,
        ha="right",
    )
    ax.tick_params(which="minor", length=0)
    ax.set_ylim(3e-6, 2)
    ax.set_xlabel("interactions per user, Jan-Jun (log scale)")
    ax.set_ylabel("share of users with at least x")
    ax.grid(axis="both", which="major")
    viz.headline(
        fig,
        "Activity is heavy-tailed, but the tail above 600 is thin",
        "Complementary CDF of interactions per user; dashed: "
        "discrete power-law fit from x_min",
    )
    viz.source_line(fig, f"{NOTE} n = 200,000 users, seed 7.")
    return viz.save(
        fig,
        "demo_ccdf",
        OUT,
        alt="Log-log CCDF of user activity with a power-law "
        "fit drawn from x_min (simulated).",
    )


def forest(rng):
    """Draw the recommender forest-plot demo."""
    models = [
        "v0 item-item (leaky split)",
        "Popularity",
        "Item kNN",
        "Implicit ALS",
        "EASE",
    ]
    means = np.array([0.071, 0.084, 0.102, 0.108, 0.117])
    half = np.array([0.004, 0.003, 0.004, 0.004, 0.004])
    fig, ax = viz.new_figure(viz.FULL, 2.9)
    ys = np.arange(len(models))
    for y, m, h, name in zip(ys, means, half, models, strict=True):
        best = name == "EASE"
        base = name.startswith("v0")
        color = viz.ACCENT if best else (viz.MUTED if base else viz.CONTEXT)
        ax.hlines(y, m - h, m + h, color=color, linewidth=2)
        ax.plot(
            m,
            y,
            "o",
            color=color,
            markersize=6,
            markeredgecolor=viz.PAPER,
            markeredgewidth=1.2,
        )
        ax.annotate(
            f"{m:.3f}",
            (m + h, y),
            xytext=(6, 0),
            textcoords="offset points",
            va="center",
            fontsize=8,
            color=viz.INK if best else viz.MUTED,
        )
    ax.axvline(means[0], color=viz.MUTED, linewidth=0.8, linestyle="--")
    ax.set_yticks(ys, models)
    ax.tick_params(axis="y", length=0)
    ax.spines["left"].set_visible(False)
    ax.grid(axis="y", visible=False)
    ax.grid(axis="x", visible=True)
    ax.set_xlim(0.05, 0.135)
    ax.set_xlabel("NDCG@10 on June, full catalogue (95% bootstrap CI)")
    viz.headline(
        fig,
        "EASE leads; every tuned model clears the v0 baseline",
        "Temporal split: train Jan-Apr, tune May, test June",
    )
    viz.source_line(fig, f"{NOTE} 1,000 bootstrap resamples of users.")
    return viz.save(
        fig,
        "demo_forest",
        OUT,
        alt="Dot plot with 95% intervals comparing five "
        "recommenders on NDCG@10 (simulated).",
    )


def ordered_matrix(rng):
    """Draw the community-ordered matrix demo."""
    sizes = [14, 11, 9, 8, 6]
    labels = np.repeat(np.arange(len(sizes)), sizes)
    n = len(labels)
    same = labels[:, None] == labels[None, :]
    weights = rng.gamma(1.2, 0.02, (n, n)) + same * rng.gamma(
        3.0, 0.05, (n, n)
    )
    weights = (weights + weights.T) / 2
    np.fill_diagonal(weights, np.nan)
    fig, ax = viz.new_figure(5.0, 4.4)
    image = ax.imshow(weights, cmap=viz.SEQUENTIAL, interpolation="none")
    edges = np.cumsum(sizes)[:-1] - 0.5
    for edge in edges:
        ax.axhline(edge, color=viz.PAPER, linewidth=1.5)
        ax.axvline(edge, color=viz.PAPER, linewidth=1.5)
    starts = np.concatenate([[0], np.cumsum(sizes)[:-1]])
    names = ["Gaming", "News and politics", "Sports", "Finance", "Hobbies"]
    centers = starts + np.array(sizes) / 2 - 0.5
    ax.set_yticks(centers, names)
    ax.set_xticks([])
    ax.tick_params(axis="y", length=0)
    ax.grid(False)
    for spine in ax.spines.values():
        spine.set_visible(False)
    bar = fig.colorbar(image, ax=ax, shrink=0.6, aspect=25, pad=0.02)
    bar.outline.set_visible(False)
    bar.ax.tick_params(labelsize=7, length=0)
    bar.set_label("co-membership weight", fontsize=8, color=viz.MUTED)
    viz.headline(
        fig,
        "Users stay inside topical blocks",
        "Subreddits ordered by community, then by degree",
    )
    viz.source_line(fig, f"{NOTE} 48 subreddits, seed 7.")
    return viz.save(
        fig,
        "demo_matrix",
        OUT,
        alt="Co-membership heatmap ordered by community, "
        "showing five diagonal blocks (simulated).",
    )


def main():
    """Render the three demo figures."""
    rng = np.random.default_rng(7)
    for draw in (ccdf, forest, ordered_matrix):
        draw(rng)
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
