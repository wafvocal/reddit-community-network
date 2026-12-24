# Reddit Community Network

[![CI](https://github.com/wafvocal/reddit-community-network/actions/workflows/ci.yml/badge.svg)](https://github.com/wafvocal/reddit-community-network/actions/workflows/ci.yml)
![Python 3.11 | 3.12](https://img.shields.io/badge/python-3.11%20%7C%203.12-1b64be)

Which network method best predicts where Reddit users go next, and
through which subreddits do they move? This project builds a
statistically validated map of how the 500 largest subreddits share
users (January to June 2024, about 13 million users), then tests five
ways of building that map by how well each predicts the new subreddits
users join the following month, and finds the gateway subreddits users
pass through.

**Status: v1 in progress.** The analysis plan was fixed and tagged
([`analysis-plan-v1`](docs/ANALYSIS_PLAN.md)) before any result was
computed. Results for RQ1 to RQ4 and RQ6 are below. RQ5, the
recommenders and the gateway-aware re-ranking, has no result yet; it and
the report come next. Changes to the plan made after it was tagged are
listed, with reasons, in its deviations log.

## Why it matters

**Science.** People rarely belong to one online community, and how
communities share members shapes what spreads between them, from
information to conflict (Kumar et al., 2018). The best-known map of
Reddit's community structure uses 2013 data (Olson & Neal, 2015), and
the platform has changed since, including the 2023 API and moderator
protests. This project re-maps the 500 largest subreddits for 2024 with
a statistically validated backbone (Neal, 2014; Saracco et al., 2017),
reports how much the conclusions depend on that choice (Coscia & Rossi,
2019), and tests whether the structure holds month to month and
predicts which communities users join next.

**Business.** Community platforms face the same questions: which
community should a member see next, which audiences overlap, and where
could problems spill across. Reddit recommends communities in its feed
and sells community-based ad targeting. This project shows, on open
data and against tuned baselines (Ferrari Dacrema et al., 2019), how a
validated overlap graph can drive discovery-oriented recommendations
and audience-overlap analysis, a method that carries over to any
member-by-group platform. It is a non-commercial, educational analysis
that publishes only subreddit-level aggregates.

## What is new

Network backbones are usually judged by how they look; this project
judges them by what they predict. Two parts are new on Reddit, as far as
the literature search found
([docs/audit/novelty_value.md](docs/audit/novelty_value.md)):

1. **A time-split test of backbone methods.** Five backbones (BiCM,
   noise-corrected, disparity, plain cosine, and the inverted filter of
   v0 as a known-bad control) are built from earlier months and scored
   on the subreddits users join the next month. Coscia & Neffke (2017)
   used a predictive check for one method; a month-by-month comparison
   across methods on Reddit was not found.
2. **Gateways tested against a null model.** A move from subreddit A to
   B counts when users active in A one month join B the next. Each
   move is tested against a size-only null with false-discovery
   control. Earlier gateway studies on Reddit used random-walk scores
   or attention-flow graphs without such a test.

The project then checks whether the subreddits that bridge communities
are also the gateways users move through, and whether a gateway-aware
re-ranking helps users find subreddits outside their usual communities.
Finally, an interpretable model of who joins which subreddit measures
how much the validated structure explains beyond size and activity.
The structure itself (a BiCM-validated backbone with Leiden communities)
updates Olson & Neal's (2015) map with 2024 data.

## Research questions

1. **Structure.** Which groups of subreddits share more users than a
   degree-preserving null model predicts, at a false discovery rate of
   0.05, and do they hold across seeds, resolution and the six
   months?
2. **Predictive validity.** Which backbone method, built from earlier
   months, best predicts the new subreddits users join next month?
3. **Gateways.** Which subreddits do users pass through when they join
   a new one, once each subreddit's size is accounted for?
4. **Roles and flows.** Are the subreddits that bridge communities also
   the gateways?
5. **Discovery.** Does a gateway-aware re-ranking raise the share of new
   subreddits found outside a user's usual communities, and at what
   cost in accuracy?
6. **What drives joining.** In a learned model of next-month joins, how
   much do structure and roles add beyond size and activity?

## Approach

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
```

1. **Data.** Twelve monthly files of comments and submissions, checked
   against a SHA-256 manifest; authors replaced by salted hashes; bots
   removed by a named list and rules checked by hand.
2. **Backbone.** A binary user-subreddit matrix is projected onto
   subreddits, and each pair's shared users is tested against the
   bipartite configuration model (BiCM) with a Benjamini-Hochberg false
   discovery rate of 5%.
3. **Communities and roles.** Leiden consensus over 20 seeds against a
   configuration-model null; participation coefficient and
   within-community degree; the same pipeline on each month.
4. **Backbone test.** For each month from February to May, every
   backbone is built from the months up to it and scores each user's
   possible next subreddits; AUC and Recall@10 with paired bootstrap
   intervals and a Holm correction.
5. **Gateways.** Moves from A to B between consecutive months, tested
   with a one-tailed Poisson null and a 5% false discovery rate. The
   registered null accounts for subreddit size only; a second null
   also accounts for how many subreddits each user joins.
6. **Recommenders.** Train January to April, tune on May, test on June:
   popularity, item kNN, EASE and RP3beta, plus a gateway-aware
   re-ranking whose weight is fixed on May by a written rule.
7. **Join model.** A LightGBM classifier of whether a user joins a
   candidate subreddit next month, trained on February to April and
   tested on May to June. An ablation removes the structure and role
   features to measure what they add, and SHAP values show which
   signals the model relies on (association, not cause).

Every primary choice and decision rule is in
[docs/ANALYSIS_PLAN.md](docs/ANALYSIS_PLAN.md) (tagged before any
result).

## From v0 to this version

This repository rebuilds a pair mini-project presented to the ACCESS
Lab. That version is kept unchanged at the tag
[`v0-baseline`](https://github.com/wafvocal/reddit-community-network/tree/v0-baseline)
and in [`archive/v0-baseline/`](archive/v0-baseline/); the original
repository is
[Accesslab_MiniProject_Alcantara-Vocal](https://github.com/wafvocal/Accesslab_MiniProject_Alcantara-Vocal).
A review of v0 found 64 method issues, 5 of them critical
([docs/audit](docs/audit/)).

| Area | v0 | This version |
|---|---|---|
| Backbone | disparity filter with an inverted test (kept the weakest edges) | BiCM-validated backbone; corrected disparity and noise-corrected as checks |
| Communities | Louvain, one seed | Leiden consensus, null model, six monthly networks |
| Bridges | betweenness on the inverted backbone | participation coefficient and within-community degree |
| Bots | `[deleted]`, AutoModerator, then the top 2% of users removed | named list and rules, checked by hand; top 2% kept as a sensitivity run |
| Recommender | random split; similarity built with test items | time split, training-only statistics, four models, CIs, gateway-aware re-ranking |
| Backbone choice | one method, never tested | five methods compared on next-month joins |
| Movement | not studied | gateways tested against a null model |
| Explaining joins | not studied | LightGBM with an ablation and SHAP |
| Reproducibility | notebooks run out of order | package, tests, CI, one config, data manifest, pre-registered plan |

## Data and ethics

The data are monthly extracts of Reddit comments and submissions for
January to June 2024, limited to the 500 subreddits of the v0 list
(author, subreddit and a count per item; no text). Reddit asked in July
2026 for the raw monthly dumps to be taken down; this project uses the
extracts already held by the v0 study and publishes no data. Authors are
replaced by salted hashes before analysis, no username or text appears
in any output, and only subreddit-level aggregates are released.
Details: [docs/DATA.md](docs/DATA.md).

## Reproducing

You need Python 3.11 or 3.12 and about 6 GB of free disk.

```bash
git clone https://github.com/wafvocal/reddit-community-network.git
cd reddit-community-network
pip install -e ".[dev,data]"
pre-commit install
pytest
python scripts/download_data.py
```

If some months are no longer shared online, import them from a local
copy with `python scripts/download_data.py --from-folder <folder>`.
Every file must match `data/MANIFEST.csv`. Runtime and hardware will be
listed here with the v1.0 release.

## Repository layout

```
src/redditnet/   the package: loading, network, backbones, figures
tests/           pytest suite, run in CI on Python 3.11 and 3.12
config/          default.yaml: every threshold, path and seed
scripts/         download, reference list, schedule, style demo
data/            sources.yaml, MANIFEST.csv, reference lists
docs/            analysis plan, data guide, visual style, audits
archive/         the v0 notebooks, unchanged
```

## Plan

40 hours: four 10-hour days, each closed by an audit graded on code,
data, data processes, methods, results, figures, prose and
organization ([docs/AUDIT_RUBRIC.md](docs/AUDIT_RUBRIC.md)). Day-by-day
tasks with hours are in [docs/schedule.csv](docs/schedule.csv). Moved
to v2: Infomap, subreddit embeddings, implicit ALS, user segmentation
and an interactive explorer.

## Results so far

Every number below comes from a file in `results/`.

### Activity is concentrated

![Figure 1](figures/fig01_activity.png)

*How to read it.* Panel a counts users (vertical, log scale) with at
least a given number of comments and posts (horizontal, log scale);
a straight line would mean a power law. Panel b ranks users from least
to most active; the further the curve sags below the diagonal, the more
unequal the activity.

The most active 1% of the 13.5 million users made 35% of all actions,
and the median user made 3 (Gini 0.834, 95% CI 0.833 to 0.834). A
lognormal fits the tail better than a power law (`results/tails.csv`).

### The backbone and its communities (RQ1)

![Figure 4](figures/fig04_backbone_matrix.png)

*How to read it.* Rows and columns are the 500 subreddits, grouped by
community. A coloured cell is a pair that shares more users than the
null model predicts; darker means a larger excess. Dense squares on the
diagonal are communities.

The BiCM test keeps 28,152 of 124,750 pairs (22.6%). Leiden finds 7
communities with modularity 0.233, far above graphs with shuffled
weights (z = 21) or rewired edges (z = 167). At resolution 0.75, 19 of
20 rewired graphs fall into one community, so no z-score is reported
there. The communities are not stable by the plan's rule: each month
agrees with the pooled partition at an adjusted Rand index of 0.62 to
0.66, while two random halves of the same month agree at 0.74 to 0.92
(`results/community_stability.csv`). Months split into 9 to 12
communities, so the pooled map merges finer monthly structure.

### Which backbone predicts where users go (RQ2)

![Figure 2](figures/fig02_backbone_test.png)

*How to read it.* Each row is a way of building the network; each dot
is one month's AUC, the chance that a subreddit the user joined next
month scores above one they did not join. 0.5 is chance.

Cosine similarity without any filter predicts next-month joins best
(mean AUC 0.829), followed by the disparity filter (0.797) and
popularity alone (0.799). The two backbones that correct for size, BiCM
(0.681) and noise-corrected (0.674), score below popularity. The v0
inverted filter, the known-bad control, scores 0.430, below chance. In
AUC, every planned pair of methods differs in all four months after a
Holm correction over 1,000 bootstrap draws
(`results/backbone_test_pairs.csv`). In recall at 10, one pair does not:
disparity and cosine in April (adjusted p = 0.07). The popularity
baseline was added after the first origin month and is tested as a
separate Holm family. The disparity filter is no better than it: the
AUCs of disparity and popularity do not differ in February or April. The
gap is consistent with both corrections removing subreddit size, since
size alone reaches AUC 0.799.

### Gateways and bridges (RQ3, RQ4)

![Figure 3](figures/fig03_roles_gateways.png)

*How to read it.* Each point is a subreddit. Further right means its
links spread over more communities; higher means it is more central in
its own community. Larger points send users into more other
communities. The named subreddits are the eight largest gateways.

The registered null for gateways accounts only for subreddit size, and
under it 34% to 38% of all pairs pass, too many to single out any
subreddit. A second null that also accounts for how many subreddits each
user joins keeps 13% to 14% of pairs. The second null was added after
the first results were seen (see the plan's deviations log), so results
under it are exploratory. Subreddits that bridge communities are more
often gateways under both nulls: Spearman 0.37 (95% CI 0.29 to 0.44)
under the registered null and 0.34 (0.24 to 0.43) under the second,
between the participation coefficient and the gateway score
(`results/roles_gateways.csv`).

### What predicts a join (RQ6)

A LightGBM model of whether a user joins a candidate subreddit next
month was trained on origin months February to April (joins in March
to May). On the held-out May origin, May activity predicting June
joins, it reaches AUC 0.872. Some test users also appear in training;
the split is by time, not by user. The
same model without the structure and role features reaches 0.833; the
difference is 0.038 (95% CI 0.038 to 0.039). By SHAP share, activity
features carry 52% of the model, structure 37% and roles 11%; the
candidate's size alone carries 39% (`results/join_model_shap.csv`).
The validated backbone predicts poorly on its own (RQ2) but adds to a
model that already knows size. SHAP values describe what the model
uses; they do not show cause.

### Figure style

Every figure states its finding in the title, uses gray for context and
one accent, shows intervals where they exist and carries a source line
([docs/VISUAL_STYLE.md](docs/VISUAL_STYLE.md)).

## Limitations known in advance

- The 500 subreddits come from an undated member-count list, so smaller
  communities and later-growing ones are outside the study.
- The data have no timestamps within a month and no text, so bots are
  found by names and volume only.
- Six months is short for claims about community dynamics, and the
  January burn-in leaves four origin months for the prediction test.
- Reddit activity is not a sample of any wider population.

## Data

The Reddit data belong to their authors and to Reddit and are never
stored here. The notebooks in `archive/v0-baseline/` are the original
pair project, kept unchanged for reference.

## Citation

Cite this work with the metadata in [CITATION.cff](CITATION.cff)
(GitHub's "Cite this repository" button). Changes are listed in
[CHANGELOG.md](CHANGELOG.md).
