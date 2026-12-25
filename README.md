# Predictive validity of network backbones and gateway subreddits in Reddit's co-membership network, January to June 2024

[![CI](https://github.com/wafvocal/reddit-community-network/actions/workflows/ci.yml/badge.svg)](https://github.com/wafvocal/reddit-community-network/actions/workflows/ci.yml)
![Python 3.11 | 3.12](https://img.shields.io/badge/python-3.11%20%7C%203.12-1f5fa6)

Which version of Reddit's shared-user network predicts where users go
next? This study builds the network of 500 large subreddits from 274
million comments and posts by 13.5 million users, January to June 2024.
Five network backbones are compared by how well each predicts the
subreddits users join the following month. User movements are tested
against null models to find gateway subreddits. A join model and a
recommender then measure how much network structure adds beyond
subreddit size. Size predicts most of where users go next, and
validated structure adds a measurable part once size is modelled
separately.

**Read more:** full technical report [`main.ipynb`](main.ipynb) ·
analysis plan and dated deviations
[`docs/ANALYSIS_PLAN.md`](docs/ANALYSIS_PLAN.md) · data guide
[`docs/DATA.md`](docs/DATA.md)

## Main findings

| Question | Finding |
|---|---|
| **RQ1.** Do subreddits form stable communities? | Seven communities, well above null models (modularity 0.233). No month matches the pooled partition as closely as two halves of that month match each other. |
| **RQ2.** Which backbone predicts next-month joins? | Cosine similarity (mean AUC 0.829). The validated BiCM backbone (0.681) scores below popularity alone (0.799) in all four test months. |
| **RQ3, RQ4.** Which subreddits are gateways, and are they the bridges? | Bridging subreddits tend to be gateways (Spearman 0.37, 95% CI 0.29 to 0.44), a moderate link that holds for BiCM roles only. |
| **RQ5.** Can recommendations reach beyond a user's own community? | Gateway re-ranking raises the share of the top 10 outside the home community from 50% to 61%, at a 3% loss in NDCG@10. |
| **RQ6.** Does validated structure add to size? | Yes. A join model reaches AUC 0.872 with structure and role features and 0.834 without (difference 0.038, 95% CI 0.037 to 0.039). |

## Data

- **Source.** Monthly extracts of Reddit comments and submissions for
  500 large subreddits, January to June 2024. Each record is an author,
  a subreddit and a count; there is no text. The 2024 archives were
  collected by the Arctic Shift project through Reddit's official API
  and distributed on Academic Torrents.
- **Integrity.** Twelve files are checked against a SHA-256 manifest.
  May was rebuilt after the earlier copy was found to stop on 25 May.
  No file has missing authors, subreddits or counts.
- **Cleaning.** Bot accounts, found by a named list, moderator-team
  names and names ending in "bot", hold 0.58% of all actions. Keeping
  the uncertain ones changes the backbone by less than 1% (Jaccard
  0.995).
- **Activity.** The most active 1% of users make 35% of all actions,
  and the median user makes 3 (Gini 0.834). A lognormal fits the tail
  better than a power law (Figure 1 in
  [`figures/`](figures/fig01_activity.png)).
- **Privacy.** Authors are replaced by salted hashes when the data are
  loaded. Only subreddit-level aggregates are published, and Reddit's
  July 2026 takedown request means no record-level data are released.

## Methods

| Step | Method | Main settings |
|---|---|---|
| Network | Two subreddits are linked by the users active in both in a month | 500 subreddits, 124,750 pairs |
| Backbone | Bipartite configuration model, BiCM (Saracco et al., 2017) | one-tailed test at a 5% false discovery rate; weight = log(observed / expected shared users) |
| Comparison backbones | Noise-corrected, disparity filter, cosine; the earlier version's inverted filter as a control | built from months up to *t* only |
| Communities and roles | Leiden consensus; participation coefficient and within-community z-score | 20 seeds, resolution 1.0; shuffled and rewired null models |
| Backbone test (RQ2) | Score each candidate by summed edge weight from the user's subreddits | origins February to May, 200,000 users each; AUC with paired bootstrap and Holm correction |
| Gateways (RQ3, RQ4) | Movers from A to B against a null model, Poisson test | 5% false discovery rate, at least 20 movers; size null (registered) and activity null (exploratory) |
| Join model (RQ6) | LightGBM with an ablation, a logistic check and SHAP values | trained on origins February to April, tested on origin May with unseen users |
| Recommenders (RQ5) | Popularity, item kNN, EASE, RP3beta; gateway-aware MMR re-ranking | tuned on May, tested once on June; re-ranking weight chosen on May; gateway edges from the activity null |

Every test uses only months before the one it predicts, and the test
suite checks this for the backbone test and the recommenders. The
analysis plan fixed each choice, threshold and decision rule before any
result was computed; the few changes made after first results are dated
in its deviations log and reported here as exploratory.

## Results

### Communities (RQ1)

The BiCM keeps 28,152 of 124,750 subreddit pairs (22.6%). Leiden finds
seven communities with modularity 0.233, against z = 21 for shuffled
weights and z = 167 for rewired edges. Every community with two or more
subreddits links more densely inside than to any other (Figure 3). The
partition is not stable over time. Single months split into 9 to 12
communities and agree with the pooled map at an adjusted Rand index of
0.62 to 0.66. Two halves of one month agree at 0.72 to 0.90, so the
pooled map is best read as an average over months.

![Figure 3](figures/fig03_communities.png)

**Figure 3.** The seven communities, named by their three largest
subreddits. Node size is the number of subreddits; line width is the
share of pairs between two communities that the backbone keeps.

### Which backbone predicts joins (RQ2)

Backbones that keep subreddit size predict joins best (Figure 4).
Cosine leads on AUC (0.829), followed by popularity alone (0.799) and
the disparity filter (0.797). BiCM (0.681) and the noise-corrected
backbone (0.674) remove the part of overlap that size explains, and
they score below popularity. The control scores 0.430, below chance, as
a reversed filter should. All ten planned comparisons pass the Holm
correction in all four months.

![Figure 4](figures/fig04_backbone_test.png)

**Figure 4.** AUC for next-month joins by method. Each dot is one
origin month; the number is the mean over four months. 0.5 is chance.

### Gateways and bridges (RQ3, RQ4)

Under the registered size null, 34% to 38% of all pairs pass the
gateway test, too many to single out gateways. The exploratory activity
null, which also accounts for how many subreddits each user joins,
keeps 13% to 14%. Under both nulls, subreddits whose links spread
across communities send users into more other communities (Spearman
0.37 and 0.34). The strongest gateways are broad subreddits such as
r/askreddit, r/nostupidquestions and r/movies (Figure 5 in
[`figures/`](figures/fig05_roles_gateways.png)).

### What drives a join (RQ6)

The join model reaches AUC 0.872 on 188,030 users absent from training
and 0.834 without the structure and role features. A logistic
regression on all nine features reaches 0.866. Candidate size carries
39% of the model's SHAP value; network structure carries 37%, led by
validated overlap (21%) and gateway edges (12%) (Figure 6). This is
consistent with RQ2: validated overlap predicts poorly alone because it
removes size, and it adds information once size is supplied. SHAP shows
what the model uses, not cause.

![Figure 6](figures/fig06_join_model.png)

**Figure 6.** Share of the join model's mean absolute SHAP value by
feature: activity (gray), structure (blue) and roles (orange).

### Recommendation and discovery (RQ5)

EASE (NDCG@10 0.184) and RP3beta (0.182) rank June joins above
popularity (0.145) and item kNN (0.155); the gain of EASE over
popularity is 0.039 (95% CI 0.038 to 0.040). Re-ranking EASE towards
gateway subreddits (gateway edges from the activity null), at the
weight chosen on May, moves 61% of the list
outside the home community, up from 50% (Figure 8). It finds more of
the joins made there (recall 0.233 to 0.250) and lowers NDCG@10 by
0.005.

![Figure 8](figures/fig08_rerank_tradeoff.png)

**Figure 8.** NDCG@10 against the share of the top 10 outside the
user's home community, for each re-ranking weight. Gray: May, where
the weight was chosen; green: the June test.

Two comparisons qualify this. Popularity puts 74% of its list outside
the home community yet finds fewer of those joins (0.232), so a list
that reaches further does not by itself find more of what users join.
RP3beta without re-ranking already matches the re-ranked EASE on those
joins (0.251); RP3beta itself was not re-ranked.

### Sensitivity

Each main choice has a registered alternative, run after the main
results and never used to select them.

| Alternative | Edges | Jaccard with main | Communities | ARI with main |
|---|---:|---:|---:|---:|
| Comments only | 28,462 | 0.90 | 9 | 0.71 |
| Top 2% most active users removed | 25,684 | 0.81 | 7 | 0.82 |
| False discovery rate 0.01 | 27,110 | 0.96 | 6 | 0.94 |
| Unweighted edges | 28,152 | 1.00 | 6 | 0.65 |

- **Resolution** 0.75 and 1.25 give 5 and 9 communities, so the number
  of communities depends on that setting.
- **Joins with at least two actions** leave the backbone ranking in
  place; every AUC moves by 0.022 or less. Under this rule a subreddit
  joined with one action still counts as not joined.
- **NDCG@10** puts the disparity filter first (0.168 against 0.160 for
  cosine), so cosine's lead holds for AUC only.
- **The exact hypergeometric gateway test** gives the same result as
  the Poisson test (34% to 38% of pairs; Spearman 0.365).
- **The join model** keeps its gain at origin April (AUC 0.876 against
  0.842) and with 100,000 users per origin (0.871 against 0.834).
- **Bridging roles** computed on other backbones agree weakly with
  BiCM's (Spearman 0.04 to 0.28), so role results hold for BiCM only.

**More figures.** Activity ([Figure 1](figures/fig01_activity.png)),
the backbone matrix ([Figure 2](figures/fig02_backbone_matrix.png)),
roles and gateways ([Figure 5](figures/fig05_roles_gateways.png)) and
recommender gains ([Figure 7](figures/fig07_recommenders.png)) are in
`figures/`. Interactive versions are in `docs/interactive/`
([backbone test](docs/interactive/backbone_test.html),
[roles](docs/interactive/roles_gateways.html),
[gateway flows](docs/interactive/gateway_flows.html)); download and
open them in a browser with an internet connection.

## Limitations

- **Coverage.** 500 large subreddits from an undated list; smaller and
  newer communities are not studied.
- **Resolution.** No text and no timestamps within a month, so bots are
  found by name and a join is dated to its month.
- **Length.** Six months give four test months for the backbones and
  one for the recommenders.
- **Exploratory parts.** The activity null and the popularity baseline
  were added after the first results.
- **Roles.** Bridging roles depend on the backbone.
- **Checks not run.** Five registered alternatives are listed in the
  deviations log; no main result depends on them.
- **Tuning.** EASE and item kNN chose the last setting of their grids;
  for EASE the six settings differ by less than 0.001.
- **Population.** Reddit users are not a sample of any wider
  population.

## Relation to the earlier version

This study rebuilds a pair project presented to the ACCESS Lab. The
earlier version is kept unchanged at the tag
[`v0-baseline`](https://github.com/wafvocal/reddit-community-network/tree/v0-baseline)
and in [`archive/v0-baseline/`](archive/v0-baseline/); the original
repository is
[Accesslab_MiniProject_Alcantara-Vocal](https://github.com/wafvocal/Accesslab_MiniProject_Alcantara-Vocal).
A review found 64 method issues in it, 5 of them critical
([`docs/audit/`](docs/audit/)).

| Area | Earlier version | This version |
|---|---|---|
| May data | stopped on 25 May, unnoticed | rebuilt in full and checked |
| Backbone | disparity filter with an inverted test that kept the weakest links | BiCM at a 5% false discovery rate; four other methods compared |
| Communities | Louvain, one seed | Leiden consensus, two null models, a monthly stability test |
| Bridges | betweenness on the inverted backbone | participation coefficient and within-community z-score |
| Validation | none | five backbones tested on next-month joins |
| Movement | not studied | gateways tested against null models |
| Explaining joins | not studied | LightGBM with an ablation and SHAP |
| Recommendation | item-item similarity, tested on a random 10% of each user's subreddits | four models tuned on May and tested on later June joins, with gateway re-ranking |
| Reproducibility | notebooks run out of order | package, tests, continuous integration, one configuration file, data manifest, pre-registered plan |

## Reproducing the analysis

Python 3.11 or 3.12, about 6 GB of disk and, for the full pipeline,
about 32 GB of memory.

```bash
git clone https://github.com/wafvocal/reddit-community-network.git
cd reddit-community-network
pip install -e ".[dev,data]"
pytest
python scripts/download_data.py   # or: --from-folder <local copy>
```

Every file must match `data/MANIFEST.csv`. Thresholds and seeds are in
`config/default.yaml`, and each script's docstring lists its inputs and
outputs. Without the data, the tests, `make_figures.py` (all figures
except 2 and 3) and `build_report.py` still run from `results/`.

<details>
<summary>Full run order (the long steps take one to three hours each)</summary>

```bash
# Data and descriptive results
python scripts/build_reference.py
python scripts/build_interactions.py
python scripts/null_counts.py
python scripts/build_tails.py
python scripts/build_network.py
# Backbones, communities and roles (RQ1)
python scripts/build_backbone.py
python scripts/build_backbones.py
python scripts/build_communities.py
python scripts/stability_splits.py
# Backbone test (RQ2), one origin month per process
for t in 2024-02 2024-03 2024-04 2024-05; do
  python scripts/backbone_test.py --origin $t
done
# Gateways and roles (RQ3, RQ4)
python scripts/build_gateways.py
# Join model (RQ6): cache each origin's features, then fit
for t in 2024-02 2024-03 2024-04 2024-05; do
  python scripts/join_model.py --build $t
done
python scripts/join_model.py
# Recommenders (RQ5)
python scripts/recommend.py
# Registered sensitivity analyses
python scripts/sensitivity_bots.py
python scripts/sensitivity.py
for t in 2024-02 2024-03 2024-04 2024-05; do
  python scripts/backbone_test.py --origin $t --min-actions 2
done
python scripts/join_model.py --variant april
python scripts/join_model.py --variant users_100k
# Figures, interactive charts and the report
python scripts/make_figures.py
python scripts/make_interactive.py
python scripts/build_report.py
```

</details>

```
src/redditnet/   the package: loading, networks, backbones, tests, figures
tests/           test suite, run on Python 3.11 and 3.12
config/          every threshold, path and seed
scripts/         the pipeline, one script per step
results/         subreddit-level result tables
figures/         figures as PNG, SVG and PDF, each with alt text
docs/            analysis plan, data guide, audits, interactive charts
archive/         the earlier version, unchanged
```

## Citation

Cite this work with the metadata in [CITATION.cff](CITATION.cff).
Changes are listed in [CHANGELOG.md](CHANGELOG.md). Full references for
every method are in the report ([`main.ipynb`](main.ipynb),
References).
