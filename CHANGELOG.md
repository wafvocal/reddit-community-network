# Changelog

All notable changes to this project are listed here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and versions
follow [Semantic Versioning](https://semver.org/).

## [Unreleased]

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
- Design for the BiCM-validated backbone, Infomap, node roles, monthly
  networks, embeddings with topical axes, RP3beta, implicit ALS,
  community-aware re-ranking and an interactive explorer.
- CITATION.cff and this changelog.

### Changed
- Code follows PEP 8 at 79 characters, with numpy-style docstrings
  wrapped at 72; ruff and pre-commit enforce it.
- The package moved to a `src/` layout.
- The README now covers value, novelty, questions, approach, data and
  ethics, reproduction and known limitations.
- The schedule is 55 hours over five days and a half-day.

### Fixed
- The disparity filter used 1 - (1 - p)^(k - 1) as its p-value and so
  kept the weakest edges (v0, notebook 04).

## [v0-baseline]

The pair mini-project as presented to the ACCESS Lab, imported
unchanged from the original repository at commit e23a9c8.

[Unreleased]: https://github.com/wafvocal/reddit-community-network/compare/v0-baseline...HEAD
[v0-baseline]: https://github.com/wafvocal/reddit-community-network/tree/v0-baseline
