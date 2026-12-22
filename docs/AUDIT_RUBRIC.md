# Daily audits and graders

Each of the three days ends with a 1.5-hour audit. Work is graded on
eight dimensions by named skills and agents (Claude Code), each
working from the day's diff and outputs, not from the author's summary.
A day closes only when no dimension scores below 4 and no Critical
finding is open. Findings go in `docs/audit/daily/dayN.md` (copy
[TEMPLATE.md](audit/daily/TEMPLATE.md)); Critical and Major ones are
fixed first thing the next day.

## Scale

| Score | Meaning |
|---|---|
| 5 | A demanding reviewer would accept it as is |
| 4 | Minor issues only; fix before release |
| 3 | At least one Major issue; fix before the next phase |
| 2 | A Critical issue, or results that may be wrong |
| 1 | Not done, or unusable |

Severity: **Critical** = a result is or may be wrong; **Major** = a
reviewer would reject or ask for a redo; **Minor** = clarity, style.

## Dimensions and graders

| # | Dimension | What is checked | Grader (skill or agent) |
|---|---|---|---|
| 1 | Code | correctness bugs, tests cover each new function, ruff and pytest pass, no notebook logic that belongs in the package | `code-review` skill (medium) on the day's diff, then `simplify` |
| 2 | Data | row counts match MANIFEST.csv, nulls, duplicates, month coverage, bot share, no raw usernames in any output | `data-quality-auditor` skill; `exploratory-data-analysis` skill on the interim tables |
| 3 | Data processes | each filter justified and logged (rows in, rows out), thresholds from config, no step depends on a held-out month | `data-scientist` **agent** as independent grader, prompted with this rubric and the audit of v0 |
| 4 | Methods and statistics | backbone and Leiden settings, null models, k selection, CIs, paired tests, multiplicity | `statistical-analysis` and `scientific-critical-thinking` skills |
| 5 | Results | every claim traceable to a file in `results/`, effect sizes with intervals, sensitivity run agrees or the difference is reported | `data-storytelling` skill (claims vs numbers); `data-scientist` skill (baseline and leakage checks) |
| 6 | Figures | house style rules, palette validator, anti-pattern list, takeaway titles match the numbers | `dataviz` skill (validator and anti-patterns) |
| 7 | Prose | claim-evidence match, 7Cs, paragraph structure, no AI tells, no em-dashes | `academic-humanizer` skill (report), `humanizer` skill (README) |
| 8 | Organization and reproducibility | repo layout, README sections, config, seeds, clean-clone rerun, REFORMS items that apply | `peer-review` skill, plus a `general-purpose` **agent** as a second, independent reviewer on day 3 |

## What each day's audit covers

| Day | Dimensions graded | Extra check |
|---|---|---|
| 1 | 1, 2, 3, 4, 6 | the backbone keeps strong edges (unit test); Leiden modularity beats the null |
| 2 | 1, 3, 4, 5, 6 | leakage test: no June interaction reaches training statistics; recommenders beat popularity or the report says so |
| 3 | all eight | two independent reviews; every number in the report traced to `results/`; rerun from a clean clone |

## Prompt for an agent grader

> You are grading day N of the Reddit community-network rebuild.
> Read docs/AUDIT_RUBRIC.md, docs/audit/methods_audit.md and the diff
> `git diff <start-of-day>..HEAD`. Score dimensions [list] from 1 to 5
> with one line of evidence each (file and line, or result file and
> value). List findings as ID, severity, location, problem, fix. Do not
> change any file. Mark each finding CONFIRMED (you checked it) or
> PLAUSIBLE.
