# Predictive validity of network backbones and gateway subreddits in Reddit's co-membership network, January to June 2024

[![CI](https://github.com/wafvocal/reddit-community-network/actions/workflows/ci.yml/badge.svg)](https://github.com/wafvocal/reddit-community-network/actions/workflows/ci.yml)
![Python 3.11 | 3.12](https://img.shields.io/badge/python-3.11%20%7C%203.12-1f5fa6)

Reddit users take part in several communities at once, so the users
that two subreddits share link them into a network. This study builds
that network for 500 large subreddits from 274 million comments and
posts by 13.5 million users, January to June 2024, and asks which
version of the network best predicts where users go next. Five
backbones,
filtered versions of the network that keep only the links passing a
test, are compared by how well they predict the subreddits users join
in the following month. Movements between subreddits are then tested
against null models to find gateway subreddits, and a join model and a
recommender measure what the network adds beyond subreddit size. Size
predicts most joins, while the statistically validated structure adds
a smaller, measurable part once size is accounted for.

The full technical report is in [`main.ipynb`](main.ipynb), the
analysis plan with its dated changes in
[`docs/ANALYSIS_PLAN.md`](docs/ANALYSIS_PLAN.md), and the data guide in
[`docs/DATA.md`](docs/DATA.md).

## Main findings

| Question | Answer |
|---|---|
| Do subreddits form stable communities? (RQ1) | Seven communities stand well above null models (modularity 0.233), but each month's partition agrees with the pooled one less than two halves of that month agree with each other. |
| Which backbone best predicts next-month joins? (RQ2) | Cosine similarity (mean AUC 0.829). The validated BiCM backbone (0.681) scores below popularity alone (0.799) in all four test months. |
| Which subreddits are gateways, and are they the bridges? (RQ3, RQ4) | Bridging subreddits tend to be gateways (Spearman 0.37, 95% CI 0.29 to 0.44), a moderate link that holds for BiCM roles only. |
| Can recommendations reach beyond a user's own community? (RQ5) | Gateway re-ranking raises the share of the top 10 outside the home community from 50% to 61%, at a 3% loss in NDCG@10. |
| Does validated structure add to size? (RQ6) | A join model reaches AUC 0.872 with structure and role features and 0.834 with them removed (difference 0.038, 95% CI 0.037 to 0.039). |

## Data

The data are monthly counts of comments and submissions by author and
subreddit for 500 large subreddits, January to June 2024; the records
hold counts only.
They come from public Reddit archives that the Arctic Shift project
collected through Reddit's official API and distributed on Academic
Torrents. Each of the twelve files matches a SHA-256 manifest and is complete in
every author, subreddit and count field; May was rebuilt after the earlier copy was found to
end on 25 May. Bot accounts, found by a named list, moderator-team
names and names ending in "bot", hold 0.58% of all actions and are
removed. Keeping the uncertain ones changes the backbone by less than
1% (Jaccard 0.995).

The most active 1% of users make 35% of all actions while the median
user makes only 3 (Gini 0.834), and a lognormal describes this
concentrated activity better than a power law. Authors are replaced by
salted hashes when the data are loaded, and only subreddit-level
aggregates are published, in line with Reddit's July 2026 request to
take the raw archives down.

## Methods

![Figure 1](figures/fig01_pipeline.png)

**Figure 1.** Study pipeline, from the monthly archives to the analyses
that answer each research question.

| Step | Method | Main settings |
|---|---|---|
| Network | Two subreddits are linked by the users active in both in a month | 500 subreddits, 124,750 pairs |
| Backbone | Bipartite configuration model, BiCM (Saracco et al., 2017) | one-tailed test at a 5% false discovery rate; weight = log(observed / expected shared users) |
| Comparison backbones | Noise-corrected, disparity filter, cosine; the earlier version's inverted filter as a control | built from months up to *t* only |
| Communities and roles | Leiden consensus; participation coefficient and within-community z-score | 20 seeds, resolution 1.0; shuffled and rewired null models |
| Backbone test (RQ2) | Score each candidate by summed edge weight from the user's subreddits | origins February to May, 200,000 users each; AUC with paired bootstrap and Holm correction |
| Gateways (RQ3, RQ4) | Movers from A to B against a null model, Poisson test | 5% false discovery rate, at least 20 movers; size null (registered) and activity null (exploratory) |
| Join model (RQ6) | LightGBM with an ablation, a logistic check and SHAP values | trained on origins February to April, tested on origin May with unseen users |
| Recommenders (RQ5) | Popularity, item kNN, EASE, RP3beta; gateway-aware MMR re-ranking | tuned on May, tested once on June; gateway edges from the activity null |

Every test uses only months before the one it predicts, and the test
suite checks this for the backbone test and the recommenders. Changes
made after the first results are dated in the plan's deviations log,
and analyses added at that stage are reported as exploratory.

## Results

### Communities (RQ1)

The BiCM keeps 28,152 of the 124,750 subreddit pairs, and Leiden
divides them into seven communities. The partition stands far above
both null models (z = 21 against shuffled weights, z = 167 against
rewired edges), yet it shifts from month to month. Single months split
into 9 to 12 communities and match the pooled map at an adjusted Rand
index of 0.62 to 0.66. Two random halves of one month match more
closely, at 0.72 to 0.90. The pooled map is therefore best read as an
average over the six months.

![Figure 4](figures/fig04_communities.png)

**Figure 4.** Communities of the pooled BiCM backbone, January to June
2024.

### Which backbone predicts joins (RQ2)

The ranking in Figure 5 holds in every test month, and all ten planned
comparisons between the five methods pass the Holm correction in each
of them. BiCM and the
noise-corrected backbone remove the part of the overlap that subreddit
size explains. Since size is the strongest single predictor of where
users go, their low scores are consistent with that design. The earlier
version's inverted filter scores 0.430, below chance. Cosine's lead
holds for AUC; on NDCG@10, which rewards placing joined subreddits near
the top of a list, the disparity filter ranks first (0.168 against
0.160).

![Figure 5](figures/fig05_backbone_test.png)

**Figure 5.** Gap in next-month join AUC between each network method
and popularity alone, origin months February to May 2024.

### Gateways and bridges (RQ3, RQ4)

Under the registered null, which accounts only for subreddit size, 34%
to 38% of all pairs pass the gateway test, too many to single out
gateways. The exploratory activity null also accounts for how many
subreddits each user joins and keeps 13% to 14% of pairs. Under both
nulls, subreddits whose links spread across communities send users into
more other communities (Spearman 0.37 and 0.34). The strongest gateways
are broad subreddits such as r/askreddit, r/nostupidquestions and
r/movies ([Figure 6](figures/fig06_roles_gateways.png)).

### What drives a join (RQ6)

The join model is a LightGBM classifier tested on 188,030 users held
out from training; a logistic regression on the same nine features
reaches a similar AUC of 0.866. Among the structural features,
validated overlap with the user's own subreddits carries the most
weight (21% of the SHAP value), followed by gateway edges (12%). Read
with RQ2, this is consistent with validated overlap predicting poorly
alone because it removes size, and adding information once size enters
as a separate feature.

![Figure 7](figures/fig07_join_model.png)

**Figure 7.** Features of the join model, origin May 2024 with joins in
June.

### Recommendation and discovery (RQ5)

EASE (NDCG@10 0.184) and RP3beta (0.182) rank June joins best, ahead of
item kNN (0.155) and popularity (0.145), and each gain over popularity
passes the Holm correction. Re-ranking EASE towards gateway subreddits
also finds more of the joins users make outside their home community,
raising recall of those joins from 0.233 to 0.250. Popularity, which
places 74% of its list outside the home community, finds fewer of those
joins (0.232), so reaching outside the home community and finding the
joins made there are separate measures. RP3beta reaches 0.251 on those joins with its own ranking, and
re-ranking it is left for future work.

![Figure 9](figures/fig09_rerank_tradeoff.png)

**Figure 9.** Re-ranking of EASE at weights from 0 to 0.5, on May
(tuning) and June (test).

### Sensitivity

Each main choice was paired in advance with a registered alternative,
and these alternatives were run after the main results as checks on
them. Every network check keeps a
Jaccard similarity of at least 0.81 with the main backbone.

| Alternative | Edges | Jaccard with main | Communities | ARI with main |
|---|---:|---:|---:|---:|
| Comments only | 28,462 | 0.90 | 9 | 0.71 |
| Top 2% most active users removed | 25,684 | 0.81 | 7 | 0.82 |
| False discovery rate 0.01 | 27,110 | 0.96 | 6 | 0.94 |
| Unweighted edges | 28,152 | 1.00 | 6 | 0.65 |

Leiden finds 5 communities at resolution 0.75 and 9 at 1.25, so the
number of communities depends on that setting, while the other checks
agree with the main results. Counting only joins with at least
two actions keeps the backbone ranking and moves every AUC by 0.022 or
less. The exact hypergeometric gateway test passes 34% to 38% of pairs,
as the Poisson test does, with a Spearman correlation of 0.365. The
join model keeps its gain at origin April (AUC 0.876 against 0.842) and
with 100,000 users per origin (0.871 against 0.834). Bridging roles
computed on the other backbones agree only weakly with BiCM's
(Spearman 0.04 to 0.28), which is why the role results are stated for
BiCM alone.

Four further figures show activity per user
([Figure 2](figures/fig02_activity.png)), the backbone matrix
([Figure 3](figures/fig03_backbone_matrix.png)), roles and gateways
([Figure 6](figures/fig06_roles_gateways.png)) and the recommenders'
gains ([Figure 8](figures/fig08_recommenders.png)). Interactive
versions of the backbone test, the role plane and the gateway flows
are in [`docs/interactive/`](docs/interactive/); they open in a browser
after download and load Plotly from the internet.

## Limitations

- The 500 subreddits come from an undated list of large subreddits, so
  the study covers large communities only.
- The data hold counts per month only, so bots are found by name and
  each join is dated to its month.
- Six months give four test months for the backbones and one for the
  recommenders.
- The activity null and the popularity baseline were added after the
  first results and are reported as exploratory.
- The two-action join rule counts a subreddit joined with one action
  as a non-join.
- Five registered alternatives remain to be run; the deviations log
  lists them, and the main results rest on the registered analyses.
- EASE and item kNN chose the last setting of their tuning grids,
  although for EASE the six settings differ by less than 0.001.
- Reddit users are a self-selected population, so the findings describe
  these subreddits in this period.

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
| Movement | outside its scope | gateways tested against null models |
| Explaining joins | outside its scope | LightGBM with an ablation and SHAP |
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

Every downloaded file must match `data/MANIFEST.csv`, every threshold
and seed is in `config/default.yaml`, and each script's docstring lists
its inputs and outputs. The committed `results/` alone are enough to
run the tests, `build_report.py` and `make_figures.py`, which then
redraws every figure except 3 and 4.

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
