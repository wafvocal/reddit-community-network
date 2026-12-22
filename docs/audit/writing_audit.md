# Writing audit (academic-humanizer pass, audit mode)

Scope: the only prose in the repository. It covers 5 markdown cells (about 450 words), plus code comments. The repo has no report, abstract or paper. No numbers or citations were changed below.

## Overall
- **There is no manuscript.** Research question, related work, methods, results, discussion and limitations do not exist as text. Writing them is most of the job (see plan, Phase 5).
- **Code comments are not in a professional register.** They are mixed Taglish and slang ("lord", "yas koriq", "we'r j gna use the agg'd 6-mos", "AGGREGATION YOU HEAR ME?"). They also carry stale facts, such as "user_total_interactions >= 20 … >= 2" while the code uses 30 and 3. Rewrite them in English and keep them factual. Each comment should say *why*, not *what*.
- **The authority is a blog.** The cleaning pipeline rests on a blog post (Jakobsen 2022). The Kaggle and blog links justify K = 3–5. Reviewers will not accept these as methodological sources. Replace them with peer-reviewed methods papers (see literature.md).

## Cell-by-cell findings

| Cell | Problem | Type | Fix |
|---|---|---|---|
| 04·7 | Lists 5 cleaning steps "according to Jakobsen (2022)". Two of them, "filter self-referential interactions" and "merge interactions between subreddit pairs", are never implemented as stated. "Remove single-interaction pairs" is commented out. | Claim ≠ code (Correct, Complete) | List only the steps actually run, each with its parameter and the reason for it |
| 04·7 | "significant noise … specifically because of 'bot users'" has no number. The bot filter removes only `[deleted]`/`AutoModerator`. | Unbacked claim (Concrete) | Quantify: how many known bot accounts remain, and what share of interactions they make |
| 04·16 | "To mitigate this bias … we remove users whose interaction counts fall within the top 2%." Inequality in activity is not evidence of bots, and removing them changes the population studied. | Verb stronger than evidence; logic gap | Present it as a sensitivity choice: "We report results with and without the top 2% (Section X)" |
| 04·16 vs 04·39 comment | Text says the top 2% give **47%** of interactions. The comment says "2% of users contributed **14.43%** of the total interactions". 14.43% is the share of *rows*. | Internal contradiction (Correct) | Use one number and say what it measures (interactions vs user–subreddit pairs) |
| 04·18 | Mostly repeats 04·16 word for word ("top 2% … 47% … remove users within the top 2%"). | Redundancy (Concise) | Merge into one paragraph: Gini → share → decision → pointer to the sensitivity analysis |
| 04·18 | "extreme inequality" with no reference point | Vague magnitude (Concrete) | Compare with published participation-inequality figures (e.g., 90-9-1 literature) |
| 04·33 | "a pattern pervasive in online participation data" has no citation | Unsourced generalisation | Cite, or delete |
| 04·33 | The text says inactive users are those "below the first mean". The custom HTB function then prints a threshold of **123**, which is silently ignored, and the mapclassify value of 10.78 is used instead. HTB also runs *after* the tail was cut at 185. | Method text ≠ code; hidden decision | State which threshold is used and why. Show sensitivity at 5, 11, 30 |
| 04·33 | Heavy bolding (8 bold phrases in 4 paragraphs); "renders a **data-driven threshold**" | AI tell: emphasis by formatting | Remove the bold; let the topic sentence carry the point |
| 04·73 printed text | "Score > 0.3 = Excellent 'Tribe' structure", "Range 0.03–0.08 = High-Signal 'Backbone' Map". These are invented rules of thumb. The reported modularity is 0.2502, below the notebook's own bar, and the text does not say so. | Fabricated benchmark; cherry-picking risk | Delete. Judge modularity against a null (configuration-model or rewired graphs) |
| 03·13 | "Removing the top 2% … slightly reduced precision but increased recall. This suggests that extremely active accounts contributed strong but potentially noisy co-occurrence signals." | Causal story from one split with no CI, comparing *different user populations*; the evaluation also leaks test data | Report means with 95% bootstrap CIs on the same test users. Make no causal claim |
| 03·13 | "Before Cleaning" numbers in the table come from no cell that can be run | Unreproducible number | Regenerate from code, or drop |
| 04·73 | "Gatekeepers", "Tribe", "leaders" | Metaphor standing in for a measure (Clear) | Use "bridging nodes (top betweenness)" and "community". Define each term once |

## 7Cs scorecard (current prose)
| C | Score | Main reason |
|---|---|---|
| Clear | 2/5 | Metaphors ("tribes", "gatekeepers"); undefined terms ("interaction") |
| Concise | 2/5 | 04·16 and 04·18 duplicate each other; dead code cells |
| Concrete | 2/5 | "significant noise", "extreme inequality" with no comparison |
| Correct | 1/5 | 47% vs 14.43%; HTB 123 vs 11; inverted disparity filter; text ≠ code |
| Coherent | 2/5 | No link from finding → decision → consequence; paragraphs do not refer to each other |
| Complete | 1/5 | No RQ, no limitations, no ethics, no related work |
| Courteous/Considerate | 3/5 | Neutral in the markdown, informal in comments. Real usernames are printed in outputs (privacy) |

## Paragraph-structure check (04·16 + 04·18)
A research paragraph should run: **topic sentence (claim) → evidence (number + source) → analysis (what it implies) → decision/limitation → link to the next paragraph.**
The current text has claim and evidence, skips analysis, makes a decision the evidence does not support, and has no link forward.

### Example revision (same numbers, no new claims)
> User activity is highly concentrated. Across the six months, the Gini coefficient of per-user interactions is 0.83, and the most active 2% of users (more than 185 interactions) account for 47% of all interactions (Fig. X). High activity alone does not show automation: 185 interactions over six months is about one a day. We therefore handle this group in two ways. First, we remove accounts on a curated bot list (Section 3.2). Second, we treat removal of the top 2% as a sensitivity condition, not a cleaning step, and report every downstream result with and without it (Section 5.4).

Change log: merged the duplicate cells 16 and 18 and dropped the causal "to mitigate this bias". Added the analysis step and the forward links. Removed the bold. Every number (0.83, 2%, 185, 47%) is unchanged.
