# Day 1 audit

Date: 2026-12-23. Commits graded: `86f575b` to `e623bfc`.

Day 1 does not close, because data processes scores 3, below the bar
of 4: the bot rule for names ending in "bot" is imprecise and no
sensitivity run tests it yet. Code and the manifest handling were
fixed during the audit; the open findings are fixed first on day 2.

All six open findings were fixed on 2026-12-24, and day 1 closes.
Putting the 1,691 accounts flagged by the name rule back in changes the
pooled backbone from 28,152 to 28,234 edges; 28,122 edges are in both,
a Jaccard similarity of 0.995 (`results/bot_sensitivity.csv`). The rule
therefore does not drive the backbone, and data processes rises to 4.

## Scores

| # | Dimension | Score | Evidence | Grader |
|---|---|---|---|---|
| 1 | Code | 4 | 45 tests pass; three review findings fixed in `f3a0c36` and `3e58b0a` | code-review |
| 2 | Data | 4 | months within 8% of the median (`results/month_counts.csv`); flow and bot counts add up; first flow row has no user count | data-scientist agent |
| 3 | Data processes | 3, then 4 | bot-word rule precision 29% by account (95% CI 16% to 45%) in `results/bot_precision.csv`; no run keeps those accounts. Raised to 4 after the sensitivity run (Jaccard 0.995) | data-scientist agent |
| 4 | Methods and statistics | 4 | degree error 5e-13; NEMtropy agrees to 9e-14; 3 of 200 decisions near the cut-off change with exact p-values | data-scientist agent, statistical-analysis |
| 6 | Figures | 4 | figure 1 uses the house palette and a takeaway title; caption wording on the tail needs the truncated power law too | dataviz |

## Findings

| ID | Severity | Location | Problem | Fix | Status |
|---|---|---|---|---|---|
| A1 | Major | `src/redditnet/load.py` | No hash-collision check after the per-month rework | raise on a collision in `hash_month` | fixed `f3a0c36` |
| A2 | Major | `scripts/download_data.py` | Failing files stayed in place and entered the manifest | rename to `*.failed.parquet`, skip the row | fixed `3e58b0a` |
| A3 | Major | `scripts/download_data.py` | A one-month run rewrote the whole manifest | keep other months' rows | fixed `3e58b0a` |
| A4 | Major | `results/bot_audit.csv` | The plan asks for the bot check's precision; it was not reported | precision with Wilson intervals | fixed `e623bfc` |
| A5 | Major | bot rules | The bot-word rule removes accounts that look human (10 of 35 sampled) | add a sensitivity run that keeps them | fixed in `scripts/sensitivity_bots.py` |
| A6 | Minor | `results/flow.csv` | No user count before bot removal | fill it | fixed: 13,515,748 users before removal |
| A7 | Minor | `scripts/rebuild_month.py` | The author filter is not logged with rows in and out | log both counts | fixed in `17b535b` |
| A8 | Minor | `scripts/make_figures.py` | Caption names only the lognormal; the truncated power law is also favoured, and its p-value prints as 0 | reword; report p below 1e-300 | fixed in `17b535b` |
| A9 | Minor | `scripts/build_backbone.py` | The exact check truncates each binomial at 14 standard deviations | call it near-exact in the report | fixed in `17b535b` |
| A10 | Minor | `src/redditnet/bicm.py` | The fit gives no warning if it stops before converging, and the fallback to the normal tail is not counted | warn, and count fallbacks | fixed in `d55d28f` |

## Gate

- [x] No dimension below 4 (data processes raised to 4 on 2026-12-24)
- [x] No open Critical finding
- [x] ruff and pytest pass locally; CI on GitHub failed on one test
  from this day until 2026-12-27 (see the correction in `day4.md`)
