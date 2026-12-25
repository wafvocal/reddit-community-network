"""Interactive companions to the static figures, drawn with Plotly.

Each function returns a ``plotly.graph_objects.Figure`` in the house
style: white paper, gray context, one blue accent, left-aligned title
and a labelled source line. The static figures stay the version of
record; these add hover detail for readers who want the exact values.
"""

import numpy as np
import plotly.graph_objects as go
import polars as pl

from redditnet import viz

FONT = "Inter, Segoe UI, Helvetica, Arial, sans-serif"


def apply_layout(fig, title, subtitle, source, height=480, source_y=-0.16):
    """Apply the house layout to a Plotly figure."""
    fig.update_layout(
        template="simple_white",
        height=height,
        margin={"l": 60, "r": 30, "t": 90, "b": 80},
        font={"family": FONT, "size": 13, "color": viz.INK},
        paper_bgcolor=viz.PAPER,
        plot_bgcolor=viz.PAPER,
        title={
            "text": f"<b>{title}</b><br><span style='font-size:13px;"
            f"color:{viz.MUTED}'>{subtitle}</span>",
            "x": 0.0,
            "xanchor": "left",
            "y": 0.96,
        },
        hoverlabel={"bgcolor": "white", "font": {"family": FONT}},
        showlegend=False,
    )
    fig.add_annotation(
        text=f"Source: {source}",
        xref="paper",
        yref="paper",
        x=0,
        y=source_y,
        xanchor="left",
        showarrow=False,
        font={"size": 11, "color": viz.MUTED},
    )
    fig.update_xaxes(showgrid=True, gridcolor=viz.GRID, zeroline=False)
    fig.update_yaxes(showgrid=False, zeroline=False)
    return fig


def backbone_chart(table, names):
    """Dot plot of next-month join AUC per method and origin month."""
    order = (
        table.group_by("method")
        .agg(pl.col("auc").mean().alias("mean"))
        .sort("mean")["method"]
        .to_list()
    )
    colors = {"bicm": viz.ACCENT, "popularity": viz.SECOND}
    fig = go.Figure()
    for method in order:
        rows = table.filter(pl.col("method") == method)
        fig.add_trace(
            go.Scatter(
                x=rows["auc"],
                y=[names[method]] * rows.height,
                mode="markers+lines",
                marker={
                    "size": 11,
                    "color": colors.get(method, viz.CONTEXT),
                    "line": {"color": viz.PAPER, "width": 2},
                },
                line={"color": colors.get(method, viz.CONTEXT), "width": 2},
                customdata=np.c_[rows["origin"], rows["recall_at_10"]],
                hovertemplate=(
                    "%{y}<br>origin %{customdata[0]}<br>AUC %{x:.3f}"
                    "<br>recall at 10 %{customdata[1]:.3f}<extra></extra>"
                ),
            )
        )
    fig.add_vline(x=0.5, line={"color": viz.MUTED, "dash": "dot", "width": 1})
    fig.update_xaxes(title="AUC for next-month joins (0.5 = chance)")
    return fig, order


def role_chart(table, column):
    """Role plane with every subreddit available on hover."""
    g = table[column].to_numpy().astype(float)
    fig = go.Figure(
        go.Scatter(
            x=table["participation"],
            y=table["within_z"],
            mode="markers",
            marker={
                "size": 5 + 22 * np.sqrt(g / max(g.max(), 1)),
                "color": viz.ACCENT,
                "opacity": 0.55,
                "line": {"color": viz.PAPER, "width": 1},
            },
            text=table["subreddit"],
            customdata=np.c_[table["community_r1.0"] + 1, g],
            hovertemplate=(
                "<b>r/%{text}</b><br>community %{customdata[0]}"
                "<br>participation %{x:.2f}<br>within-community z %{y:.2f}"
                "<br>gateway links into other communities "
                "%{customdata[1]:.0f}<extra></extra>"
            ),
        )
    )
    fig.add_vline(x=0.62, line={"color": viz.MUTED, "dash": "dot", "width": 1})
    fig.add_hline(y=2.5, line={"color": viz.MUTED, "dash": "dot", "width": 1})
    fig.update_xaxes(
        title="participation coefficient (0: one community, 1: "
        "spread across communities)"
    )
    fig.update_yaxes(
        title="within-community z-score", showgrid=True, gridcolor=viz.GRID
    )
    return fig


def community_names(table, sizes, top=3):
    """Name each community by its largest subreddits.

    Parameters
    ----------
    table : polars.DataFrame
        ``results/communities.csv``.
    sizes : numpy.ndarray
        Users of each subreddit, indexed by ``sub_id``.
    top : int
        Subreddits per name.

    Returns
    -------
    list of str
        One name per community, numbered from 1.
    """
    t = table.with_columns(pl.Series("users", sizes[table["sub_id"]]))
    k = int(t["community_r1.0"].max()) + 1
    names = []
    for c in range(k):
        members = t.filter(pl.col("community_r1.0") == c)
        lead = members.sort("users", descending=True)["subreddit"].head(top)
        names.append(
            f"C{c + 1} ({members.height} "
            f"subreddit{'s' if members.height != 1 else ''}): r/"
            + ", r/".join(lead.to_list())
        )
    return names


def gateway_sankey(edges, table, names):
    """Sankey of gateway movers between communities.

    Parameters
    ----------
    edges : polars.DataFrame
        Gateway edges with ``from``, ``to`` and ``movers``.
    table : polars.DataFrame
        ``results/communities.csv``.
    names : list of str
        Community names from :func:`community_names`; shown in a key
        below the chart, while the nodes carry short codes.
    """
    community = dict(
        zip(table["subreddit"], table["community_r1.0"], strict=True)
    )
    k = len(names)
    codes = [f"C{c + 1}" for c in range(k)]
    flows = (
        edges.with_columns(
            pl.col("from").replace_strict(community).alias("a"),
            pl.col("to").replace_strict(community).alias("b"),
        )
        .filter(pl.col("a") != pl.col("b"))
        .group_by("a", "b")
        .agg(pl.col("movers").sum())
    )
    fig = go.Figure(
        go.Sankey(
            arrangement="snap",
            node={
                "label": codes + codes,
                "customdata": names + names,
                "hovertemplate": "%{customdata}<extra></extra>",
                "color": [viz.ACCENT] * k + [viz.CONTEXT] * k,
                "pad": 16,
                "thickness": 16,
            },
            link={
                "source": flows["a"].to_list(),
                "target": (flows["b"] + k).to_list(),
                "value": flows["movers"].to_list(),
                "color": "rgba(31,95,166,0.18)",
                "hovertemplate": (
                    "%{source.label} to %{target.label}<br>"
                    "%{value:,.0f} movers<extra></extra>"
                ),
            },
        )
    )
    fig.add_annotation(
        text="<br>".join(names),
        xref="paper",
        yref="paper",
        x=0,
        y=-0.05,
        xanchor="left",
        yanchor="top",
        align="left",
        showarrow=False,
        font={"size": 11, "color": viz.INK},
    )
    return fig


def save_html(fig, path):
    """Write an HTML file that loads Plotly from its CDN."""
    path.parent.mkdir(parents=True, exist_ok=True)
    html = fig.to_html(
        include_plotlyjs="cdn",
        full_html=True,
        config={"displaylogo": False, "responsive": True},
    )
    # LF endings and a final newline, as the repository's hooks expect.
    path.write_text(html.rstrip() + "\n", encoding="utf-8", newline="\n")
