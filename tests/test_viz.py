import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt  # noqa: E402

from redditnet import viz  # noqa: E402


def test_style_applies_house_colours():
    viz.use_style()
    assert matplotlib.rcParams["axes.facecolor"] == viz.PAPER
    cycle = matplotlib.rcParams["axes.prop_cycle"].by_key()["color"]
    assert cycle[0] == viz.ACCENT
    assert len(cycle) == 8


def test_save_writes_three_formats_and_alt(tmp_path):
    fig, ax = viz.new_figure(viz.HALF, 2.0)
    ax.plot([0, 1], [0, 1])
    viz.headline(fig, "Takeaway", "What was measured")
    viz.source_line(fig, "Source: test")
    viz.save(fig, "t", tmp_path, alt="a line")
    plt.close(fig)
    for ext in ("png", "svg", "pdf", "alt.txt"):
        assert (tmp_path / f"t.{ext}").exists()
