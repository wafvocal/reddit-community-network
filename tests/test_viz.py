"""Tests for the house chart style."""

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt

from redditnet import viz


def test_style_applies_house_colours():
    """The style sets the paper colour and the 8-colour order."""
    viz.use_style()
    assert matplotlib.rcParams["axes.facecolor"] == viz.PAPER
    cycle = matplotlib.rcParams["axes.prop_cycle"].by_key()["color"]
    assert cycle[0] == viz.ACCENT
    assert len(cycle) == 8


def test_save_writes_three_formats_and_alt(tmp_path):
    """save() writes PNG, SVG, PDF and the alt text."""
    fig, ax = viz.new_figure(viz.HALF, 2.0)
    ax.plot([0, 1], [0, 1])
    viz.headline(fig, "Takeaway", "What was measured")
    viz.source_line(fig, "Source: test")
    viz.save(fig, "t", tmp_path, alt="a line")
    plt.close(fig)
    for ext in ("png", "svg", "pdf", "alt.txt"):
        assert (tmp_path / f"t.{ext}").exists()
