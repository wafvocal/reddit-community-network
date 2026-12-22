# Reddit Community Network

[![CI](https://github.com/wafvocal/reddit-community-network/actions/workflows/ci.yml/badge.svg)](https://github.com/wafvocal/reddit-community-network/actions/workflows/ci.yml)
![Python 3.11 | 3.12](https://img.shields.io/badge/python-3.11%20%7C%203.12-1b64be)

Which subreddits share more users than their sizes alone would predict,
how stable are those groups, and do they help predict which community a
user joins next? This project maps six months of Reddit activity
(January to June 2024, the 500 largest subreddits, about 13 million
users) as a statistically validated network.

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

Each method here exists in the literature; the contribution is their
combination on current data. It is a replication and extension of
Olson & Neal (2015) and Waller & Anderson (2021) with three additions:

1. a BiCM-validated backbone of the 2024 subreddit network, with its
   conclusions tested against two other backbones, a second community
   algorithm and six monthly networks;
2. node roles (participation coefficient and within-community degree)
   for subreddits, which the literature search did not find applied to
   Reddit before;
3. a link from structure to behaviour: a time-split test of whether the
   structure predicts next-month subreddit adoption, and what
   community-aware re-ranking trades between accuracy and discovery.

The novelty review is in [docs/audit/novelty_value.md](docs/audit/novelty_value.md).

## Research questions

1. **Structure.** Which groups of subreddits share significantly more
   users than a degree-preserving null model predicts?
2. **Robustness.** Do the groups hold across seeds and resolution, a
   second algorithm, other backbones and the six months?
3. **Roles.** Which subreddits bridge communities?
4. **Users.** Do users fall into distinct participation types, or is
   participation a continuum?
5. **Discovery.** Does the structure help predict new subreddits a user
   joins in June, and at what cost in accuracy does re-ranking favour
   other communities?
6. **Two lenses.** How far do the network and subreddit embeddings of
   the same data agree?

## Approach

1. **Data.** Twelve monthly files of comments and submissions, checked
   against a SHA-256 manifest; authors replaced by salted hashes; bots
   removed by a named list and rules checked by hand.
2. **Backbone.** A binary user-subreddit matrix is projected onto
   subreddits, and each pair's shared users is tested against the
   bipartite configuration model (BiCM) with a Benjamini-Hochberg false
   discovery rate of 5%. Noise-corrected and disparity backbones are
   sensitivity checks.
3. **Communities and roles.** Leiden consensus over 20 seeds, compared
   with a configuration-model null and with Infomap; participation
   coefficient and within-community degree for each subreddit; the same
   pipeline on each month.
4. **Users.** Participation features, k chosen by the gap statistic
   and bootstrap stability.
5. **Recommenders.** Train January to April, tune on May, test on June:
   popularity, item kNN, EASE, RP3beta and implicit ALS, each with
   bootstrap intervals and Holm-corrected paired tests, plus a
   community-aware re-ranking for discovery.
6. **Embeddings.** PPMI and truncated SVD of the same data, compared
   with the network against a permutation null, with topical axes.

Every primary choice and decision rule is in
[docs/ANALYSIS_PLAN.md](docs/ANALYSIS_PLAN.md).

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
| Communities | Louvain, one seed | Leiden consensus, null model, Infomap, six months |
| Bridges | betweenness on the inverted backbone | participation coefficient and within-community degree |
| Bots | `[deleted]`, AutoModerator, then the top 2% of users removed | named list and rules, checked by hand; top 2% kept as a sensitivity run |
| Recommender | random split; similarity built with test items | time split, training-only statistics, five models, CIs, discovery re-ranking |
| Segmentation | k-means, k from 3 to 5, run stopped at an error | gap statistic and bootstrap stability |
| Reproducibility | notebooks run out of order | package, tests, CI, one config, data manifest, pre-registered plan |

## Data and ethics

The data are monthly extracts of Reddit comments and submissions for
January to June 2024, limited to the 500 subreddits of the v0 list
(author, subreddit and a count per item; no text). Reddit asked in July
2026 for the raw monthly dumps to be taken down; this project uses the
extracts already held by the v0 study and publishes no data. Authors are
replaced by salted hashes before analysis, no username or text appears
in any output, and only subreddit-level aggregates are released.
Semantic axes are topical only; no demographic or partisan axes are
built. Details: [docs/DATA.md](docs/DATA.md).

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

55 hours: five 10-hour days and a half-day buffer, each working day
closed by an audit graded on code, data, data processes, methods,
results, figures, prose and organization
([docs/AUDIT_RUBRIC.md](docs/AUDIT_RUBRIC.md)). Day-by-day tasks with
hours are in [docs/schedule.csv](docs/schedule.csv).

## Figures

Every figure states its finding in the title, uses gray for context and
one accent, shows intervals and carries a source line
([docs/VISUAL_STYLE.md](docs/VISUAL_STYLE.md)).

## Limitations known in advance

- The 500 subreddits come from an undated member-count list, so smaller
  communities and later-growing ones are outside the study.
- The data have no timestamps within a month and no text, so bots are
  found by names and volume only.
- Six months is short for claims about community dynamics.
- Reddit activity is not a sample of any wider population.

## Citation

Cite this work with the metadata in [CITATION.cff](CITATION.cff)
(GitHub's "Cite this repository" button). Changes are listed in
[CHANGELOG.md](CHANGELOG.md).
