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
| 1 | Study pipeline | flow diagram of the shared steps and the five analyses |
| 2 | Activity is heavy-tailed and unequal | CCDF with the power-law fit beside a Lorenz curve |
| 3 | Backbone links inside and across communities | community-ordered matrix of log-lift (`house_seq`) |
| 4 | Communities and their links | community meta-graph, every node labelled |
| 5 | Which backbone predicts next-month joins | diverging bars of the AUC gap to popularity, one dot per origin month |
| 6 | Which subreddits bridge communities | role plane: participation coefficient against within-community z |
| 7 | What drives joining | mean absolute SHAP by feature, coloured by group |
| 8 | Recommender comparison | NDCG@10 gain over popularity with 95% intervals, beside reach outside the home community |
| 9 | Accuracy against discovery | NDCG@10 against cross-community share for each re-ranking weight |

Gateway flows between communities are shown as an interactive Sankey
diagram in `docs/interactive/gateway_flows.html`. The demo renders on
simulated data that set this style are kept in
[archive/style/](archive/style/).
