# Days 2 and 3 audit

Date: 2026-12-24. Commits graded: `33ddca1` to `17af598`. Grader: an
independent data-scientist agent that had not seen the work; it ran
pytest (69 passed) and ruff (clean) and checked every README number
against `results/`.

On the first pass, days 2 and 3 did not close: methods, results and
prose scored 3. After the fixes in `cb1f27b`, the same grader re-scored
every dimension at 4 and days 2 and 3 close. Methods reached 4 because
the registered decision rules are unchanged and applied as written,
and the two analyses added after first results were seen (the activity
null and the popularity baseline) are reported as exploratory next to
the registered results.

## Scores

| # | Dimension | Score | Evidence |
|---|---|---|---|
| 1 | Code | 4 | modules documented and tested; the plan's leakage tests were missing (B4) |
| 2 | Data processes | 4 | every origin uses months up to t only; no leakage found |
| 3 | Methods and statistics | 3, then 4 | Holm, the gateway test and AUC under negative sampling are correct; two analyses were added after results were seen |
| 4 | Results | 3, then 4 | numbers match the CSVs; two claims went beyond them (B1, B2) |
| 5 | Figures | 4 | figures 2 to 4 have alt text, a reading guide and a source line |
| 6 | Prose | 3, then 4 | plain, but with two inaccurate phrasings and one broken wrap |
| 7 | Organization | 4 | deviations dated before the results they affect; one commit per step |

## Findings

| ID | Severity | Where | Problem | Status |
|---|---|---|---|---|
| B1 | Major | README, RQ6 | "held-out users": test users can also be training users | fixed: the split is described as by time |
| B2 | Major | README, RQ2 | "every pair differs" holds for AUC only; disparity equals popularity in two months | fixed: the exceptions are stated |
| B3 | Major | README, RQ3 and RQ4 | only the post-hoc null was reported | fixed: both nulls reported, the second marked exploratory |
| B4 | Major | tests | no test of the plan's leakage guards | fixed for the rolling origin (`test_later_months_never_reach_history_or_current`); the recommender guard is due with RQ5 |
| B5 | Minor | README | RQ5 not marked as pending | fixed |
| B6 | Minor | README, RQ2 | an untested mechanism stated as fact | fixed: "consistent with" and the popularity AUC as evidence |
| B7 | Minor | README, RQ1 | the collapsed null at resolution 0.75 not disclosed | fixed |
| B8 | Minor | README, RQ6 | training months ambiguous | fixed: origins and target months named |
| B9 | Minor | README | bootstrap draws not stated | fixed: 1,000 draws |
| B10 | Minor | pytest | 466 warnings | fixed: 461 came from powerlaw and 4 from NEMtropy, both filtered in `pyproject.toml`; `tails.py` now reads `standard_err`; 1 warning left |
| N1 | Minor | README, RQ2 | the popularity baseline not marked as added after first results | fixed |
| N2 | Minor | README | lines past 72 columns | fixed: prose rewrapped |
| N3 | Minor | README, RQ2 | "their AUCs" did not name the pair | fixed: disparity and popularity |

## Gate

- [x] No dimension below 4 (after the re-grade)
- [x] No open Critical finding
- [x] ruff and pytest pass
