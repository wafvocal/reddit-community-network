# How Reddit communities share users, and where users go next

[![CI](https://github.com/wafvocal/reddit-community-network/actions/workflows/ci.yml/badge.svg)](https://github.com/wafvocal/reddit-community-network/actions/workflows/ci.yml)
![Python 3.11 | 3.12](https://img.shields.io/badge/python-3.11%20%7C%203.12-1f5fa6)

## Summary

Most Reddit users take part in several communities, and the overlap
between communities shapes what spreads from one to another. This study
maps that overlap for 500 large subreddits from January to June 2024,
covering 13.5 million users and 274 million comments and posts. It then
tests whether the map predicts where users go next. Five ways of
building the network are compared by how well each predicts the
subreddits users join in the following month. Movements between
subreddits are then tested against null models to find the subreddits
that act as gateways.

The network that best predicts joins is the simplest one, cosine
similarity between subreddits' user sets (AUC 0.83). The statistically
validated network, which keeps only overlaps larger than subreddit size
explains, predicts worse than popularity alone (0.68 against 0.80).
Yet the same validated structure adds information once size is known:
in a model of who joins which subreddit, it raises the AUC from 0.83
to 0.87. Subreddits that bridge communities are more often gateways
(Spearman 0.34 to 0.37). The communities found in the pooled six months
do not hold month to month. Re-ranking recommendations towards gateway
subreddits raises the share outside a user's home community from 50%
to 61% at a 3% loss in NDCG@10. For platforms, size predicts most of
where users go next, and the validated structure adds a measurable
part.

**Status.** Version 1 is under final review. The analysis plan was fixed
and tagged ([`analysis-plan-v1`](docs/ANALYSIS_PLAN.md)) before any
result was computed, and every later change is dated in its deviations
log. Results for all six research questions and their registered
sensitivity analyses are below. The full technical report is
[`main.ipynb`](main.ipynb).

## Main findings

1. **Size predicts joins better than validated overlap.** Among five
   network methods, cosine similarity predicts next-month joins best
   (mean AUC 0.829). BiCM (0.681) and the noise-corrected backbone
   (0.674) score below popularity alone (0.799). Cosine is first, and
   BiCM and noise-corrected fall below popularity, in all four test
   months.
2. **Validated structure adds to size.** A join model with structure
   and role features reaches AUC 0.872 on users it has never seen,
   against 0.834 without them (difference 0.038, 95% CI 0.037 to
   0.039).
3. **Bridging subreddits tend to be gateways.** Subreddits whose BiCM
   links spread across communities send users into more other
   communities (Spearman 0.37, 95% CI 0.29 to 0.44), a moderate
   correlation. Which subreddits bridge depends on the backbone, so
   this holds for BiCM roles only.
4. **Gateways widen recommendations at a small cost.** Re-ranking the
   best recommender towards gateway subreddits raises the share of its
   top 10 outside the user's home community from 50% to 61%. NDCG@10
   falls from 0.184 to 0.179.
5. **Pooled communities are not stable month to month.** Seven
   communities separate clearly from null models, but each month
   agrees with them less than two random halves of that month agree
   with each other.

## 1. Background

People rarely belong to only one online community. Users shared between
two communities can carry conflict from one to the other (Kumar et al.,
2018). The best-known map of Reddit's communities was built from 2013
data (Olson & Neal, 2015). Reddit has changed since, including through
the 2023 protests over its data access and moderation policies.

Such maps start from a bipartite network of users and communities,
projected onto communities: two subreddits are linked by the users they
share. A projection links almost every pair, so a *backbone* keeps only
the links that matter. Methods differ on what "matters" means. The
disparity filter keeps links that are large relative to a subreddit's
other links (Serrano et al., 2009). The bipartite configuration model
(BiCM) keeps links larger than the subreddits' sizes and users' activity
would produce by chance (Saracco et al., 2017; Neal, 2014). The choice
changes the resulting map (Coscia & Rossi, 2019). Coscia and Neffke
(2017) checked one backbone by what it predicts; a comparison of several
methods on the same predictive task is rarer.

This study judges them by what they predict. If a backbone captures
how users move between communities, it should predict the
communities users join next. The literature search behind this study
found no month-by-month test of this kind across backbone methods on
Reddit, and no null-model test of gateway subreddits
([docs/audit/novelty_value.md](docs/audit/novelty_value.md)).

## 2. Research questions

1. **Structure.** Which groups of subreddits share more users than a
   null model that preserves subreddit size and user activity
   predicts, and are the groups stable across random seeds, resolution
   and months?
2. **Predictive validity.** Which backbone, built only from earlier
   months, best predicts the subreddits users join next month?
3. **Gateways.** Through which subreddits do users move into new
   ones, once subreddit size is taken into account?
4. **Roles.** Are the subreddits that bridge communities also the
   gateways?
5. **Discovery.** Does a gateway-aware recommender help users find
   subreddits outside their usual communities, and at what cost in
   accuracy?
6. **Drivers of joining.** In a model of who joins which subreddit, how
   much do network structure and roles add beyond size and activity?

## 3. Data

The data are monthly extracts of Reddit comments and submissions for
January to June 2024, limited to 500 large subreddits. Each record holds
an author, a subreddit and a count; there is no text. The extracts were
prepared for an earlier version of this project from public monthly
archives of Reddit. For 2024 those archives were collected by the Arctic
Shift project through Reddit's official API and distributed on Academic
Torrents (`docs/audit/data_acquisition.md`). Reddit asked in July 2026
for the raw monthly archives to be taken down, so this study uses only
the extracts already held and publishes no record-level data. Twelve
files (six months, two kinds) are checked against a SHA-256 manifest.
May was rebuilt from the raw archive after the earlier copy was found to
stop on 25 May ([docs/DATA.md](docs/DATA.md)).

Authors are replaced by salted 64-bit hashes before any analysis, and
no username leaves memory. Accounts are removed as bots by a named
list, by moderator-team names and by names ending in "bot"; together
they hold 0.58% of all actions. The name rule is imprecise by account
(29% of a hand-checked sample were clearly bots), but keeping those
accounts changes the backbone by less than 1% (Jaccard similarity
0.995; `results/bot_sensitivity.csv`). Only subreddit-level aggregates
are released.

![Figure 1](figures/fig01_activity.png)

**Figure 1.** Activity per user, January to June 2024. (a) Share of
users with at least a given number of comments and posts, on log
scales, with a power-law fit above 622 actions. (b) Lorenz curve: the
share of all actions made by the least active share of users.
*n* = 13.5 million users after bot removal.

Activity is concentrated. The most active 1% of users made 35% of all
actions, and the median user made 3 (Gini coefficient 0.834, 95% CI
0.833 to 0.834). The tail is heavy but not a pure power law: a
lognormal fits it better (Clauset et al., 2009; `results/tails.csv`).
This concentration is one reason the analysis treats every user who
shares two subreddits as one link, whatever their volume.

## 4. Methods

```mermaid
flowchart LR
    A[Monthly comments and posts<br/>500 subreddits, Jan to Jun 2024] --> B[Hash authors<br/>remove bots]
    B --> C[User by subreddit<br/>matrix]
    C --> D[Five backbones<br/>BiCM, noise-corrected,<br/>disparity, cosine, v0]
    D --> E[Communities and roles<br/>Leiden consensus]
    D --> F[Backbone test<br/>joins in month t + 1]
    C --> G[Gateway test<br/>moves A to B]
    E --> H[Bridges vs gateways]
    G --> H
    D --> I[Join model<br/>LightGBM, ablation, SHAP]
    E --> I
    G --> I
    E --> J[Recommenders<br/>gateway re-ranking]
    G --> J
```

**Backbone.** A user who posts or comments in a subreddit in a month is
a member of it that month. For each pair of subreddits, the number of
shared users is compared with the number the BiCM expects. Pairs are
kept at a false discovery rate of 5% (Benjamini & Hochberg, 1995). Each
kept pair is weighted by the logarithm of observed over expected shared
users. The fit reproduces every subreddit's size to within 1 in
10<sup>12</sup>, and it agrees with an independent implementation
(NEMtropy) to within 10<sup>-13</sup>.

**Communities and roles.** Communities are found with the Leiden
algorithm (Traag et al., 2019) over 20 random seeds and combined by
consensus (Lancichinetti & Fortunato, 2012). They are compared with two
null models, one that shuffles edge weights and one that rewires
edges. Each subreddit's role is described by its participation
coefficient, the spread of its links across communities, and its
within-community z-score, its centrality inside its own community
(Guimerà & Amaral, 2005). Stability is tested by comparing each
month's communities with the pooled ones against ten random splits of
that month's users.

**Backbone test.** For each month *t* from February to May, five
backbones are built from January to *t* only. They are BiCM, the
noise-corrected backbone (Coscia & Neffke, 2017), the disparity filter
and cosine similarity, plus the inverted filter of the earlier version
as a control that should fail. A user's score for a subreddit is the
summed edge weight from the subreddits they were active in at *t*.
Scores are compared with the subreddits each of 200,000 sampled users
joins in *t* + 1. The main measure is the AUC: the probability that a
subreddit the user joined scores above one they did not join, where 0.5
is chance. Differences between methods carry paired bootstrap intervals
over users and a Holm (1979) correction.

**Gateways.** A move from A to B is a user active in A in one month
who joins B the next. Each pair's movers are compared with the number
expected under a null model, with a one-tailed Poisson test, a 5%
false discovery rate and at least 20 movers. The registered null
accounts for subreddit size only. A second null, added after the first
results, also accounts for how many subreddits each user joins.

**Join model.** A gradient-boosted classifier (LightGBM; Ke et al.,
2017) predicts whether a user joins a candidate subreddit next month,
from features computed on earlier months only. It is trained on origin
months February to April and tested on May, on users absent from
training. An ablation removes the structure and role features, and
SHAP values (Lundberg & Lee, 2017) show how much each feature
contributes to the model's predictions.

**Recommenders.** Four recommenders are compared: popularity, item kNN
(Sarwar et al., 2001), EASE (Steck, 2019) and RP3beta (Paudel et al.,
2017). They are trained on January to April and tuned on May joins.
Each is then refitted on January to May and tested once on June joins
of 200,000 sampled users. The re-ranker follows maximal marginal
relevance (Carbonell & Goldstein, 1998). From a model's top 50
candidates it favours subreddits outside the user's home community
that a gateway edge leads to, with a weight chosen on May. Its gateway
edges use the exploratory activity null, as the join model does. The
backbone, communities and gateways come from the training months only,
and three tests check that no June data reach training.

Every primary choice, threshold and decision rule is in
[docs/ANALYSIS_PLAN.md](docs/ANALYSIS_PLAN.md).

## 5. Results

### 5.1 Communities (RQ1)

The BiCM keeps 28,152 of the 124,750 subreddit pairs (22.6%). Within
that backbone, Leiden finds seven communities with modularity 0.233,
far above both null models (z = 21 against shuffled weights, z = 167
against rewired edges). Figure 2 shows the backbone ordered by these
communities, and Figure 3 shows how they connect.

![Figure 2](figures/fig02_backbone_matrix.png)

**Figure 2.** The BiCM backbone of January to June 2024, ordered by
community. Each row and column is a subreddit. A coloured cell is a
pair that shares more users than the null model expects; darker cells
show a larger excess. Squares on the diagonal are the seven
communities.

![Figure 3](figures/fig03_communities.png)

**Figure 3.** The seven communities and the links between them. Node
size is the number of subreddits; line width is the share of
subreddit pairs between two communities that the backbone keeps. Each
community is named by its three subreddits with the most users; C1 is
the largest.

The communities are distinct but not stable. Across 20 seeds, single
runs agree with each other at an adjusted Rand index (ARI) of 0.71 on
average, where 1 means identical partitions. Each month's communities
agree with the pooled ones at an ARI of 0.62 to 0.66. Two random halves
of the same month agree at 0.72 to 0.90, so every month falls below its
own split-half range (`results/community_stability.csv`). Months also
split into 9 to 12 communities, against 7 when pooled. The pooled map
therefore merges finer structure that changes from month to month, and
it should be read as an average, not as a fixed partition of Reddit.

### 5.2 Which backbone predicts joins (RQ2)

The backbones that remove the effect of size predict joins worst
(Figure 4). Cosine similarity, which keeps every pair and weights it
by overlap, reaches a mean AUC of 0.829. The disparity filter (0.797)
and popularity alone (0.799) follow. BiCM (0.681) and the
noise-corrected backbone (0.674) score well below popularity, and the
control scores 0.430, below chance, as a broken filter should.

![Figure 4](figures/fig04_backbone_test.png)

**Figure 4.** AUC for next-month joins by network method. Each dot is
one origin month (February to May 2024); the number at the right is
the mean. 200,000 sampled users per month. The dotted line marks
chance. Popularity alone was added as a baseline after the first
month was computed.

In AUC, every planned pair of methods differs in all four months after
the Holm correction (`results/backbone_test_pairs.csv`). Two exceptions
concern other comparisons. In recall at 10, disparity and cosine do not
differ in April (adjusted *p* = 0.07). In AUC, disparity is no better
than popularity in February or April (adjusted *p* = 0.36 and 0.14), the
popularity family. The gap between BiCM and popularity is consistent
with what BiCM is built to do. It removes the part of overlap that size
explains, and size is what best predicts where users go.

### 5.3 Gateways and bridges (RQ3, RQ4)

Under the registered null, 34% to 38% of all subreddit pairs pass the
gateway test in each month, too many to single out any gateway. That
null ignores that the most active users join many subreddits. The second
null accounts for this and keeps 13% to 14% of pairs; because it was
added after the first results, findings under it are exploratory.

![Figure 5](figures/fig05_roles_gateways.png)

**Figure 5.** Bridging role and gateway strength of the 500 subreddits.
The horizontal axis is the participation coefficient (0: all links
within one community; higher: links spread over several). The vertical
axis is the within-community z-score. Point size is the number of
gateway edges it has into subreddits of other communities. Dotted lines
mark the role boundaries of Guimerà and Amaral (2005).

Under both nulls, subreddits that bridge communities send users into
more other communities (Figure 5). The Spearman correlation between
participation and gateway score is 0.37 (95% CI 0.29 to 0.44) under the
registered null and 0.34 (0.24 to 0.43) under the second
(`results/roles_gateways.csv`). The largest gateways are broad
subreddits such as r/askreddit, r/nostupidquestions and r/movies. Under
the activity null, all eight largest have a participation coefficient
between 0.65 and 0.72, against a median of 0.53 across all 500.

### 5.4 What predicts a join (RQ6)

The join model reaches AUC 0.872 on 188,030 users absent from
training, at origin May (features up to May, joins in June). Without the
structure and role features it reaches 0.834; the difference is 0.038
(95% CI 0.037 to 0.039; `results/join_model_ablation.csv`). A logistic
regression on all nine features reaches 0.866, close to LightGBM; its
own ablation was not run.

![Figure 6](figures/fig06_join_model.png)

**Figure 6.** Share of the join model's mean absolute SHAP value by
feature. Colours mark feature groups: activity (gray), network
structure (blue) and roles (orange). LightGBM trained on origins
February to April 2024 and tested on origin May (joins in June).

The candidate's size carries 39% of the model, the largest single
share (Figure 6). Network structure carries 37% in total, led by the
validated overlap with the user's subreddits (21%) and gateway links
(12%). Read together with Section 5.2, this is consistent with one
account of the apparent contradiction: validated overlap predicts
joins poorly on its own because it removes size, and it helps once
size is supplied separately.
SHAP values describe what the model uses; they do not show cause.

### 5.5 Recommendation and discovery (RQ5)

All three learned recommenders rank June joins above popularity
(Figure 7). EASE reaches an NDCG@10 of 0.184 and RP3beta 0.182, against
0.145 for popularity; the gain over popularity is 0.039 for EASE (95% CI
0.038 to 0.040). Item kNN gains less (0.155). Every comparison with
popularity passes the Holm correction
(`results/recommender_pairs.csv`).

![Figure 7](figures/fig07_recommenders.png)

**Figure 7.** Accuracy and reach of each recommender on June 2024
joins. (a) NDCG@10. (b) Share of each user's top 10 outside their home
community, the community holding most of their earlier subreddits.
Models were tuned on May and refitted on January to May. 200,000
sampled users with at least one June join.

Re-ranking trades a small loss in accuracy for wider lists (Figure 8).
The rule chose a weight of 0.1 on May. On June it raises the share of
EASE's top 10 outside the home community from 50% to 61% and finds
more of the joins made there: recall of those joins rises from 0.233 to
0.250. NDCG@10 falls by 0.005 (95% CI 0.0046 to 0.0052), or 3%.

![Figure 8](figures/fig08_rerank_tradeoff.png)

**Figure 8.** NDCG@10 against the share of the top 10 outside the
home community, for each re-ranking weight from 0 to 0.5. Gray: May,
where the weight was chosen; green: the June test. The circle marks
the chosen weight.

Two comparisons qualify this result. Popularity places 74% of its list
outside the home community, more than the re-ranker, yet finds fewer
of the joins made there (0.232). Reaching outside the home community
thus does not by itself find the subreddits users join there. RP3beta
without re-ranking already matches the re-ranked EASE on those joins
(0.251) at a higher NDCG@10. Re-ranking helped EASE, whose lists stay
closest to the home community (50% outside); RP3beta was not
re-ranked, so its gain is untested.

### 5.6 Sensitivity analyses

The analysis plan names one alternative for each main choice. The
alternatives were run after the main results and were not used to
select them. Table 1 shows how the backbone and its communities respond.
The backbone changes least under a stricter test level and most when
the most active users are removed. The communities change most when
edge weights are dropped.

**Table 1.** Network sensitivity, compared with the main BiCM backbone
(28,152 pairs, 7 communities). Jaccard is the share of edges the two
backbones have in common; ARI is the agreement of community labels,
where 1 means identical.

| Alternative | Edges | Jaccard | Communities | ARI |
|---|---:|---:|---:|---:|
| Comments only | 28,462 | 0.90 | 9 | 0.71 |
| Users above 190 actions (top 2%) removed | 25,684 | 0.81 | 7 | 0.82 |
| False discovery rate 0.01 | 27,110 | 0.96 | 6 | 0.94 |
| Unweighted edges | 28,152 | 1.00 | 6 | 0.65 |

Resolution also sets the number of communities: Leiden finds 5 at
resolution 0.75 and 9 at 1.25 (`results/community_summary.csv`). The
count of seven thus depends on resolution, as the 9 to 12 communities
found in single months (Section 5.1) also show.

The backbone test gives the same ranking when a join must include at
least two actions. Every AUC moves by 0.022 or less, all 40 planned
comparisons still pass the Holm correction, and BiCM still scores below
popularity (0.678 against 0.798). Only the two weakest backbones swap
places: noise-corrected rises from 0.674 to 0.695, above BiCM. The
measure matters more than the join rule. On NDCG@10, which rewards
placing joined subreddits near the top of a user's list, the disparity
filter ranks first (mean over four months 0.168, against 0.160 for
cosine). Cosine's lead in Section 5.2 holds for AUC only.

The gateway results do not depend on the Poisson approximation. The
exact hypergeometric test passes 34% to 38% of pairs, as the Poisson
test does, and gives the same correlation between participation and
gateway score (0.365, 95% CI 0.28 to 0.44). The join model's gain from
structure also holds in two further set-ups. Tested at origin April
(joins in May), it
reaches AUC 0.876 against 0.842 without the structure and role features
(191,776 users). Trained and tested on 100,000 users per origin, it
reaches 0.871 against 0.834 (96,922 test users).

Bridging roles are the least stable result. With the communities held
fixed, participation coefficients computed on the other backbones agree
only weakly with those from BiCM: Spearman 0.04 for disparity, 0.22 for
noise-corrected and 0.28 for cosine (`results/sensitivity_roles.csv`).
Which subreddits count as bridges thus depends on the backbone, and the
link between bridges and gateways in Section 5.3 is shown for BiCM
roles only.

### 5.7 Interactive versions

Three interactive charts are in `docs/interactive/`: the backbone
test ([backbone_test.html](docs/interactive/backbone_test.html)), the
role plane ([roles_gateways.html](docs/interactive/roles_gateways.html))
and gateway flows between communities
([gateway_flows.html](docs/interactive/gateway_flows.html)). GitHub
shows HTML as source, so download a file and open it in a browser;
the charts load Plotly from its CDN and need an internet connection.

## 6. Limitations

- The 500 subreddits come from an undated list of large subreddits, so
  smaller and newer communities are outside the study.
- The data have no timestamps within a month and no text. Bots are
  therefore found by name only, and a join is dated to its month.
- Six months allow four test months for prediction. Seasonal or
  longer-term change cannot be separated from month-to-month noise.
- Bridging roles depend on the backbone used to compute them (Section
  5.6), so the role results describe the BiCM backbone only.
- Five registered alternatives were not run within the four days: the
  pooled-history backbone test, the unweighted neighbour score,
  per-origin gateway scores, the recommender's April tuning and its
  activity cuts (5, 11 and 30 actions). They are listed in the
  deviations log.
- EASE and item kNN chose the last setting in their tuning grids. For
  EASE the six settings differ by less than 0.001 in May NDCG@10, so
  a wider grid would change little; item kNN used every neighbour, and
  RP3beta chose the larger alpha.
- Under the two-action join rule, a subreddit joined with one action
  stays a candidate and counts as not joined, which lowers every
  method's score alike.
- The recommender scores 200,000 sampled users per month, and "home
  community" is one community per user; users active across several
  communities are only partly described by it.
- The second gateway null and the popularity baseline were added after
  first results were seen; results that depend on them are reported as
  exploratory.
- Reddit users are not a sample of any wider population, and the
  findings describe these subreddits in this period.

## 7. Relation to the earlier version

This repository rebuilds a pair project presented to the ACCESS Lab,
kept unchanged at the tag
[`v0-baseline`](https://github.com/wafvocal/reddit-community-network/tree/v0-baseline)
and in [`archive/v0-baseline/`](archive/v0-baseline/); the original
repository is
[Accesslab_MiniProject_Alcantara-Vocal](https://github.com/wafvocal/Accesslab_MiniProject_Alcantara-Vocal).
A review of that version found 64 method issues, 5 of them critical
([docs/audit](docs/audit/)).

| Area | Earlier version | This version |
|---|---|---|
| May data | stopped on 25 May, unnoticed | rebuilt in full and checked |
| Backbone | disparity filter with an inverted test, which kept the weakest links | BiCM at a 5% false discovery rate; four other methods compared |
| Communities | Louvain, one seed | Leiden consensus, two null models, a monthly stability test |
| Bridges | betweenness on the inverted backbone | participation coefficient and within-community z-score |
| Validation | none | five backbones tested on next-month joins |
| Movement | not studied | gateways tested against null models |
| Explaining joins | not studied | LightGBM with an ablation and SHAP |
| Reproducibility | notebooks run out of order | package, tests, continuous integration, one configuration file, data manifest, pre-registered plan |

## 8. Reproducing the analysis

You need Python 3.11 or 3.12, about 6 GB of disk and, for the full
pipeline, about 32 GB of memory.

```bash
git clone https://github.com/wafvocal/reddit-community-network.git
cd reddit-community-network
pip install -e ".[dev,data]"
pytest
python scripts/download_data.py
```

If some months are no longer shared online, import them from a local
copy with `python scripts/download_data.py --from-folder <folder>`.
Every file must match `data/MANIFEST.csv`. The scripts then run in
the order below. Each script's docstring lists its inputs and outputs,
and every threshold and seed is in `config/default.yaml`. With 32 GB of
memory, run one origin month per process, as shown; the long steps
take one to three hours each.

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
# Backbone test (RQ2), one origin month at a time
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

Without the data, the tests, `make_figures.py` (figures 1 and 4 to 8;
figures 2 and 3 need the private backbone file) and `build_report.py`
still run from the committed `results/`.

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

## References

Benjamini, Y., & Hochberg, Y. (1995). Controlling the false discovery
rate: A practical and powerful approach to multiple testing. *Journal
of the Royal Statistical Society: Series B*, *57*(1), 289–300.

Carbonell, J., & Goldstein, J. (1998). The use of MMR, diversity-based
reranking for reordering documents and producing summaries. In
*Proceedings of the 21st Annual International ACM SIGIR Conference on
Research and Development in Information Retrieval* (pp. 335–336).

Clauset, A., Shalizi, C. R., & Newman, M. E. J. (2009). Power-law
distributions in empirical data. *SIAM Review*, *51*(4), 661–703.

Coscia, M., & Neffke, F. M. H. (2017). Network backboning with noisy
data. In *Proceedings of the 33rd IEEE International Conference on
Data Engineering* (pp. 425–436).

Coscia, M., & Rossi, L. (2019). The impact of projection and
backboning on network topologies. In *Proceedings of the 2019
IEEE/ACM International Conference on Advances in Social Networks
Analysis and Mining*.

Guimerà, R., & Amaral, L. A. N. (2005). Functional cartography of
complex metabolic networks. *Nature*, *433*, 895–900.

Holm, S. (1979). A simple sequentially rejective multiple test
procedure. *Scandinavian Journal of Statistics*, *6*(2), 65–70.

Ke, G., Meng, Q., Finley, T., Wang, T., Chen, W., Ma, W., Ye, Q., &
Liu, T.-Y. (2017). LightGBM: A highly efficient gradient boosting
decision tree. In *Advances in Neural Information Processing Systems
30*.

Kumar, S., Hamilton, W. L., Leskovec, J., & Jurafsky, D. (2018).
Community interaction and conflict on the web. In *Proceedings of the
2018 World Wide Web Conference* (pp. 933–943).

Lancichinetti, A., & Fortunato, S. (2012). Consensus clustering in
complex networks. *Scientific Reports*, *2*, 336.

Lundberg, S. M., & Lee, S.-I. (2017). A unified approach to
interpreting model predictions. In *Advances in Neural Information
Processing Systems 30*.

Neal, Z. P. (2014). The backbone of bipartite projections: Inferring
relationships from co-authorship, co-sponsorship, co-attendance and
other co-behaviors. *Social Networks*, *39*, 84–97.

Olson, R. S., & Neal, Z. P. (2015). Navigating the massive world of <!-- prose-ok -->
reddit: Using backbone networks to map user interests in social media.
*PeerJ Computer Science*, *1*, e4.

Paudel, B., Christoffel, F., Newell, C., & Bernstein, A. (2017).
Updatable, accurate, diverse, and scalable recommendations for
interactive applications. *ACM Transactions on Interactive Intelligent
Systems*, *7*(1), 1–34.

Saracco, F., Straka, M. J., Di Clemente, R., Gabrielli, A., Caldarelli,
G., & Squartini, T. (2017). Inferring monopartite projections of
bipartite networks: An entropy-based approach. *New Journal of
Physics*, *19*, 053022.

Sarwar, B., Karypis, G., Konstan, J., & Riedl, J. (2001). Item-based
collaborative filtering recommendation algorithms. In *Proceedings of
the 10th International Conference on World Wide Web* (pp. 285–295).

Serrano, M. Á., Boguñá, M., & Vespignani, A. (2009). Extracting the
multiscale backbone of complex weighted networks. *Proceedings of the
National Academy of Sciences*, *106*(16), 6483–6488.

Steck, H. (2019). Embarrassingly shallow autoencoders for sparse data.
In *The World Wide Web Conference* (pp. 3251–3257).

Traag, V. A., Waltman, L., & van Eck, N. J. (2019). From Louvain to
Leiden: Guaranteeing well-connected communities. *Scientific Reports*,
*9*, 5233.

## Citation and changes

Cite this work with the metadata in [CITATION.cff](CITATION.cff).
Changes are listed in [CHANGELOG.md](CHANGELOG.md).
