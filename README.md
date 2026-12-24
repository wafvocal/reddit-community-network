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
computed. Results, figures and the report are added as each day's audit
passes; nothing below reports findings yet.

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
judges them by what they predict. Two parts are new on Reddit, as far
as the literature search found ([docs/audit/novelty_value.md](docs/audit/novelty_value.md)):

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

## Figures

Every figure states its finding in the title, uses gray for context and
one accent, shows intervals and carries a source line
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
