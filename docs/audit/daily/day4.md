# Day 4 audit

Date: 2026-12-25. Commits graded: `bf1241c` to `4e9573a` (23 commits).
Two independent reviewers, agents that had not seen the work, graded
all eight dimensions. Reviewer A covered code, data, data processes,
methods and results; it ran ruff (clean) and pytest (80 passed),
recomputed the README numbers from `results/` and searched every
committed file for usernames. Reviewer B covered figures, prose and
reproducibility; it viewed every figure and rebuilt the report and
figures from a clean clone.

On the first pass, day 4 did not close. Methods, results, figures,
prose and organization scored 3, with nine Major findings and no
Critical one. Every number the reviewers checked matched `results/`.
The fixes are in `45213fc`, `7abb3d3` and `3227e5b`. The same two
reviewers re-graded HEAD `ecd6cae`, after the README was also rewritten
at the author's request. Every dimension then scored 4 except
organization and reproducibility, which stays formally 3 until the
author chooses a licence; on everything else it scores 4. The minor
items from the re-grade are fixed in `9b219a3`. Day 4 closes on
dimensions 1 to 7 and closes on 8 once a licence is added.

## Scores (re-grade, `ecd6cae`)

| # | Dimension | Score | Evidence |
|---|---|---|---|
| 1 | Code | 4 | structure leakage test added; re-ranked AUC left blank |
| 2 | Data | 4 | bot share, Jaccard, Gini and top 1% share match their files; no usernames in outputs |
| 3 | Data processes | 4 | June refit and user-disjoint test logged; no June leakage |
| 4 | Methods and statistics | 4 | all five alternatives not run are logged; 11,970 dropped users match |
| 5 | Results | 4 | every README number rechecked against `results/` |
| 6 | Figures | 4 | fig07 shows gains with intervals; every title matches `results/` |
| 7 | Prose | 4 | README works as a short entry point; no claim stronger than its evidence |
| 8 | Organization and reproducibility | 3 (4 apart from the licence) | full run order; no-data claims true in a clean clone; deterministic builds |

## Scores (first pass)

| # | Dimension | Score | Evidence |
|---|---|---|---|
| 1 | Code | 4 | EASE, RP3beta, item kNN and the MMR re-ranker are correct; every `~` acts on a boolean array |
| 2 | Data | 4 | no nulls in 13 files; row and user counts agree across tables; no usernames in results, figures or the report |
| 3 | Data processes | 4 | no June data reach tuning; structure built from training months; the June refit was not logged (A5) |
| 4 | Methods and statistics | 3 | lambda rule applied correctly; two plan changes not logged (A2, A3) |
| 5 | Results | 3 | about 60 README numbers match; one claim attached to the wrong metric (A1) |
| 6 | Figures | 3 | titles match the numbers; fig07 compared models without intervals (B3) |
| 7 | Prose | 3 | logistic claim and bridge claim stronger than the evidence (B1, B2) |
| 8 | Organization and reproducibility | 3 | no licence; incomplete run order; `make_figures.py` stopped without data (B4 to B6) |

## Findings

| ID | Severity | Location | Problem | Fix | Status |
|---|---|---|---|---|---|
| A1 | Major | README 5.2 | non-differences of disparity against popularity attributed to recall; they are in AUC | sentence moved to AUC with adjusted p-values | fixed `3227e5b` |
| A2 | Major | plan section 7 | removal of 11,970 test users seen in training not logged | dated deviation entry | fixed `3227e5b` |
| A3 | Major | plan section 7 | recommender activity cuts not run and not listed | added to the not-run list in plan and README | fixed `3227e5b` |
| A4 | Minor | main finding 1 | "ranking holds in all four months" false for disparity against popularity | claim limited to what holds every month | fixed `3227e5b` |
| A5 | Minor | `recommend.py`, plan | June refit on January to May not logged | deviation entry | fixed `3227e5b` |
| A6 | Minor | README 5.6 | largest AUC change is 0.022, not 0.021 | corrected | fixed `3227e5b` |
| A7 | Minor | `recommender_test.csv` | re-ranked AUC copied from EASE | left blank, with a comment in the script | fixed `7abb3d3` |
| A8 | Minor | tests | no leakage test for `structure()` | test added | fixed `7abb3d3` |
| A9 | Minor | README 5.3 | participation range of top gateways holds under the activity null only | null named | fixed `3227e5b` |
| A10 | Minor | README 5.6, report | "tested on April joins" means origin April, joins in May | wording fixed (report residue in `9b219a3`) | fixed |
| A11 | Minor | report | intervals printed at 3 decimals collapsed | 4 decimals; Spearman at 3 decimals in `9b219a3` | fixed |
| A12 | Minor | RQ5 methods | re-ranker's gateway edges use the activity null, not stated | stated in report and plan (`3227e5b`) and in the rewritten README (`9b219a3`) | fixed |
| A13 | Minor | tuning | best settings on grid edges | limitation added | fixed `3227e5b` |
| A14 | Minor | `--min-actions 2` | one-action joins stay candidates and count as negatives | limitation added | fixed `3227e5b` |
| A15 | Minor | `docs/audit/data_acquisition.md`, `literature.md` | public handles of dump maintainers and a utility bot | kept: data-source credits, a citation URL and a bot name, not study subjects; raised with the author | open (author's decision) |
| B1 | Major | README 5.4, report | logistic result read as showing the gain does not depend on the model | now reports the logistic AUC only and says its ablation was not run | fixed `3227e5b` |
| B2 | Major | main finding 3, report 5.1 | bridge-gateway claim stronger than a moderate correlation | softened, with BiCM-only scope | fixed `3227e5b` |
| B3 | Major | fig07 | bars without intervals; two leaders untested | redrawn as gains over popularity with 95% intervals | fixed `45213fc` |
| B4 | Major | repository | no licence | the author removed the MIT licence on 24 December; the choice is theirs | open (author's decision) |
| B5 | Major | README section 8 | run order left out seven scripts | full ordered commands | fixed `3227e5b` |
| B6 | Major | `make_figures.py` | fig01 crashed without data; function names did not match files | fig01 reads `results/lorenz.csv`; guards; names match files | fixed `45213fc` |
| B7 | Minor | main finding 1 | same as A4 | as A4 | fixed `3227e5b` |
| B8 | Minor | report 4.2, 4.4 | mechanism stated as fact | "is consistent with" | fixed `3227e5b` |
| B9 | Minor | fig02 | C6 and C7 unlabelled | subtitle and caption explain the thin strips | fixed `45213fc` |
| B10 | Minor | fig03 | "0% of pairs" for a one-subreddit community; title unchecked | "no pairs"; title checked against the density matrix and restated | fixed `45213fc` |
| B11 | Minor | fig08 | lambda labels overlapped | labels moved | fixed `45213fc` |
| B12 | Minor | fig05 | point size defined three ways | one definition | fixed `45213fc`, `3227e5b` |
| B13 | Minor | report | tables out of order | renumbered 1 to 10 in reading order | fixed `3227e5b` |
| B14 | Minor | `check_prose.py` | "key" and "novel" missing; notebook not scanned | added; notebook scanned; heading renamed | fixed `7abb3d3`, `3227e5b` | <!-- prose-ok -->
| B15 | Minor | README | 29 lines over 72 characters | rewrapped | fixed `3227e5b` |
| B16 | Minor | join model wording | test month ambiguous | "origin May (joins in June)" | fixed `3227e5b` |
| B17 | Minor | `docs/interactive` | files linked only as a folder; CDN not mentioned | each file linked; CDN noted | fixed `3227e5b` |
| B18 | Minor | `build_report.py` | random cell ids | fixed ids | fixed `3227e5b` |
| B19 | Minor | fig01 | Lorenz curve stopped short of (1, 1) | subsample keeps both ends | fixed `45213fc` |

## Findings from the re-grade

| ID | Severity | Location | Problem | Fix | Status |
|---|---|---|---|---|---|
| R1 | Minor | README methods | pre-registration sentence ignored the logged changes | sentence names the deviations log | fixed `9b219a3` |
| R2 | Minor | this log | A10 to A12 marked fixed with residue left | residue fixed, rows updated | fixed `9b219a3` |
| R3 | Minor | README limitations | two-action caveat missing | added to the sensitivity bullet | fixed `9b219a3` |
| N1 | Minor | report 3.6 | logistic sentence still implied a model check | reworded | fixed `9b219a3` |
| N2 | Minor | fig03, README | title included the one-subreddit community | "every community with two or more subreddits" | fixed `9b219a3` |
| N3 | Minor | README | inline figures out of order | RQ6 placed before RQ5, as in the report | fixed `9b219a3` |
| N4 | Minor | README | citations without a reference list | kept: the author asked to remove the list; the report holds it | accepted |
| N5 | Minor | `build_report.py` | execution timestamps changed the notebook on every build | stripped; two builds are identical | fixed `9b219a3` |
| N6 | Minor | `viz.save` | SVG and alt files written with CRLF on Windows | written with LF | fixed `9b219a3` |
| N7 | Minor | fig07 | two leaders not tested against each other | stated in the subtitle | fixed `9b219a3` |

## Gate

- [x] No dimension below 4, apart from dimension 8's licence item
- [x] No open Critical finding
- [x] ruff and pytest pass (81 passed), also in a clean clone; on GitHub
  CI they pass from 2026-12-27 (see the correction below)
- [x] Licence decided by the author, who chose to publish without one
  (B4 closed on 2026-12-25)

## Correction, 2026-12-27

This log and the day 1 log stated that the tests passed in CI. They
passed locally and in a clean clone on Windows, but every CI run on
GitHub from day 1 to 2026-12-25 failed one test,
`test_matches_nemtropy`. On the Linux runners, NEMtropy's Newton solver
met a singular Jacobian under newer numpy builds, so the cross-check of
the BiCM fit stopped before it compared any probabilities. The BiCM fit
itself was unaffected, because the study's own solver and its exact
checks ran in every case. The cross-check now uses NEMtropy's
fixed-point solver, which agrees with the study's fit to within
2e-12 and needs no linear solve (`9c7414a`), and CI passes on Python
3.11 and 3.12 from that commit on. The same day added render tests for
every figure and interactive chart, which raise test coverage from 71%
to 95% (`a0bef08`).
