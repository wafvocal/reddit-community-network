# Changelog

All notable changes to this project are listed here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and versions
follow [Semantic Versioning](https://semver.org/).

## [1.0.0] - 2026-12-27

### Added
- Package `redditnet` in a `src/` layout, with tests and CI on Python
  3.11 and 3.12 (lint, format, coverage).
- One configuration file for every threshold, path and seed.
- Corrected disparity filter with tests that guard against the v0 bug.
- Streaming extractor for monthly `.zst` dumps that counts every
  dropped line.
- Download and local-import script for the twelve monthly files, with
  size checks and a SHA-256 manifest (`data/MANIFEST.csv`).
- Clean reference list of the 500 v0 subreddits.
- House chart theme with a colour order checked for colour-blind
  readers, a style guide and demo figures.
- Audits of v0 (methods, literature, standards, writing, data access,
  figures), a day-by-day plan and a daily audit rubric.
- Integration review of the v1 additions, a novelty and value review
  and a repository-standards review.
- Pre-registered analysis plan, tagged `analysis-plan-v1`.
- Design for the BiCM-validated backbone, node roles, monthly networks,
  a time-split test of five backbone methods on next-month joins,
  null-model-validated gateway subreddits, RP3beta and a gateway-aware
  re-ranking; analysis plan amended and tagged `analysis-plan-v2`.
- Design for an interpretable join-prediction model (LightGBM with a
  structure ablation and SHAP); plan tagged `analysis-plan-v3`.
- CITATION.cff and this changelog.
- Interaction pipeline: monthly aggregation, salted 64-bit author
  hashes, bot rules with a hand-checked precision table, and a
  sensitivity run that keeps name-flagged accounts (backbone Jaccard
  0.995).
- Grouped BiCM fit with near-exact and NEMtropy checks, convergence
  warnings and a count of normal-tail fallbacks.
- Activity tail and inequality analysis (figure 1).
- Five backbones (BiCM, noise-corrected, disparity, cosine, v0
  inverted) built as weight matrices of the same shape.
- Leiden consensus communities with shuffled and rewired null models,
  participation coefficient, within-community z and a month-by-month
  stability test against split halves.
- Rolling-origin test of the backbones on next-month joins, with a
  popularity baseline, paired bootstrap intervals and Holm correction.
- Gateway test under the registered size null and an activity null,
  and the correlation between bridging role and gateway score.
- Join-prediction model (LightGBM) with a structure ablation, a
  logistic check and SHAP values.
- Figures 2 to 4, a report rubric and a pre-commit check for vague
  words in prose.
- Daily audit logs for days 1 to 3.
- Registered sensitivity analyses: comments only, top 2% of users
  removed, false discovery rate 0.01, unweighted edges, roles across
  backbones, the exact hypergeometric gateway test, NDCG@10 and a
  two-action join rule for the backbone test, and the join model on
  April joins and on 100,000 users.
- Ten-split stability test of the monthly communities.
- Null counts for every source file.
- Recommenders (popularity, item kNN, EASE, RP3beta) with
  gateway-aware MMR re-ranking, tuned on May and tested once on June,
  with leakage tests.
- Three interactive Plotly companions in `docs/interactive/`.
- Technical report notebook (`main.ipynb`), built and executed from
  `results/` by `scripts/build_report.py`, with a methodology overview,
  a single-question problem statement, filtering proportions and a
  discussion of limitations and future work.
- Pipeline diagram (Figure 1) of the shared steps and the analyses.
- Render tests for every figure and interactive chart; test coverage
  rose from 71% to 95%.
- Prose checks for label run-ins and short paragraph openers.
- File sizes in the null-count table, so the report can state the size
  of the raw input.

### Changed
- Code follows PEP 8 at 79 characters, with numpy-style docstrings
  wrapped at 72; ruff and pre-commit enforce it.
- The package moved to a `src/` layout.
- The README is a concise entry point with a research title, a
  findings table, four inline figures and the full run order; the
  reference list moved to the report.
- All prose is continuous, with positive statements and no label
  run-ins, and every paragraph opens with a full statement.
- Charts use a white Datawrapper-style theme with a blue, orange and
  teal palette; titles state findings, subtitles explain how to read
  the chart, and figures are numbered 1 to 9.
- Figure 5 shows each backbone's AUC gap to popularity as diverging
  bars, in place of raw AUC per method.
- Communities are labelled C1 to C7 by their largest subreddits.
- The author removed the MIT licence (24 December 2026) and chose to
  publish without one.
- The style demos and planning schedules moved to `docs/archive/`.
- Long runs process one origin month per process to stay within memory.
- The schedule is 40 hours over four days. Infomap, embeddings,
  implicit ALS, user segmentation and the explorer moved to v2.

### Fixed
- CI failed one test on GitHub from day 1: NEMtropy's Newton solver
  met a singular Jacobian on Linux. The cross-check now uses the
  fixed-point solver, and CI passes on Python 3.11 and 3.12.
- Recommender lists could include subreddits a user had already used,
  because an integer matrix was negated bitwise; training matrices are
  now boolean, and a test guards the case.
- Figure and notebook builds are deterministic, without timestamps or
  random SVG ids.
- Participation coefficient of nodes with no edges was 1; it is now 0.
- The join model's test set no longer includes users seen in training.
- Join-model features no longer build a 15 GB dense matrix; they are
  computed in chunks.
- Null-model z-scores are left out when a null run collapses to one
  community.
- The v0 May comments file stopped at 2024-05-25 02:20 UTC (78% of the
  month). May is rebuilt from the raw dump by
  `scripts/rebuild_month.py`; the truncated file is kept for reference.
- The disparity filter used 1 - (1 - p)^(k - 1) as its p-value and so
  kept the weakest edges (v0, notebook 04).

## [v0-baseline]

The pair mini-project as presented to the ACCESS Lab, imported
unchanged from the original repository at commit e23a9c8.

[Unreleased]: https://github.com/wafvocal/reddit-community-network/compare/v0-baseline...HEAD
[v0-baseline]: https://github.com/wafvocal/reddit-community-network/tree/v0-baseline
