# Report rubric

The final report and README are graded against the technical-report
rubric from the Big Data and Cloud Computing course, adapted to this
project. Each component scores 3, 6, 8 or 10. A component takes the
lowest level that all of its parts satisfy. The daily audits in
`AUDIT_RUBRIC.md` still apply; this file adds the report-level checks.

## Components kept

| Rubric component | What "Excellent" means here |
|---|---|
| Title | One line that names the network, the data and the prediction task. |
| Abstract | Context, problem, method, results and recommendation, each with its number. |
| Problem statement | One sentence or question in the introduction. |
| Motivation | Who gains from the answer: researchers and community managers. |
| Data source | For each dataset: what it holds and how the source collected it. |
| Methodology overview | A pipeline diagram plus a paragraph specific to this problem. |
| Methodology details | Enough detail in the main text for a peer to reproduce the results. |
| Results and discussion (x2) | Every insight backed by a figure, table or file in `results/`. |
| Conclusion (x2) | The answer to the problem stated plainly and accurately. |
| Recommendations (x2) | Limitations and future work, each explained. |
| References | APA in-text citations and a complete reference list. |
| Organization | Logical sections and headers; one point per paragraph. |
| Presentation aesthetics | Charts in the house style that support the text. |
| Figures, tables, equations | Every element labelled, captioned and cited in the text. |
| Mechanics | No grammar or spelling errors; plain, readable prose. |
| Data exploration | Simple, relevant statistics for every raw dataset. |
| Correctness of methodology (x3) | The method answers the stated problem completely. |
| Execution of methodology (x3) | Every step runs and is reported. |
| Data filtering (x3) | Each filter justified, with rows kept and dropped, in counts and shares. |
| Handling of null values (x3) | Nulls investigated before they are dropped or imputed. |
| Choice of method (x3) | Each method justified against an alternative. |
| Hyperparameter tuning | Values stated and chosen by a data-driven procedure. |
| Accuracy and mastery | No errors of fact or concept. |
| Design constraints | Memory, runtime and privacy limits stated with the choice they forced. |
| Answer to the problem | The answer follows completely and conclusively from the results. |
| Significance and impact | Actionable findings beyond this dataset. |
| PEP 8 | ruff passes; 79-character lines. |
| Documentation | Every function has a docstring; comments explain why, not what. |
| Nomenclature and readability | Names are consistent and say what they hold. |
| Dataset, format, executability, anonymity | No raw data or usernames in the repo; the pipeline runs end to end. |

## Components changed or dropped

- The rubric's *integration of learnings* asks for lessons from the
  course lectures. Because this project is not tied to one course, the
  component is read as "uses methods from the literature and goes
  beyond them", and the report cites the source of each method.
- The *big data lessons* apply only in part. The project handles 276
  million actions on one laptop, so the report states the memory and
  runtime limits and how chunked, per-month processing met them; cloud
  and cluster tools are not used, and the report does not claim them.
- The component on *FIM or collaborative filtering as the main
  solution* is dropped, because the main solution is a network backbone
  and a join-prediction model, with the recommender as one part of it.
- The requirement that the *main notebook runs top to bottom* is
  replaced by "the scripts in `scripts/` run in order from a clean
  checkout", as the README documents.

## Vocabulary

Prose must not use vague, informal or inflated words. The check in
`scripts/check_prose.py` fails on these unless they carry a technical
meaning that the sentence defines:

robust, significant (without a test), various, numerous, a lot,
lots of, huge, massive, very, really, basically, pretty (as in "pretty
good"), stuff, things, interesting, novel (more than once), crucial,
pivotal, key (as an adjective), leverage, delve, showcase, underscore,
seamless, comprehensive, extensive, cutting-edge, state-of-the-art.

Replace each with the number, the test or the specific claim.

## Chart guides

Each figure in the report and README has three parts:

1. A caption that says what is plotted, the unit and the sample.
2. A "how to read it" line: what the axes, colours and marks mean.
3. The finding, in one or two sentences, with its number.
