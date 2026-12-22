# Visual style

Every figure in this study follows one house style, set in
`src/redditnet/viz.py`. It is the same style as the author's other projects
(ph-address-intelligence, coursera-next-course-recommender), extended
for network figures. Research notes and sources are in
[audit/viz_research.md](audit/viz_research.md).

![Forest plot in the house style (simulated data)](style/demo_forest.png)

## Seven rules

1. **The title states the takeaway.** "Users stay inside topical
   blocks", not "Co-membership heatmap".
2. **The subtitle says what was measured**: metric, data, period,
   interval.
3. **Gray for context, one accent for the point.** If everything is
   coloured, nothing stands out.
4. **Show uncertainty.** Model comparisons are dot-and-interval plots
   (95% bootstrap CI), never bars. Bars start at zero.
5. **Label directly.** A legend only for two or more series that cannot
   be labelled at their ends; at most 3-4 annotations a figure.
6. **Every figure has a source line**: data, size, seed. Figures from
   simulated data say so in that line.
7. **No hairballs.** Dense networks are shown as a community-ordered
   matrix or a community meta-graph; a full node-link map is an overview
   only, with faint edges and the top 15 nodes labelled.

These follow the FT *Visual Vocabulary*, *Storytelling with Data*,
Datawrapper's guidance on text and colour, the Royal Statistical
Society's data-visualisation guide and the PLOS Computational Biology
"Ten simple rules" for network figures.

## Colour

| Role | Colour |
|---|---|
| Accent (the point) | `#1b64be` |
| Second series | `#f47230` |
| Context | `#b8b8b8`; other / remaining groups `#d9d9d9` |
| Text | `#191919`; muted `#666666` |
| Gridlines | `#e7e7e7`; paper `#fcfcfa` |
| Categorical order | `#1b64be` `#f47230` `#00b894` `#f2a600` `#ee7fac` `#008a17` `#6a4ce2` `#ec4647` |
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
| 5 | Communities over six months | alluvial chart aligned to the pooled partition |
| 6 | Conclusions under other backbones | small multiples: BiCM, noise-corrected, disparity |
| 7 | User participation types | dot-and-interval grid of feature z-scores, or a continuum plot |
| 8 | Recommender comparison | forest plot of NDCG@10 against popularity and v0 |
| 9 | Accuracy against discovery | Pareto line of NDCG@10 against cross-community share, lambda labelled |
| 10 | What the embeddings see | subreddits on two topical axes, permutation band shaded |
| 11 | Overview map | node-link of the backbone, faint edges, top 15 labelled |

The interactive explorer (explorer/index.html) uses the same palette
and shows only subreddit-level aggregates.

Demo renders on simulated data are in [style/](style/): run
`python scripts/style_demo.py`.
