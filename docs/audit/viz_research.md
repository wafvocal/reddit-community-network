# Visualization research: chart style for the subreddit-network project

Prepared 2026-12-22. Scope: practitioner guidance turned into rules for matplotlib/plotnine, a figure catalog for this project, an extended CVD-checked palette, and font/export settings. Everything builds on the existing house style (action titles, gray context plus one accent `#1b64be`, second series `#f47230`, text `#191919`, muted `#666666`, grid `#e7e7e7`, paper `#fcfcfa`, 95% intervals, zero-based bars, direct labels, a source line on every chart).

On dates: most of the practitioner material that could be opened is from 2022–2024 (Datawrapper 2022, RSS 2023/24, OWID 2023, Urban's 2024 revision). No 2025–2026 guide was found that changes these rules. What separates "current" from "dated" is still how these rules are carried out (see section E), not a new set of rules.

---

## A. Rules (15), each with its source

| # | Rule (implementable) | Source |
|---|---|---|
| 1 | **Takeaway title, then a precise subtitle.** The title states the finding in plain words (no "median", "std" in the title). The subtitle gives the measure, unit, period and n. State the unit once, in the subtitle or the axis label, not both. | Datawrapper, "What to consider when using text" (Muth, 2022); Urban Institute style guide |
| 2 | **Left-align all text to the figure edge, not the axes.** In matplotlib, place the title and subtitle with `fig.text(x0, …, ha="left")` at the same x as the source line, or use `ax.set_title(loc="left")` and pull the axes in. In plotnine, use `plot_title_position="plot"`. Don't center text blocks longer than about 10 words. | Datawrapper text post; RSS styling chapter (`plot.title.position = "plot"`); Scherer, "Designing Charts in R" |
| 3 | **Text hierarchy: at most 3 sizes and 2 weights.** Title is bold, about 1.35× base. Subtitle and labels are regular. Source and notes are small and muted gray. Annotations use at most 2 sizes (e.g. 12 px gray and 14 px near-black). Avoid thin/light weights and condensed fonts. Body text is never below about 8 pt in print or 12 px on screen. | Datawrapper fonts post (2022) and text post (2022); RSS styling (≥12 pt for web/print text) |
| 4 | **Sans-serif with lining figures. Tabular figures in tables and axes.** One family, two at most (a mono is acceptable only for tick labels or code). No serif body text in chart images; you already rejected that look. | Datawrapper fonts post; RSS styling (≤2 families; I/l/1 must be distinct) |
| 5 | **Gridlines: one direction, labelled, round intervals, lightest gray.** Use horizontal grid only for vertical-value charts and vertical grid only for horizontal bar/dot plots. Aim for 3–6 gridlines on a figure of paper size (ONS says 6–10 on desktop). No minor gridlines. Make zero heavier than the other gridlines. A time axis gets ticks, not gridlines. A category axis gets neither. | ONS Service Manual, axes and gridlines; Datawrapper colours post ("gridlines lightest") |
| 6 | **Drop gridlines and the value axis when every bar or dot is directly labelled.** Never show both. | Urban Institute style guide; RSS styling examples (`panel.grid = element_blank()` with labelled bars) |
| 7 | **Zero-based bars. Cropped axes are fine for lines, dots and scatters, but leave visible headroom.** Avoid dual axes. Keep scales identical across comparable panels (`sharex/sharey=True`). | ONS axes guidance; Urban Institute style guide |
| 8 | **Gray is the main colour. One accent carries the story.** Context series, "other" and missing data are gray. The accent goes on the one series the title is about. Keep the same entity in the same colour across every figure in the report. | Datawrapper "colours in style guides" (Muth, 2022: "gray is the most important color"); Urban Institute style guide |
| 9 | **Categorical colours: up to about 7 named, then gray. Vary lightness and check CVD.** The colours must differ in lightness so they survive grayscale. Small marks such as lines need more saturation than large areas. Test the palette under deutan, protan and tritan simulation. Pair colour with shape or labels so it never carries meaning alone. | Datawrapper colours post; Urban (fewer than 7 categories; 8 is too many); RSS styling (don't rely on colour alone; check grayscale); Ten Simple Rules, rule 6 |
| 10 | **Direct labels beat legends.** Label line ends, label the 1–3 points worth naming, and limit a chart to 3–4 annotations. If a legend can't be avoided, put it above the plot, left-aligned, untitled, in data order. Keep text horizontal. If a label crosses a gridline or mark, give it a halo in the paper colour (`path_effects.withStroke(linewidth=3, foreground="#fcfcfa")`). | RSS styling (ONS 3–4 annotation limit); Datawrapper text post; Urban (legend on top, in data order); Scherer slides |
| 11 | **Pick the chart form from the question.** Use the FT Visual Vocabulary families: distribution (histogram, boxplot, violin, dot strip, barcode, cumulative curve), ranking (ordered bar, dot strip, lollipop, slope), flow (Sankey, chord, network), correlation (scatter, XY heatmap). | FT Chart Doctor, Visual Vocabulary README |
| 12 | **Networks: state the purpose first, then try layouts other than force-directed.** Dense graphs read better as an ordered adjacency matrix, and the row and column order is what makes or breaks it. Readers take proximity as similarity and centrality as importance, so don't let a layout imply structure it doesn't have. | Marai et al., "Ten simple rules to create biological network figures", PLOS Comp Biol 2019 (rules 1–3) |
| 13 | **Networks: choose the level of detail, and layer.** Collapse dense clusters into single nodes (a meta-graph). Filter peripheral nodes. Draw edges light and translucent under the nodes, and make key nodes larger and more opaque. Split into several figures once a figure carries more than about 3 non-redundant visual channels. No 3D. | Ten Simple Rules, rules 5, 8, 9, 10 |
| 14 | **Heavy tails: use a CCDF, not a linear histogram. Fit from x_min and compare alternatives.** Plot the empirical CCDF on log-log axes. Overlay the fitted power law (and lognormal) only over [x_min, max], with a marker at x_min. Report the log-likelihood ratio R and p against lognormal and exponential, not just α. If you show a PDF, use log bins. | Alstott, Bullmore & Plenz, `powerlaw` (PLOS ONE 2014); Clauset, Shalizi & Newman, SIAM Rev 2009 |
| 15 | **Show uncertainty and stability as first-class marks.** For model comparisons use dot-and-interval (forest) plots, not bars. For community and cluster stability show bootstrap or seed agreement. For partitions that change between settings, use an alluvial diagram. Its blocks are communities (height = size), a darker block marks the core that stays together in ≥95% of 1,000 bootstraps, and thin streams are hidden. | Rosvall & Bergstrom, "Mapping change in large networks", PLOS ONE 2010; RSS styling; your house style |

Additional practical rules (secondary):
- Every figure has a source/notes line at bottom-left in muted gray. It holds the data source, the snapshot date, "Author's analysis", and acronym definitions such as "NDCG = normalized discounted cumulative gain". *(Urban)*
- Use compact number formats (12.8k, 1.2M). Write "27%", not "27.0%". *(Datawrapper text post)*
- Write alt text for each figure: what is shown and the takeaway. With Quarto, use `fig-alt`. *(RSS styling)*

---

## B. Figure catalog for this project

Colours refer to section C. Each figure follows rules 1–3 and 5 and has a source line.

| # | Figure | Question it answers | Chart type | Why this form |
|---|---|---|---|---|
| F1 | **Activity is concentrated: CCDF of user activity and subreddit size** | How heavy-tailed are comments per user, subreddits per user, and members per subreddit? | Two-panel log-log CCDF. Empirical points in gray. The fitted power law (accent, dashed) and lognormal (orange, dotted) are drawn from x_min only, with a thin vertical line at x_min labelled "x_min = …". A small inline text block gives α, R and p versus lognormal. | Needs no binning. The fit-range marker stops the reader from assuming the whole range is power law (rule 14). |
| F2 | **The top 1% of users write X% of comments: Lorenz curves** | How unequal are activity and membership? | Lorenz curves (users = accent, subreddits = gray) with the equality diagonal as a thin dashed line. "Gini = 0.xx" is direct-labelled at the curve end. Annotated points at the top 1% and 10%. Bootstrap the Gini and give its 95% CI in the subtitle. | Gives one number plus its shape. Easier for a lay reader to read than a CCDF. |
| F3 | **The backbone keeps N% of edges but most of the structure: sensitivity small multiples** | How do edges kept, nodes kept, modularity and number of communities change with the backbone significance level α? | 2×2 small multiples on a shared x axis (α, log scale). Line plus points. The α you chose is marked with a vertical accent band. | Makes the robustness of a parameter choice visible. Small multiples with shared axes follow rule 7. |
| F4 | **K communities make up the network: community meta-graph** | What are the communities and how strongly are they linked? | Node-link of communities only. Node area ∝ members, edge width ∝ inter-community weight (only edges above a threshold), node colour = community palette. Every node is labelled with a short name plus its top 2 subreddits. Use spring layout with a fixed seed, or a circular layout ordered by size. | Collapsing to communities avoids a hairball (rule 13), and 6–12 nodes stay readable. |
| F5 | **Co-membership is block-structured: ordered adjacency heatmap** | Is the community structure visible in the raw co-membership weights? | Heatmap of the top ~200 subreddits by degree, rows and columns ordered by community, then degree within community. Colour = log(weight) on a sequential map (`cividis` or seaborn `mako`). Thin community separators and coloured community ticks on the margins. | Matrices handle density and their ordering exposes blocks (rule 12). This is the honest alternative to drawing a full node-link. |
| F6 | **Where the big subreddits sit: backbone node-link, community layout** | Which large subreddits bridge communities? | netgraph `node_layout="community"`, optionally `edge_layout="bundled"` (k ≈ 1000–2000). Edges `#cfcfcf` at alpha 0.05–0.1. Nodes sized by degree. The top 7 communities get palette colours and the rest are `#d9d9d9`. Only the top-k (about 15) nodes by degree or betweenness are labelled, with halos. | The only full node-link in the report. It is kept as an overview, with F4 and F5 carrying the claims. |
| F7 | **Communities hold up across seeds and settings: stability** | Are the Leiden communities stable across seeds, resolution γ and backbone α? | (a) Heatmap of pairwise ARI/NMI between runs, diverging-free sequential map with values annotated. (b) An alluvial diagram from backbone setting A → B → C, or month t → t+1. Communities sorted by size, the core that stays together across bootstraps shaded darker, streams below a threshold hidden. | An alluvial diagram is the established way to show partitions changing (rule 15). The heatmap gives the single summary number. |
| F8 | **What each community is about: top subreddits per community** | What defines each community? | Small multiples, one panel per community (max 8, shared x). A horizontal dot or lollipop plot of the top 8 subreddits by within-community degree share. Panel title in the community colour, dots gray, the top one in the accent. | A ranking is a dot strip or lollipop (FT Visual Vocabulary). Small multiples replace an unreadable stacked chart. |
| F9 | **Segments differ mainly on breadth and activity: user-segment profiles** | How do the user clusters differ on the standardized features? | A dot-and-interval grid: features as rows, a column per segment, mean z-score ± 95% bootstrap CI, zero reference line. Alternatively a z-score heatmap with values printed (diverging map centered on 0). A beeswarm per feature is the appendix version. | Preferred over parallel coordinates: it shows uncertainty and reads row by row. Parallel coordinates are cluttered at this n. |
| F10 | **k = K is the most stable choice: model selection** | Which number of clusters, and is the choice robust? | Line plus points of silhouette and of mean bootstrap Jaccard (Hennig-style) against k, with a bootstrap band. The chosen k is marked. Avoid a bare elbow plot. | Shows the trade-off, with its uncertainty, that justifies k. |
| F11 | **The revised recommender beats the v0 baseline on NDCG@10: forest plot** | How do the models compare, and is the gain beyond noise? | Forest/dot plot: one row per model, point = metric, line = 95% CI (bootstrap over users). v0 baseline is gray with a vertical dashed reference line at its value. The best model is in the accent. Shared x across small multiples for NDCG@10, Recall@10 and coverage. | A dot plot with intervals replaces bars, does not need a zero baseline, and shows overlap (rule 15). |
| F12 | **The gain is paired and consistent: bootstrap distribution of Δ vs v0** | What is the distribution of per-user paired differences? | Half-violin or density of bootstrap Δ (NDCG@10) per model, with a point and 95% interval underneath (half-eye / raincloud), a vertical line at Δ = 0, and the share above 0 annotated. | Shows the effect size directly, which is the honest comparison. |
| F13 | **Recall rises with k, and the ranking never flips: metric@k curves** | Does the ranking hold across cutoffs? | Lines of Recall@k for k = 1…50, CI ribbons at alpha 0.15, direct labels at line ends. Baseline gray, best model accent. | A line chart with direct labels needs no legend. |
| F14 | **The recommender narrows the long tail less than popularity does: exposure Lorenz** | Popularity bias and catalogue coverage. | Lorenz curves of recommendation exposure across items for each model, against the training interaction distribution (gray). Gini direct-labelled. | Reuses the F2 form, so readers already know how to read it. |

Ordering for the report: F1–F2 (data), F3–F8 (network), F9–F10 (segmentation), F11–F14 (recommender). Use F4, F5 and F11 as hero figures. F6 goes to a gallery or appendix.

---

## C. Extended palette (house blue/orange → 7 categories + "other")

I checked this palette myself. The script simulates CVD with the Machado et al. 2009 matrices at full severity and computes CIEDE2000 between every pair of colours. It is a practical check, not a guarantee; test the rendered figures in a simulator as well (Datawrapper's colours post recommends doing so). For comparison, Okabe-Ito measured with the same script has a worst-case pair ΔE00 of 10.9.

| Slot | Role | Hex | L* | Contrast vs `#fcfcfa` | Use |
|---|---|---|---|---|---|
| C1 | Accent / community 1 | `#1b64be` | 43 | 5.7:1 | lines, text, small marks |
| C2 | Second series / community 2 | `#f47230` | 63 | 2.8:1 | lines, dots, areas |
| C3 | Community 3 (teal) | `#0f8f7a` | 53 | 3.9:1 | lines, dots, areas |
| C4 | Community 4 (pink) | `#e892c2` | 71 | 2.2:1 | **areas/large nodes only**, with a darker outline |
| C5 | Community 5 (sky) | `#8fd0f5` | 80 | 1.6:1 | **areas/large nodes only**, outline `#5c8fb0` |
| C6 | Community 6 (ink brown) | `#3b2f2f` | 21 | 12.5:1 | dots, lines, text |
| C7 | Community 7 (yellow) | `#f2cd4a` | 83 | 1.5:1 | **areas/large nodes only**, outline `#a88a1f` |
| C0 | Other / remaining communities | `#d9d9d9` | 87 | 1.4:1 | nodes beyond the top 7 |

Measured worst-case pair distance (CIEDE2000, all 8 colours together):
- normal vision: 18.3 (sky vs gray)
- deuteranopia: 11.8 (pink vs gray, pink vs sky)
- protanopia: 11.4 (pink vs sky)
- tritanopia: 12.5 (blue vs teal)

All four are at or above Okabe-Ito's 10.9, so the palette is roughly as safe. The lightness steps (21 → 87) also keep the colours apart in grayscale.

Usage rules:
- **Single-series charts**: C1 only, with gray context.
- **Two-way comparisons**: C1 vs C2.
- **Model comparison**: baseline v0 = `#9a9a9a`, other models = `#bdbdbd`, best or revised = C1.
- **Communities**: order the slots by community size so the largest gets C1. Beyond 7 communities, use C0 with direct labels.
- C4, C5 and C7 fail 3:1 contrast against the paper. Don't use them for thin lines or text. Use them for fills, with a 0.6 pt outline in a darker shade of the same hue.
- **Rejected candidates.** An ochre `#c99a0e` collapses into the orange under deuteranopia (ΔE00 1.7). A violet `#6b4c9a` sits too close to the house blue under protanopia (7.3). A mid-magenta `#b4427f` merges with the teal under deuteranopia (4.7).

Sequential and diverging maps:
- **Sequential** (heatmaps of weight, density): `cividis` (matplotlib, designed for CVD), seaborn `mako` or `rocket`, or `viridis`. Use a log norm for co-membership weights. Avoid `jet`, `rainbow` and default `RdYlGn`.
- **Diverging** (z-scores, Δ vs baseline): a blue–white–orange map built from the house colours, centered with `TwoSlopeNorm(vcenter=0)`:
  `LinearSegmentedColormap.from_list("house_div", ["#0d3f7a", "#1b64be", "#f4f4f2", "#f47230", "#9a3d0c"])`. Label the midpoint.
- **Extending further**: `glasbey.extend_palette(["#1b64be", "#f47230", "#0f8f7a", "#e892c2"], palette_size=N, lightness_bounds=(…), chroma_bounds=(…))`. It infers bounds from ≥4 seed colours. Its docs say nothing about CVD, so re-run a CVD check on whatever it returns.
- **Reference palettes**: Okabe-Ito (`#E69F00 #56B4E9 #009E73 #F0E442 #0072B2 #D55E00 #CC79A7 #000000`). Paul Tol "bright" (`#4477AA #EE6677 #228833 #CCBB44 #66CCEE #AA3377 #BBBBBB`, from the khroma package docs, not opened).

---

## D. matplotlib setup: rcParams, fonts, export

### D1. Bundle a free font in the repo
Use **Geist** or **Schibsted Grotesk** (both OFL, the fonts on your site) for chart text, so the figures match the site. Inter, IBM Plex Sans and Source Sans 3 are good fallbacks. Vendor the TTFs in `assets/fonts/` with their OFL licence file.

```python
# src/viz/style.py
from pathlib import Path
import matplotlib as mpl
from matplotlib import font_manager as fm

FONT_DIR = Path(__file__).resolve().parents[2] / "assets" / "fonts"
for f in list(FONT_DIR.glob("*.ttf")) + list(FONT_DIR.glob("*.otf")):
    fm.fontManager.addfont(str(f))  # in-memory only; re-run each session
FAMILY = fm.FontProperties(
    fname=str(next(FONT_DIR.glob("Geist-Regular*")))
).get_name()
```
- `fontManager.addfont` registers fonts for the session only; it does not persist in the cache.
- `mathtext` does not follow `font.family`. Set `mathtext.fontset = "custom"` with `mathtext.rm/it/bf` pointing at the same family, or keep math to a minimum.
- **Tabular figures.** As far as I know, matplotlib does not expose OpenType feature toggles such as `tnum` (UNVERIFIED for the newest releases). Before committing to a font, check that its default digits are equal width: render "1111" and "0000" and compare `get_window_extent()` widths. If they differ, use the font's tabular cut if it has one, or keep a mono (JetBrains Mono, already on your site) for tick labels only. That is the Scherer approach.

### D2. rcParams (house theme)
```python
INK, MUTED, GRID, PAPER = "#191919", "#666666", "#e7e7e7", "#fcfcfa"
mpl.rcParams.update(
    {
        "font.family": FAMILY,
        "font.size": 9,  # base 9 pt at print size
        "axes.titlesize": 12,
        "axes.titleweight": "bold",
        "axes.titlelocation": "left",
        "axes.labelsize": 9,
        "axes.labelcolor": MUTED,
        "xtick.labelsize": 8.5,
        "ytick.labelsize": 8.5,
        "text.color": INK,
        "xtick.color": MUTED,
        "ytick.color": MUTED,
        "figure.facecolor": PAPER,
        "axes.facecolor": PAPER,
        "savefig.facecolor": PAPER,
        "axes.edgecolor": MUTED,
        "axes.linewidth": 0.6,
        "axes.spines.top": False,
        "axes.spines.right": False,  # also drop left spine on y-grid charts
        "axes.grid": True,
        "axes.grid.axis": "y",
        "grid.color": GRID,
        "grid.linewidth": 0.6,
        "axes.axisbelow": True,
        "xtick.major.size": 3,
        "ytick.major.size": 0,
        "xtick.major.width": 0.6,
        "ytick.major.pad": 4,
        "axes.prop_cycle": mpl.cycler(
            color=[
                "#1b64be",
                "#f47230",
                "#0f8f7a",
                "#e892c2",
                "#8fd0f5",
                "#3b2f2f",
                "#f2cd4a",
            ]
        ),
        "lines.linewidth": 1.8,
        "lines.markersize": 4.5,
        "patch.linewidth": 0,
        "legend.frameon": False,
        "legend.fontsize": 8.5,
        "legend.title_fontsize": 8.5,
        "axes.xmargin": 0.02,
        "axes.ymargin": 0.05,
        "figure.dpi": 150,
        "savefig.dpi": 300,
        "savefig.bbox": "tight",
        "savefig.pad_inches": 0.08,
        "svg.fonttype": "none",  # editable text in SVG (needs font on viewer); use "path" for portability
        "pdf.fonttype": 42,
        "ps.fonttype": 42,  # embed TrueType, selectable text
        "image.cmap": "cividis",
    }
)
```
Helpers to write once and reuse:
- `title_block(fig, title, subtitle)`: `fig.text` at x = left axes edge, bold title, subtitle in MUTED, regular weight.
- `source_line(fig, "Source: Reddit dump YYYY-MM; author's analysis. n = …")`: bottom-left, 7.5 pt, MUTED.
- `label_line_end(ax, line, text)`: direct label with a halo, using `matplotlib.patheffects.withStroke(linewidth=3, foreground=PAPER)`.
- `zero_line(ax)`: `ax.axhline(0, color=MUTED, lw=0.8)`, heavier than the grid (ONS).
- Use `fig.subplots(layout="constrained")`. In plotnine, mirror the same values in a `theme_house()` built on `theme_minimal(base_size=9, base_family=FAMILY)` + `theme(plot_title_position="plot", panel_grid_minor=element_blank(), legend_position="top")`.

### D3. Sizes and export
- **Widths** (Urban Institute style guide): full width 6.25 in (web 760 px), half width 3.13 in. Journal conventions of about 3.5 in single column and 7.2 in double column are UNVERIFIED here; check the target venue.
- **Aspect ratios**: 16:10 (6.25 × 3.9 in) for line and dot plots. Square (6.25 × 6.25) for heatmaps and network figures. Small multiples get height ≈ 1.6 in per row.
- **Formats**: export **SVG (vector, for the web/portfolio) and PNG at 300 dpi** for every figure, plus PDF for print. Save from a single `save(fig, name)` helper that writes `figures/{name}.svg|.png|.pdf` and a sidecar `{name}.alt.txt` holding the alt text.
- Design at the final print size and never rescale in the document. Otherwise the font sizes in D2 are wrong.

---

## E. Anti-patterns: what looks generic, dated or "AI-report"

Looks generic, like untouched matplotlib or seaborn:
- DejaVu Sans, a full box of spines, a centered title, a legend box with a frame inside the plot, the default `tab10` cycle, a gray `darkgrid` background, and minor ticks.
- The colormaps `viridis` on everything and `jet` or `rainbow` anywhere.

Looks dated (2010s dashboard or Excel):
- 3D, bevels, gradients, shadows, pies with more than 5 slices, dual y-axes.
- Rotated 45° tick labels (use horizontal bars instead).
- Heavy black gridlines on both axes, bold axis lines.
- Default red–green "good/bad" colouring.

Looks like a network hairball:
- Full force-directed drawings of thousands of nodes with every edge opaque.
- A rainbow of 20+ community colours, every node labelled, no explanation of what proximity means.
- Unseeded layouts that change between runs.

Looks over-styled or "AI-generated report" (you rejected this before):
- Serif body type and "Figure n:" rules or boxes everywhere.
- Ornamental borders, badge chips, emoji.
- All-caps tracked kicker labels on every chart, centered subtitles.
- Drop caps or long paragraphs inside the figure.
- Gradient fills on bars, glassy backgrounds.
- Several accent colours competing in one chart.

Looks dishonest:
- Truncated bar axes, bar charts of means without intervals, a lone elbow plot to justify k.
- Power-law lines drawn across the full range, or fitted by linear regression on a log-log histogram.
- Unlabelled colourbars, or panels with different y-scales that look comparable.

Look and spacing:
- Uneven whitespace and labels that collide.
- Use `layout="constrained"` and check at 100% zoom on the final PNG.

---

## F. Sources

VERIFIED = opened and read in this session. UNVERIFIED = seen only in search results or taken from memory.

| Source | URL | Status |
|---|---|---|
| Muth, L. C., "Which fonts to use for your charts and tables", Datawrapper, 12 Sep 2022 | https://www.datawrapper.de/blog/fonts-for-data-visualization | VERIFIED |
| Muth, L. C., "What to consider when using text in data visualizations", Datawrapper, 28 Sep 2022 | https://www.datawrapper.de/blog/text-in-data-visualizations | VERIFIED |
| Muth, L. C., "A detailed guide to colors in data vis style guides", Datawrapper, 30 Mar 2022 | https://www.datawrapper.de/blog/colors-for-data-vis-style-guides | VERIFIED (first ~70% of page) |
| Krause, Rennie & Tarran, RSS "Best Practices for Data Visualisation" (2023; v2024) – landing page | https://royal-statistical-society.github.io/datavisguide/ | VERIFIED |
| RSS guide – "Styling for accessibility" chapter | https://royal-statistical-society.github.io/datavisguide/docs/styling.html | VERIFIED |
| Urban Institute Data Visualization Style Guide (rev. 2024) | https://urbaninstitute.github.io/graphics-styleguide | VERIFIED |
| ONS Service Manual – Axes and gridlines | https://service-manual.ons.gov.uk/data-visualisation/guidance/axes-and-gridlines | VERIFIED |
| Financial Times, Chart Doctor – Visual Vocabulary README | https://github.com/Financial-Times/chart-doctor/blob/main/visual-vocabulary/README.md | VERIFIED |
| Marai, Pinaud, Bühler, Lex & Morris, "Ten simple rules to create biological network figures for communication", PLOS Comp Biol 15(9): e1007244, 2019 | https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1007244 | VERIFIED |
| netgraph docs – Community node layout / bundled edges example | https://netgraph.readthedocs.io/en/latest/sphinx_gallery_output/plot_10_community_layout.html | VERIFIED |
| Alstott, Bullmore & Plenz, "powerlaw: a Python package for analysis of heavy-tailed distributions", PLOS ONE 9(1): e85777, 2014 | https://ar5iv.labs.arxiv.org/html/1305.0215 | VERIFIED |
| Rosvall & Bergstrom, "Mapping change in large networks", PLOS ONE 5(1): e8694, 2010 | https://ar5iv.arxiv.org/html/0812.1242 | VERIFIED |
| Scherer, C., "Designing Charts in R" (slides) | https://z3tt.github.io/ggplot-dvs/slides.html | VERIFIED |
| Our World in Data, "Redesigning our interactive data visualizations", 18 Oct 2023 | https://ourworldindata.org/redesigning-our-interactive-data-visualizations | VERIFIED (no styling specifics found) |
| Okabe-Ito palette hex values (Siegal lab, NYU) | https://siegal.bio.nyu.edu/color-palette/ | VERIFIED |
| Matplotlib, "Fonts in Matplotlib" (svg.fonttype, embedding, fallback) | https://matplotlib.org/stable/users/explain/text/fonts.html | VERIFIED |
| glasbey docs – Extending palettes | https://glasbey.readthedocs.io/en/stable/extending_palettes.html | VERIFIED |
| Matplotlib font_manager API (`addfont`, non-persistent cache) | https://matplotlib.org/3.9.0/api/font_manager_api.html | UNVERIFIED (page truncated; behaviour from search snippet) |
| Clauset, Shalizi & Newman, "Power-law distributions in empirical data", SIAM Review 51, 2009 | https://arxiv.org/abs/0706.1062 | UNVERIFIED (search abstract only) |
| Okoe, Jianu & Kobourov, "Node-link or adjacency matrices: old question, new insights", IEEE TVCG 25(10), 2018 | https://arxiv.org/pdf/1709.00293 | UNVERIFIED (search snippet: node-link better for topology/path tasks) |
| The Economist visual style guide v1.2 (2017) | https://d30jyndnpz0ndz.cloudfront.net/documents/CHARTstyleguide_20170505.pdf | UNVERIFIED (URL now serves a design-system page; "Mind the gap" post not found) |
| Paul Tol, "Colour Schemes" technical note (via khroma vignette) | https://cran.r-project.org/web/packages/khroma/vignettes/tol.html | UNVERIFIED |
| Tableau, "How we designed the new color palettes in Tableau 10" | https://www.tableau.com/blog/colors-upgrade-tableau-10-56782 | UNVERIFIED (hex values from memory, not used) |
| colorcet – Glasbey categorical colormaps | https://colorcet.holoviz.org/user_guide/Categorical.html | UNVERIFIED |
| Munzner, *Visualization Analysis & Design* (2014); Healy, *Data Visualization* (2018); Jacomy et al., ForceAtlas2 (PLOS ONE 2014) | — | UNVERIFIED (not opened; not relied on above) |
| Machado, Oliveira & Fernandes (2009) CVD simulation matrices, used in the palette check in C | — | UNVERIFIED (matrices from memory; results are indicative) |

Gaps:
- No current Economist or Pew chart-style document could be opened.
- No 2025–2026 practitioner guide was found that changes the rules above.
- The full PLOS text was readable only on journals.plos.org; PMC and HAL blocked the automated fetches.
