# Reddit Community Network

[![CI](https://github.com/wafvocal/reddit-community-network/actions/workflows/ci.yml/badge.svg)](https://github.com/wafvocal/reddit-community-network/actions/workflows/ci.yml)

Which subreddits share more users than their sizes alone would predict,
and how stable are those groups? This project maps six months of Reddit
activity (January to June 2024, 500 large subreddits) as a
user-subreddit network, extracts its statistically significant backbone,
finds communities with Leiden, segments users by how they spread their
activity, and tests whether the community structure helps recommend
subreddits a user will join next month.

**Status: rebuild in progress (v0.1).** The plan, audits and schedule
are in [`docs/`](docs/). Results will be added as each phase passes its
gate; nothing below reports findings yet.

## Research questions

1. Which groups of subreddits share significantly more users than a
   degree-preserving null model predicts, and are they stable across
   months, seeds and backbone methods?
2. Do active users fall into distinct patterns of multi-community
   participation, or is engagement a continuum?
3. Does co-membership structure improve next-month subreddit discovery
   over popularity and standard recommenders?

## From v0 to this version

This repository rebuilds a pair mini-project presented to the ACCESS
Lab. That version is kept unchanged at the tag
[`v0-baseline`](https://github.com/wafvocal/reddit-community-network/tree/v0-baseline)
and in [`archive/v0-baseline/`](archive/v0-baseline/); the original
repository is
[Accesslab_MiniProject_Alcantara-Vocal](https://github.com/wafvocal/Accesslab_MiniProject_Alcantara-Vocal).
A review of v0 found 64 method issues, 5 of them critical
([docs/audit](docs/audit/)). The main changes:

| Area | v0 | This version |
|---|---|---|
| Backbone | disparity filter with an inverted test (kept the weakest edges) | corrected filter with tests, compared with a noise-corrected backbone |
| Communities | Louvain, one seed | Leiden, 3 resolutions, 20 seeds, consensus, null model |
| Bots | `[deleted]`, AutoModerator, then the top 2% of users removed | curated bot list and manual check; top-2% removal kept as a sensitivity run |
| Recommender | random split; similarity built with test items | month-based split (Jan-Apr / May / Jun), train-only statistics, three models, bootstrap CIs |
| Segmentation | k-means, k in 3-5, run stopped at an error | k scan with gap statistic, four validity indices and bootstrap stability |
| Reproducibility | notebooks run out of order | package with tests and CI, one config file, manifest of every data file |

## Repository layout

```
src/redditnet/    package: extraction, backbones, chart theme (more per phase)
tests/            pytest suite, run in CI
config/           default.yaml: every threshold, path and seed
scripts/          download_data.py, make_schedule.py, style_demo.py
data/             sources.yaml (data files themselves are not committed)
docs/             plan schedule, data guide, visual style, audits
archive/          v0-baseline notebooks, unchanged
```

## Getting started

You need Python 3.11 or later.

```bash
git clone https://github.com/wafvocal/reddit-community-network.git
cd reddit-community-network
pip install -e ".[dev,data]"
pytest
python scripts/download_data.py
```

The data and its three possible routes are described in
[docs/DATA.md](docs/DATA.md). Raw data never enters the repository, and
usernames are replaced by salted hashes before any analysis.

## Plan

Three working days of about 10 hours (30 hours), each ending with an
audit graded on eight dimensions: code, data, data processes, methods
and statistics, results, figures, prose, and organization. A day closes
only when no dimension scores below 4. The tasks with hours are in
[docs/schedule.csv](docs/schedule.csv), the graders in
[docs/AUDIT_RUBRIC.md](docs/AUDIT_RUBRIC.md). A fuller 300-hour plan
(SDSM backbone, monthly community flows, more baselines, a journal-length
paper) is kept in `docs/archive/` for a later version.

## Figures

All figures use one house style: takeaway titles, gray context with one
accent, intervals on every estimate, direct labels and a source line.
See [docs/VISUAL_STYLE.md](docs/VISUAL_STYLE.md).
