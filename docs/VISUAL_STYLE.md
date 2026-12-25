# Visual style

Every figure in this study follows one house style, set in
`src/redditnet/viz.py`. It is the same style as the author's other projects
(ph-address-intelligence, coursera-next-course-recommender), extended
for network figures. Research notes and sources are in
[audit/viz_research.md](audit/viz_research.md).

![Forest plot in the house style (simulated data)](style/demo_forest.png)

## Seven rules

1. The title states the takeaway, such as "Users stay inside topical
   blocks" in place of a label such as "Co-membership heatmap".
2. The subtitle says what was measured and how to read the chart: the
   metric, data, period and interval.
3. Context is drawn in gray, and one accent colour marks the point the
   title makes.
4. Model comparisons show uncertainty as dot-and-interval plots with
   95% bootstrap intervals; bars are kept for shares and start at zero.
5. Series are labelled directly, with a legend only when two or more
   series cannot be labelled at their ends, and a figure carries at
   most three or four annotations.
6. Every figure has a source line giving the data, size and seed, and
   figures from simulated data say so in that line.
7. Dense networks are shown as a community-ordered matrix or a
   community meta-graph; a full node-link map serves only as an
   overview, with faint edges and the top 15 nodes labelled.

These follow the FT *Visual Vocabulary*, *Storytelling with Data*,
Datawrapper's guidance on text and colour, the Royal Statistical
Society's data-visualisation guide and the PLOS Computational Biology
"Ten simple rules" for network figures.

## Colour

| Role | Colour |
|---|---|
| Accent (the point) | `#1f5fa6` |
| Second series | `#e8743b` |
| Third series | `#16a08a` |
| Context | `#b8b8b8`; other / remaining groups `#d9d9d9` |
| Text | `#191919`; muted `#666666` |
| Gridlines | `#ececec`; paper `#ffffff` |
| Categorical order | `#1f5fa6` `#e8743b` `#16a08a` `#f2a600` `#ee7fac` `#008a17` `#6a4ce2` `#ec4647` |
| Sequential | one blue ramp, `#f4f8fd` to `#0e3d7e` (`house_seq`) |
| Diverging | blue - gray `#efefef` - red (`house_div`), centred on zero |

The categorical order passed a colour-vision check on the paper colour
(adjacent pairs: worst colour-blind distance 11.8, normal vision 20.5,
both above the targets of 8 and 15). When every pair can sit side by
side (scatter plots, network maps) only the first three colours stay
distinguishable, so those figures colour at most three groups and fold
the rest into gray, or use small multiples. Orange, aqua, yellow and
pink are below 3:1 contrast on paper: they are for fills and marks that
carry a direct label, never for text or thin lines.

## Type and output

- Inter (static cuts), falling back to Geist, Schibsted Grotesk or
  Segoe UI. Put font files in `assets/fonts/` to pin the font.
- Three text sizes: title 12, labels 8-9.5, source line 7. Two weights.
- Full width 6.5 in, half width 3.2 in; heatmaps and networks square.
- `viz.save` writes PNG (300 dpi), SVG and PDF, plus an alt-text file.

## Figure catalog

| # | Figure | Form |
|---|---|---|
| 1 | Activity is heavy-tailed and unequal | CCDF (fit drawn from x_min only) beside a Lorenz curve with Gini and its CI |
| 2 | Co-membership is block-structured | community-ordered matrix of log-lift (`house_seq`) |
| 3 | Communities and their links | community meta-graph, every node labelled |
| 4 | Which subreddits bridge communities | role plane: participation coefficient against within-community z |
| 5 | Which backbone predicts next-month joins | dot-and-interval AUC per backbone, one panel per origin month, v0 in gray |
| 6 | Where users move next | validated gateway flows between communities, line width by movers |
| 7 | Recommender comparison | forest plot of NDCG@10 against popularity and v0 |
| 8 | Accuracy against discovery | Pareto line of NDCG@10 against cross-community share, lambda labelled |
| 9 | What drives joining | left: ablation, AUC with and without structure (dot and interval); right: mean absolute SHAP by feature, coloured by group |
| 10 | Overview map | node-link of the backbone, faint edges, top 15 labelled |

Demo renders on simulated data are in [style/](style/): run
`python scripts/style_demo.py`.
