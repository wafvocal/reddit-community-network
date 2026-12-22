# Methods Audit: Reddit Jan–Jun 2024 co-participation project

Reviewer stance: network science + recommender systems + statistics. This review covers methods only. Every finding cites a notebook and cell (cell numbers follow `audit/notebooks_dump.md`).

Evidence labels:
- **CONFIRMED**: checked by arithmetic on the notebook's own printed outputs, by library semantics, or by a small toy computation (scripts in the session scratchpad, `toy/t1.py`–`t5.py`). The real data were not available, so a toy result confirms the mechanism and the direction of an effect. It does not give the magnitude on the real data.
- **PLAUSIBLE**: likely given the evidence, but it needs the data or a rerun to confirm.

Severity:
- **Critical**: invalidates a headline result.
- **Major**: a result cannot be trusted or reproduced as reported, or a reviewer would reject it.
- **Minor**: hygiene, clarity or efficiency.

---

## 0. Summary

| Severity | Count |
|---|---|
| Critical | 5 (P1, C4, R1, R2, N1) |
| Major | 36 |
| Minor | 23 |
| **Total** | **64** |

Top issues, in order of impact:
1. **N1** The disparity filter is inverted, so the backbone keeps the weakest ~5% of edges. Every community, modularity, betweenness and "tribe" result is computed on noise.
2. **R1/R2** The recommender evaluation leaks test data and uses a handicapped popularity baseline. In a toy run, a fair popularity baseline *beats* item-item.
3. **R5/R6** The "before/after cleaning" recsys table compares two different user populations, and the "after" run used a stale `clean_df_all` (39.98M rows, whereas 04 now writes 22.88M).
4. **P1** The top-2% users (266,711 users with more than 185 interactions in 6 months, about 47% of all interactions) are deleted as "bots/hyperactive" with no bot evidence.
5. **C4** The clustering profile cell crashed and the save cell never ran, so the segmentation has no reported result.
6. **N4/N5** Louvain was run with one seed, no null model, and invented thresholds ("Q > 0.3 excellent", "density 0.03–0.08 high-signal"). A random graph with the same n and m gives Q ≈ 0.14.
7. **D4** The population is the top 500 subreddits by *member count* in an undated list, and all user-level quantities are computed on activity truncated to those 500.
8. **P3** Head/tail breaks is misapplied (to a truncated distribution, with the wrong stopping-rule output). It removes 79% of the remaining users.
9. **S1** The power-law/lognormal analysis fits only the tail x ≥ 622 (continuous fit on integer data), but the notebook "verifies" it with a histogram of all the data.
10. **H1/H2** Artifact name collisions, undefined variables and out-of-order execution mean the pipeline cannot be reproduced top to bottom.

---

## 1. Verification of the lead reviewer's findings

| Lead item | Verdict | Notes |
|---|---|---|
| 1. Disparity filter inverted (04 c63) | **CONFIRMED** | Toy t1/t1b: on a complete 500-node graph with lognormal weights, the student code keeps edges at a mean weight percentile of 5.5; Serrano's rule gives 96.4. The planted strong edge in a star is dropped by the student code and kept by Serrano's. With k≈499 the student rule keeps an edge iff p_ij < 1.03e-4, against a mean p of 1/498 = 2.0e-3. |
| 2. Recsys leakage / unfair popularity / random split / P@10 bound | **CONFIRMED, with one refinement** | A user gets exactly 1 test item when the user has **fewer than 20** items (n_test = max(1, int(0.1n))), not fewer than 10. For these users, P@10 ≤ 0.1 and Recall@10 ∈ {0,1}. Users with 1 item are silently skipped; that is 35.3% of the post-top-2% population (4,627,336 / 13,094,697, from 04 c32). Toy t3 numbers are in R1/R2. |
| 3. Inconsistent artifacts | **CONFIRMED** | 03 c4 shows 39,981,748 rows and c5 shows 13,094,697 users. Both equal `df_all_wo_top` / `auti_wo_top` in 04 c28–29 (top 2% removed, inactive *not* removed). 04 c39–40 now writes 22,884,988 rows. Basic Goal c8 prints `df.shape` → (46724134, **3**) while `df` is never defined in that cell. |
| 4. Top-2% / HTB / 47% vs 14.43% | **CONFIRMED** | 6,742,386 / 46,724,134 = 14.43% of *rows*. 04 c17 shows the top 2% hold 0.47 of *interactions*. The custom HTB returns 123; the code uses the mapclassify first bin of 10.78; the HTB input is truncated at 185 (04 c35 bins end at 185.00). |
| 5. KMeans problems | **CONFIRMED** | Entropy ≤ ln(n_subs) by construction. `max_share` is unused (02 c30). Silhouette is computed on all 1,366,020 points. `n_init="auto"` means a single k-means++ init in sklearn ≥ 1.4. c36 raises an AttributeError (`.groupby`), and c37 (save) has exec=None. |

---

## 2. Findings by area

### D. Data provenance and scope

**D1 — Major — 00 c13–c17; 01 c1–c3. The extraction record is incomplete and has no provenance.**
- Problem: 00 shows extraction only for RC/RS 2024-01 and RS 2024-03. The other 10 files appear in 01 as Google Drive parquet files with a different naming scheme (`comments_2024-MM.parquet` against 00's `comments_2024_<month>_full.parquet`). There is no checksum and no record of which dump release was used. The `_meta.retrieved_2nd_on` field in 00 c11 points to an Arctic-Shift-style re-ingest (PLAUSIBLE).
- Why it matters: nobody can regenerate the inputs, so every number downstream is unverifiable.
- Fix: write one CLI script (`extract.py --kind {RC,RS} --month YYYY-MM`) that runs all 12 files. Have it write a `data/MANIFEST.csv` with source URL/torrent, file SHA-256, lines read, lines kept, lines skipped by reason, and output SHA-256. State the dump provider and version, and cite Baumgartner et al. 2020 (Pushshift) and the re-ingest source.
- Validation: a clean rerun reproduces the manifest counts exactly, and `pytest tests/test_manifest.py` checks the row counts in each parquet against the manifest.

**D2 — Major — 00 c12. Silent data loss and a non-atomic cache.**
- Problem 1: `except Exception: continue` and `errors="replace"` drop lines silently. `data.get("subreddit","").lower()` raises on a `None` subreddit, and that exception is swallowed too.
- Problem 2: the cache check (`if os.path.exists(output_csv): return`) treats a partially written CSV from a crashed run as complete.
- Why it matters: losses are unmeasured, and a crash corrupts the data permanently.
- Fix: keep counters (`n_lines, n_json_err, n_missing_field, n_filtered_sub, n_bot, n_kept`), log them, and assert `n_json_err/n_lines < 1e-4`. Write to `out.tmp`, then `os.replace(tmp, out)`. Prefer `polars.read_ndjson` or DuckDB `read_json` over the zstd stream with explicit schemas.
- Validation: a unit test with a fixture containing a malformed line, a null author and a null subreddit expects `n_lines == n_kept + Σ skipped`.

**D3 — Major — 00 c12. No `id` dedup and no `created_utc` window check.**
- Problem: only `author` and `subreddit` are kept. Duplicates and out-of-window records cannot be detected (PLAUSIBLE that both occur in re-ingested dumps). The timestamp is also discarded, so no temporal analysis or temporal split can be done later at a granularity finer than the file.
- Fix: keep `id`, `created_utc`, `link_id` and `parent_id`. Deduplicate on `id`, and filter `created_utc` to [2024-01-01, 2024-07-01).
- Validation: report the duplicate rate and the out-of-window rate per file.

**D4 — Major — 00 c1–c10 (Top500.csv); scope of 02/03/04. Selection by member count and truncated user activity.**
- Problem 1: the 500 subreddits come from an undated `Top500.csv`, ranked by *members*. All 500 entries are in "M" units, ranging from 1.8M to 67M (CONFIRMED from the file). Member counts accumulate over time and reflect legacy default-subreddit status, not 2024 activity.
- Problem 2: every user-level quantity is computed on activity *inside these 500 only*. That includes totals, n_subs, entropy, the "bot" percentile and the "inactive" cut. A user active mainly in other subreddits looks inactive here.
- Why it matters: results describe "co-participation among 500 historically large subreddits", not Reddit. The user filters themselves are biased.
- Fix:
  - (a) Define the population from the dumps: the top-N subreddits by 2024 unique authors, or a stratified sample across size deciles.
  - (b) Compute user activity on the *full* dump before restricting the item set.
  - (c) Report the Jaccard overlap between the member-based and activity-based top 500.
  - (d) Re-run the key results on both sets.
- Validation: a table of overlap, plus ARI between the two community partitions on the shared nodes.

**D5 — Major — 00 c12; 02 c6; 04 c9. Bot filter is limited to `[deleted]` and `AutoModerator`.**
- Problem: 04 c9 shows `donut-bot`, `VisualMod`, `MinecraftModBot`, `post-limits-bot` and `AskWomen-ModTeam` in the top 20. These are removed in 04 only by coincidence (top-2% cut). In 02 there is no top cut, so any bot with ≥30 interactions in ≥3 subreddits stays in the clustering.
- Fix:
  - A rule layer, e.g. `(?i)(bot$|bot[-_]|-modteam$|^automoderator$|modbot)`.
  - A curated list (for example, public Reddit bot lists).
  - Behavioural flags that need `created_utc` and `body`: inter-event-time coefficient of variation, duplicate-text ratio, and replies-per-minute.
  - A manual audit of the top 500 accounts by volume.
  - Remove only flagged accounts, and report how many were removed.
- Validation: precision and recall of the bot rule on a manually labelled sample of 300 accounts (stratified by activity), with an inter-rater kappa if there are two raters.

**D6 — Minor — 00 c12; 02 c6. `[deleted]` removal is a survivorship filter.**
- Problem: content from deleted or suspended accounts is dropped without counting it. Missingness in Reddit dumps is not random (Gaffney & Matias 2018).
- Fix: report the share of records with `[deleted]` per month and subreddit, and discuss it as a limitation.

**D7 — Major — 01 c9; 02 c6. Posts and comments are summed with equal weight.**
- Problem: `interaction_count = count_posts + count_comments`. Submissions are about 5% of records (2.38M of 48.07M in March, 01 c5/c7), and comment counts are inflated by reply chains in large threads. "Interaction" mixes two different behaviours.
- Fix: analyse comments-only, posts-only and binary-incidence versions. Make the primary analysis binary (user is or is not active in a subreddit) or log1p-weighted, and report the others as sensitivity analyses.
- Validation: ARI/NMI between the community partitions and the rank correlation of the recsys metrics across the weightings.

**D8 — Minor — 00 c3–c5. The `Users` parse drops the unit.**
- Problem: all 500 values are "M" (CONFIRMED), so the parse is harmless here. The column is never used, so the cells are dead code.
- Fix: delete them, or parse units properly.

**D9 — Major — 02 c7; 04 c6. Six months collapsed into one static snapshot.**
- Problem: monthly files exist (`analytics/user_subreddit_2024_MM.parquet`), but no analysis uses time. Nothing checks whether the structure is stable across months.
- Fix: build monthly networks and report the edge-weight correlation, partition ARI between months, and node persistence. Use months 5–6 as held-out data for the recommender (R3).

### P. Preprocessing and filtering

**P1 — Critical — 04 c16, c18, c25–c29. Top-2% "hyperactive/bot" removal.**
- Problem: users with more than 185 interactions in 6 months are deleted. 185 in 6 months is about one per day, which is normal for engaged users. This removes 266,711 users and about 47% of all interactions (04 c17) on the basis of a percentile alone. The cited source is a blog post (Jakobsen 2022). No account is checked for bot behaviour.
- Why it matters: it removes the core of co-participation, distorts the projection toward casual users, and changes recsys populations. The heading "Detecting Hyperactive Users (bots…)" asserts what was never tested.
- Fix: remove *verified* bots only (D5). Control the influence of heavy users by weighting rather than deletion:
  - binary incidence;
  - log1p counts;
  - user-degree normalisation (Newman 2001: weight 1/(k_u − 1) per co-participation);
  - resource allocation / ProbS (Zhou et al. 2007).

  Run the filter as a sensitivity sweep: {no cut, 1%, 2%, 5%} × {raw, binary, log1p}.
- Validation: show that the backbone edges (Jaccard), the partition (ARI/NMI) and the recsys NDCG are stable, or report how they change, across the sweep.

**P2 — Major — 02 c9, c13–c14; 03 c3–c4; 04 c15, c21, c26, c34–c36. Many thresholds and three different populations.**
- Problem: the notebooks compute
  - a log-IQR cut of 111 (unused);
  - the 98th percentile of 185;
  - a power-law xmin of 622;
  - a custom HTB result of 123;
  - a mapclassify HTB result of 10.78.

  02 uses ≥30 interactions and ≥3 subreddits, while the 02 c9 comment says ≥20 and ≥2. In the end, 02 clusters 1.37M users including the top 2%; 03 evaluates 13.09M users without the top 2% but including inactive users; 04 builds the network from 2.75M users. The three analyses describe different populations, so they cannot be combined into one study.
- Fix: pre-register one analytic population with a written rationale. Draw a CONSORT-style flow diagram with users, rows and interactions remaining after each filter. Any alternative threshold becomes a sensitivity analysis.
- Validation: a single `population.py` produces the flow table, and every notebook imports from it.

**P3 — Major — 04 c33–c36. Head/tail breaks is misapplied.**
- Problems:
  - (a) HTB (Jiang 2013) is a classification scheme for heavy-tailed mapping. It does not define activity, and "below the mean" is not "inactive".
  - (b) It is applied after truncation at 185, so every mean depends on that cut. The mapclassify bins end at 185.00, and classes 5–12 come from the truncation.
  - (c) The custom loop returns the mean of the iteration at which the head exceeds 40% (123.40). Jiang's rule discards that iteration, so the valid breaks are 10.78, 41.01 and 84.52.
  - (d) mapclassify does not stop at 40%, so it is not a "sanity check" of the same algorithm.
  - (e) The 12 classes are hard-coded (`np.arange(1,13)`).
- Size of the cut (CONFIRMED): the filter removes 10,344,424 users (the sum of the c32 frequencies for 1–10 equals the class-1 count) and about 20% of the remaining interactions. The network is built from 20.6% of all users and about 42% of all interactions.
- Key point: users active in only one subreddit add *nothing* to the off-diagonal co-occurrence. They do inflate the cosine denominator, so removing them changes the edge weights for a reason unrelated to "noise".
- Fix: use a substantive rule, for example "≥2 distinct subreddits" (the minimum needed to contribute to the projection), plus a minimum-activity sensitivity sweep {2, 5, 11, 30}. Drop the HTB justification.
- Validation: report the backbone and partition stability across the sweep.

**P4 — Minor — 04 c39 comment. "2% of users contributed 14.43% of interactions" is false.**
- 14.43% is the share of *rows* (CONFIRMED). The interaction share is 47% (04 c17).
- Fix: correct the text and report rows, users and interactions separately.

**P5 — Minor — 02 c13. "30 = 2× the mean" is false.**
- The implied global mean is about 19.9, so 30 is about 1.5× the mean (CONFIRMED). The derivation: 10.78 × 13,094,697 / 0.53 ≈ 266M interactions over 13,361,408 users.
- Also, the 02 c9 header (≥20, ≥2) contradicts the code (30, 3).

**P6 — Major — 04 c7 vs c51–c55. The claimed preprocessing was not executed.**
- Problem: the markdown lists "filter self-referential interactions, remove single-interaction subreddit pairs, merge interactions". The single-pair removal (c55) and the adjacency computation (c51) are commented out, and only `setdiag(0)` on the cosine matrix is done.
- Fix: make the markdown describe exactly what the code does, generated from the flow table.

### S. Distributional statistics

**S1 — Major — 04 c21–c23. Misuse of `powerlaw`.**
- Problem 1: the fit uses `discrete=False` on integer data; the library's own warning is in the c21 output.
- Problem 2: `fit.lognormal.mu/sigma` and `distribution_compare` are estimated **only on x ≥ xmin = 622**, a small tail well above the 185 cut. Yet c23 "verifies" the fit with a histogram of log(all data). Toy t4 (CONFIRMED): on a discretised lognormal with μ=1.0 and σ=1.6, the tail-only fit gives μ=1.99 and σ=1.40. The parameters describe the tail, not the body.
- Problem 3: n_tail, the KS distance and a goodness-of-fit p-value are not reported. `R` is reported without `normalized_ratio`.
- Why it matters: the "power law vs lognormal" conclusion only applies to a few thousand of the most active users. It has no bearing on the 185 or 10.78 cuts.
- Fix: `powerlaw.Fit(x, discrete=True, xmin=None)`. Report alpha ± σ, xmin, n_tail, D and the bootstrap GoF p (Clauset, Shalizi & Newman 2009). Compare power law, lognormal, truncated power law and exponential with `normalized_ratio=True`. Avoid scale-free language (Broido & Clauset 2019). If the threshold choice is the aim, drop this analysis, because it does not inform the threshold.
- Validation: a table of fits with n_tail, plus a CCDF overlay of each fitted model on the tail.

**S2 — Minor — 04 c19. The Gini coefficient is computed correctly but reported without uncertainty or scope.**
- The trapezoid Lorenz formula is valid. Omitting the first segment [0, 1/n] has negligible effect at n = 13.36M (CONFIRMED).
- Problem: there is no CI, and the value is the Gini of activity *truncated to the 500 subreddits*. The c18 sentence "confirming that a small subset dominates the network" mixes inequality of activity with network structure.
- Fix: report the Gini with a bootstrap CI and per-month values, and reword the claim.

**S3 — Minor — 04 c17 vs c26. Inconsistent top-2% sets.**
- The share loop uses `head(int(0.02n))` = 267,228 users, while the filter uses `> 185` = 266,711 users (ties at 185).
- Fix: use one definition.

**S4 — Major — all notebooks. No uncertainty quantification.**
- Problem: every metric is a single run with one seed and no CI. This covers silhouette, P/R@10, modularity, betweenness and the communities.
- Fix: bootstrap over users (B ≥ 200) for network and recsys metrics, multiple seeds for stochastic algorithms, and 95% percentile CIs everywhere.

**S5 — Minor — 04 c14–c15. Dead log-IQR outlier rule.**
- Tukey fences on log1p of a zero-inflated count are not a principled outlier rule, and the result (111) is never used.
- Fix: remove it, or present it as one point in the threshold sensitivity table.

### C. Clustering (02)

**C1 — Major — 02 c22, c24, c30. Redundant and badly scaled features.**
- Problem: `entropy ≤ ln(n_subs)` by definition (CONFIRMED), so the two features are mechanically coupled. `user_n_subs` is heavy-tailed and enters raw (not logged) before StandardScaler. `max_share` is computed but not used.
- Fix: use `log1p(n_subs)` and normalised entropy (Pielou evenness, J = H/ln(n_subs), with J=0 when n=1), and consider `max_share`. Report the correlation matrix and VIF. A stronger alternative is to cluster on *what* users participate in, not only how much: NMF or LDA over the user×subreddit binary matrix, or community2vec-style embeddings.
- Validation: |r| < 0.7 between features, or report a PCA.

**C2 — Major — 02 c32–c33. K range justified by blog posts.**
- Problem: K ∈ {3,4,5} is justified by a Kaggle notebook and a blog. The best silhouette is 0.37, which falls in Kaufman & Rousseeuw's "weak structure, possibly artificial" band (0.26–0.50). There is no test of cluster tendency, and engagement features are often a continuum.
- Fix: scan K = 2..12. Use several criteria: silhouette on samples, Calinski–Harabasz, Davies–Bouldin, the gap statistic (Tibshirani 2001), and GMM BIC. Run the Hopkins statistic or a dip test first. If there is no tendency, report a continuous typology (quantile bands) instead of clusters.
- Validation: plots of the criteria against K, with CIs across seeds.

**C3 — Major — 02 c33–c34. Expensive silhouette, single init, no stability check.**
- Problem: `silhouette_score` runs on 1.37M points, which is O(n²). `n_init="auto"` gives one k-means++ init in sklearn ≥ 1.4 (CONFIRMED by the library docs). There is no stability analysis.
- Fix:
  ```python
  KMeans(k, n_init=20, random_state=s)                              # or MiniBatchKMeans
  silhouette_score(X, lab, sample_size=50_000, random_state=s)      # repeat 20x
  ```
  Measure stability by fitting on 80% subsamples × 50 and computing pairwise ARI, plus per-cluster Jaccard (Hennig 2007 `clusterboot` logic).
- Validation: mean ARI > 0.8 and per-cluster Jaccard > 0.75, or say that the clusters are unstable.

**C4 — Critical — 02 c36–c37. No clustering result exists.**
- Problem: the profile cell raises `AttributeError: 'DataFrame' object has no attribute 'groupby'` (polars uses `group_by`). The save cell has exec=None, so `user_clusters.parquet` was never written. No cluster is described, interpreted or used anywhere.
- Why it matters: the segmentation objective has no deliverable.
- Fix: correct to `group_by`. Report per-cluster size, the median and IQR of each raw feature, and the top over-represented subreddits (lift with a hypergeometric test and FDR). Name the clusters only after this profiling.
- Validation: the notebook runs end to end and the profile table is in the report.

**C5 — Minor — 02 c14 vs 04 c26. Population inconsistent with 03 and 04.**
- The clustering includes the top-2% users and any bots with ≥3 subreddits, while 03 and 04 exclude the top 2% (see P2).

**C6 — Major — 02. No purpose and no external validation.**
- Problem: no research question says what the segments are for.
- Fix: validate them externally, for example by whether a segment predicts activity or retention in months 5–6, or by stratifying the recsys metrics by segment.

### R. Recommender (03)

**R1 — Critical — 03 c7, c12 (`__init__`). Test leakage.**
- Problem: `item_cosine` and `item_pop_counts` are computed from the full URM *before* `train_test_split`, so held-out interactions inform the model.
- Toy t3 (CONFIRMED mechanism): the leaky similarity gives R@10 = 0.337 against 0.324 when similarity is computed on train only, a relative inflation of about 4%. The real magnitude is unknown.
- Fix: split first, build `URM_train` with test entries zeroed, and fit every model only on `URM_train`.
- Validation: assert `URM_train[u, test_items[u]].nnz == 0` for every u, and assert that the metrics do not change when the test entries of the full matrix are perturbed.

**R2 — Critical — 03 c12 `eval_popularity`. Handicapped baseline.**
- Problem 1: the popularity baseline does not exclude training items, while item-item does. Popular items the user already has take up top-10 slots.
- Problem 2: popularity is the *sum of counts* (volume), not the number of users.
- Toy t3 (CONFIRMED in synthetic data): popularity without exclusion gives R@10 = 0.345. With exclusion and user counts on train it gives 0.380, which **beats** item-item (0.324). The conclusion "item-item beats popularity" may flip (PLAUSIBLE for the real data).
- Fix: apply the same candidate set to every model (exclude train items), and build popularity from the number of distinct train users.
- Validation: a unit test checks that no recommended item is in `train_items[u]` for any model.

**R3 — Major — 03 c12 `train_test_split`. The split is random per user, not temporal.**
- Problem: holding out random (user, subreddit) pairs from an aggregate of six months tests *reconstruction*, not prediction. Monthly files exist.
- Fix: train on Jan–Apr, validate on May, test on Jun. The task is to predict the subreddits a user first joins in the test window that were not in that user's training history ("next-community adoption"). Report cold-start users separately.
- Validation: assert that the maximum timestamp in training data is before the minimum in validation, and that the test items are new to each user.

**R4 — Major — 03 c12. The metrics are bounded and the evaluated population is filtered silently.**
- Problem: users with 2–19 items get exactly 1 test item, so P@10 ≤ 0.1 and Recall@10 is a 0/1 hit rate (CONFIRMED). Users with 1 item (35.3% of the evaluated population) are skipped without being reported. The averages therefore depend mostly on how the population is made up.
- Fix: report HR@K, NDCG@K, MAP@K, MRR, catalogue coverage, Gini of the recommendation exposure, and novelty, for K ∈ {5, 10, 20}. Report the number of evaluated users. Break the results down by user-history bins (1, 2–4, 5–19, 20+).
- Validation: a metric table per bin with bootstrap CIs.

**R5 — Major — 03 c3, c4, c13. The "before vs after cleaning" comparison is confounded.**
- Problem: "Before" is 02's active set (c3 stale output: 21,061,135 rows, 1.37M users with ≥30 interactions and ≥3 subreddits). "After" is all users except the top 2% (39,981,748 rows, 13.09M users, including 1–9-interaction users). Both the evaluation users and the training data change. The rise in recall and fall in precision is what one expects from many more 1-test-item users, so the markdown's explanation ("noisy co-occurrence signals from active accounts") is unsupported (CONFIRMED from the row and user counts).
- Fix: keep the evaluation users and test items fixed, and vary only the training data (with or without heavy users). Use a paired bootstrap on per-user differences.
- Validation: a paired ΔNDCG with a CI.

**R6 — Major — 03 c4 vs 04 c39–c40. A stale artifact.**
- Problem: 03 read a version of `clean_df_all.parquet` from before the inactive filter was added (CONFIRMED: 13,094,697 users = `auti_wo_top`). Re-running the pipeline now would feed 03 with 22.88M rows and 2.75M users, and the reported table would not reproduce.
- Fix: version the artifacts (content hash in the filename, or DVC) and pin the inputs in each notebook header.

**R7 — Major — 03. Weak baselines, no tuning, no significance testing.**
- Problem: the only comparison is popularity. Item-item uses all 500 neighbours, no shrinkage, no validation set, and one seed.
- Fix: compare random, popularity, ItemKNN (cosine and Jaccard; neighbourhood k and shrink tuned), RP3beta, EASE^R (Steck 2019), iALS (Hu, Koren & Volinsky 2008; the `implicit` library) and BPR. Tune each with Optuna on the validation month, with an equal budget per model. With 500 items, EASE is cheap:
  ```python
  G = (X.T @ X).toarray().astype(float); G[np.diag_indices(500)] += lam
  P = np.linalg.inv(G); B = -P / np.diag(P); np.fill_diagonal(B, 0)
  scores = X_u @ B
  ```
  Test the models with a paired Wilcoxon test or paired bootstrap over users and a Holm correction. Following Ferrari Dacrema et al. (2019), report the tuned simple baselines.
- Validation: a results table of mean and 95% CI for each model and metric, with the number of users.

**R8 — Minor — 03 c6–c7, c12. Raw counts in the cosine and unweighted scoring.**
- Problem: the item vectors use raw counts, so a few heavy users dominate the norms. Scoring sums similarities without using the user's own intensity.
- Fix: use binary or BM25/log1p weighting, and treat the weighting as a tuned hyperparameter.

**R9 — Minor — 03 c5. Nondeterministic index mapping.**
- Problem: `unique()` in polars does not preserve order by default (CONFIRMED by the API), so user indices change between runs. The seeded RNG then iterates in a different user order, so the split is not reproducible.
- Fix: `unique(maintain_order=True)` or `.sort()`. Better, use `pl.col(...).cast(pl.Categorical).to_physical()` or a join with an index table.

**R10 — Minor — 03 c6. `replace` with a 13M-entry dict is slow and fragile.**
- In polars ≥ 1.0, `replace` keeps the dtype; use `replace_strict(..., return_dtype=pl.Int32)` or a join (PLAUSIBLE).

**R11 — Minor — 03 c0, c3. Undefined variable and stale output.**
- c0 (exec=10) uses `df_active` before c1 (exec=2). c3 is fully commented out but shows an output. Both are hidden-state artefacts (see H2).

### N. Network construction and analysis (04)

**N1 — Critical — 04 c63–c64. The disparity filter is inverted.**
- Problem: the code keeps an edge when `1 − (1−p)^(k−1) < α`. Serrano, Boguñá & Vespignani (2009) define the p-value as `α_ij = (1−p_ij)^(k_i−1)` and keep edges with `α_ij < α`. The student version keeps edges with p_ij < 1.03×10⁻⁴ when k=499, which are the weakest links (CONFIRMED with toy t1/t1b).
- Why it matters: the 8,455-edge backbone, the 6 Louvain "tribes", Q=0.2502, the betweenness "gatekeepers" and the clustering coefficient are all computed on noise edges. The semantically incoherent tribes are consistent with this: r/freeebooks sits with r/algotrading, r/nft and r/recipes, and r/humor with r/metal and r/softwaregore (PLAUSIBLE that the bug causes it).
- Fix:
  ```python
  alpha_ij = np.power(1.0 - p_ij, k_i - 1)   # Serrano p-value
  mask = (k_i > 1) & (alpha_ij < alpha)
  ```
  Keep the OR symmetrisation (significant for either endpoint), but say so explicitly. Better, use a maintained implementation such as `netbone` (Python) or `backbone` (R, Neal) and compare results.
- Validation:
  - (i) A unit test on a star with one heavy edge: the heavy edge is kept.
  - (ii) The median weight of kept edges is above the median weight of all edges.
  - (iii) The results match `netbone`'s disparity output exactly.

**N2 — Major — 04 c57, c63–c64. Wrong null model and no multiplicity control.**
- Problem: the projection is almost complete (248,250 of 249,500 ordered off-diagonal pairs are nonzero, 99.5%). The disparity null ignores the bipartite origin (node degree on both sides), and about 248k tests are run at α=0.05 without correction, so about 12k false positives are expected under the null.
- Fix: use bipartite-aware backbones:
  - SDSM (Neal 2014; R `backbone`);
  - BiCM-validated projections (Saracco et al. 2015/2017; `NEMtropy` / `bicm`);
  - for weighted data, the noise-corrected backbone (Coscia & Neffke 2017).

  Apply Benjamini–Hochberg FDR control. Sweep α ∈ {0.001, 0.01, 0.05} or q, and report edges, nodes, LCC size and isolates.
- Validation: a sensitivity table, plus partition ARI across backbones.

**N3 — Major — 04 c57. Cosine on raw counts.**
- Problem: column norms are dominated by heavy users and by large comment volumes. The c57 comment ("normalize overlap to remove bias from large subreddits") overstates what this does.
- Fix: compare binary cosine or Jaccard, NPMI/PMI, hypergeometric overlap z-scores (or SDSM probabilities), Newman's 1/(k_u−1) weighting, and community embeddings (Waller & Anderson 2021; Martin 2017 "community2vec"). Choose the primary weighting a priori and report the others.
- Validation: Spearman correlation of edge weights across schemes, and ARI of the resulting partitions.

**N4 — Major — 04 c67, c73. Community detection is unvalidated.**
- Problem: `louvain_communities(seed=42)` is run once, with resolution 1, no Leiden, no resolution sweep, no consensus and no null model. Louvain can return badly connected communities (Traag, Waltman & van Eck 2019). Toy t5 (CONFIRMED): an Erdős–Rényi graph with the same n=500 and m=8,455 gives Louvain Q ≈ 0.14 over 5 seeds, and the pairwise ARI between seeds is 0.03. A Q of 0.25 is therefore not self-evidently meaningful.
- Fix:
  - Use `leidenalg` (RBConfiguration or CPM) with 100 seeds, and build a consensus partition (Lancichinetti & Fortunato 2012).
  - Sweep the resolution γ ∈ [0.2, 2] and report the plateaus.
  - Build a null with a degree- and strength-preserving rewiring or configuration model (≥ 200 replicates), and report a z-score for Q.
  - Fit a degree-corrected (nested) SBM with `graph-tool` (Peixoto) and compare by description length.
- Validation: the mean pairwise ARI and NMI across seeds; Q_obs against the null distribution; agreement between Leiden and SBM.

**N5 — Major — 04 c73. Invented interpretive rules.**
- Problem: "Score > 0.3 = Excellent" and "Density 0.03–0.08 = High-Signal Backbone" have no source. Modularity is not a significance test: random graphs reach high Q (Guimerà, Sales-Pardo & Amaral 2004), and the Q landscape is degenerate (Good, de Montjoye & Clauset 2010). The cell's own output (0.2502) is below its own threshold, and the text never mentions it.
- Fix: delete both rules. Interpret Q only against the null (N4).

**N6 — Major — 04 c75. The weighted clustering coefficient cannot be interpreted.**
- Problem: networkx `average_clustering(weight=...)` uses Onnela et al. (2005) geometric means *normalised by the maximum edge weight in the network*. Toy t4 (CONFIRMED): an ER graph with p=0.07 has unweighted C = 0.074 but weighted C = 0.0008. Adding one edge with 100× the maximum weight drops it to 0.00001. The value 0.0137 says nothing about how tight-knit the network is.
- Fix: report unweighted C and global transitivity, with weighted variants (Barrat, Onnela) only next to a configuration-model null (z-scores).

**N7 — Major — 04 c73. Betweenness and "gatekeepers".**
- Problem: the 1/w distance is a defensible choice (Brandes 2001; Opsahl, Agneessens & Skvoretz 2010) but is not justified against −log w. It is computed on the buggy backbone, with no robustness check. The label "gatekeeper" is an interpretation without validation.
- Fix: after N1, compute betweenness under both distance transforms, bootstrap the users (re-projecting each time), and report rank stability (Kendall τ). Report the participation coefficient (Guimerà & Amaral 2005) for bridging *between communities*, which matches the stated aim better.

**N8 — Major — 04 c70–c71. "Tribes" and "leaders" are not validated.**
- Problem: "leader" is the node with maximum degree centrality in the backbone, and degree here counts surviving weak edges. Nothing checks that the communities are semantically coherent.
- Fix: label the communities with external metadata (subreddit descriptions in `Top500.csv`, embedded with a sentence encoder, or a manual coding of topics), and report intra-community topic purity against a permutation null. Use neutral terms ("community", "highest-strength node").

**N9 — Minor — 04 c53 comment. Wrong arithmetic.**
- The comment says "only 2,751 pairs of 250,000 have zero shared authors". The correct count is 249,500 ordered off-diagonal pairs, of which 1,250 are zero, so 625 unordered pairs (CONFIRMED). 250,000 includes the diagonal, and 250,000 − 248,250 = 1,750 in any case.

**N10 — Minor — 04 c41.** The table says the incidence matrix is "2,750,273 × 501". The 501 includes the `author` column; the matrix is ×500.

**N11 — Minor — 04 c43–c48. Dense pivot.**
- Problem: the dense pivot of 2,750,273 × 500 int64 is about 11.0 GB (CONFIRMED), and `csr_matrix(DataFrame)` goes through it.
- Fix: build the sparse matrix directly from categorical codes:
  ```python
  sp.csr_matrix((cnt, (u_code, s_code)), shape=(n_u, n_s))
  ```

**N12 — Minor — 04 c63–c64. Misleading comments.**
- "95th percentile cosine filtering; filtered 95% of weak edges" is stale. "Keep edges with 95% statistical significance" misreads what a p-value is.

**N13 — Minor — 04 c64, c69. Missing descriptive statistics of the backbone.**
- Problem: the node count is always 500 because `from_scipy_sparse_array` keeps isolates. Isolates, LCC size, and the degree and strength distributions are not reported.
- Fix: report all of these, and list the isolated subreddits.

**N14 — Major — 04 overall. No robustness analysis.**
- Problem: there is one weighting, one filter, one α, one algorithm and one time window.
- Fix: the robustness grid in §3.4.

### H. Code hygiene and reproducibility

**H1 — Major — Basic Goal c6, c8; 02 c5–c7. Artifact name collisions.**
- Problem: both notebooks write `analytics/user_subreddit_interactions.parquet`, with 3 and 5 columns respectively, under `OVERWRITE=False`. Whichever runs first wins. Monthly checkpoints have two naming schemes (`_january` and `_01`). Basic Goal c8 prints the shape of the undefined `df`, which reflects stale state.
- Fix: remove Basic Goal (it duplicates 02). Use one module (`src/pipeline/aggregate.py`) with a single output schema, and validate the schema on read (pandera / patito).

**H2 — Major — all notebooks. Out-of-order execution.**
- Problem: examples include 04 c75 (exec 88) running before c73 (exec 99), c63 at exec 51 and c64 at exec 69, 03 c0 (exec 10) before c1 (exec 2), and Basic Goal 119 → 81 → 121 → 52. Commented-out cells still show outputs (03 c3, 04 c59–c61).
- Fix: move the logic into `src/` modules. Notebooks only call them and plot. CI runs them with `papermill`/`nbclient` from a clean kernel. Add `nbstripout` as a pre-commit hook.
- Validation: a GitHub Actions run-all succeeds on a sample dataset.

**H3 — Major — repo. No environment or seed policy.**
- Problem: the outputs show macOS with Python 3.13 and also Windows paths. There is no `requirements.txt` or lock file, no seed registry and no data manifest. Absolute personal paths appear in the outputs (01 c3).
- Fix: `pyproject.toml` with `uv.lock` or `conda-lock`, a `config.yaml` (thresholds, seeds, paths), and `make all` or Snakemake/DVC stages.

**H4 — Minor — all notebooks. Dead code and duplicate code.**
- Problem: imports are repeated and unused (00/01/04 c0/c4). There are large commented blocks (02 c11, 04 c51–c61). 01 is redundant (a March-only merge whose output is never used). Informal comments ("lord", "yas koriq", "GETS?") do not belong in a formal artefact.
- Fix: clean up and add docstrings.

**H5 — Minor — 00 c15.** `ThreadPoolExecutor` is used for CPU-bound JSON parsing, which the GIL limits. Use a `ProcessPoolExecutor` or a Polars/DuckDB NDJSON reader.

**H6 — Minor — 02 c1–c3; Basic Goal c1–c3.** There is a pyarrow extension-type unregistration hack, and two parquet engines (fastparquet and pyarrow) are mixed. Standardise on one engine.

**H7 — Minor — 01 c3.** A dead placeholder check (`file_id == "File_id"`), and `df_subs` is overwritten on every loop iteration.

**H8 — Minor — 04 c35.** The 12 HTB classes are hard-coded (`np.arange(1,13)`). Derive the count from `len(htb.bins)`.

### E. Ethics, reporting and claims

**E1 — Major — 02 c21, c23; 04 c9, c28; 01 c1, c3. Privacy and data terms.**
- Problem: identifiable usernames are printed in the outputs, some of them offensive. Data are redistributed through Google Drive file IDs. The outputs reveal a local path containing an author's name. There is no ethics statement and no discussion of Reddit's terms.
- Fix: replace authors with salted SHA-256 hashes at extraction, and remove the Drive IDs. Add a datasheet (Gebru et al. 2021) and an ethics section (public data, aggregate analysis only, no re-identification), citing Proferes et al. 2021 on Reddit research practice.

**E2 — Major — README. No research design.**
- Problem: the README has two lines. There are no research questions, hypotheses, data description, methods, results or limitations.
- Fix: see §3.1 and the README skeleton in §3.7.

**E3 — Major — markdown claims without evidence.**
- Examples:
  - 03 c13: the "noisy co-occurrence" explanation (see R5).
  - 04 c16 and c25: "automated" accounts with no bot test (see P1).
  - 04 c33: HTB as a "data-driven threshold" (see P3).
  - 04 c18: "dominates the network" (see S2).
  - 04 c73: the invented rules (see N5).
  - 02 c32: "many case studies" use K = 3–5, supported only by blog and Kaggle links.
- Fix: make each claim cite either a figure or table produced in the repo or a peer-reviewed source. Delete the claims that cannot be supported.

**E4 — Minor — 04 c66–c73.** The labels "tribes", "leaders" and "gatekeepers" are anthropomorphic and have no operational definitions. Use neutral terms and define them.

**E5 — Major — overall. The three analyses are disconnected.**
- Problem: segmentation, recommendation and topology use different populations (P2), and no question links them.
- Fix: organise the work around §3.1. For example, use the communities from RQ1 as features or strata in RQ3, and the user typology from RQ4 to stratify the recsys errors.

---

## 3. Recommended revised methodology

### 3.1 Research questions the data can actually answer

- **RQ1 (structure).** Among the N most active subreddits of H1 2024, which pairs share significantly more participants than expected given subreddit sizes and user activity levels? What meso-scale communities does the validated co-participation network contain?
- **RQ2 (robustness and stability).** Are these communities and bridging subreddits stable:
  - (a) across months,
  - (b) across weighting and backbone choices, and
  - (c) under bootstrap resampling of users?
- **RQ3 (prediction).** Does co-participation structure predict which *new* subreddits a user joins in a later period? Which model class does this best: popularity, neighbourhood, linear autoencoder (EASE) or matrix factorisation?
- **RQ4 (users, optional).** Do user engagement profiles (volume, breadth, evenness, posting/commenting mix) form discrete types or a continuum? Do recsys errors differ across these profiles?

These are descriptive and predictive questions. The design does not support causal claims; say so.

### 3.2 Pipeline

1. **Ingest.** Read all 12 RC/RS dumps. Keep `id, author, subreddit, created_utc, link_id, parent_id, kind`. Deduplicate on `id`, apply the time window, hash authors, and write the manifest (D1–D3).
2. **Bots.** Apply the rule list, behavioural flags and manual audit, and report precision (D5).
3. **Population.** Choose items as the top N by 2024 unique authors (N = 500, with 1,000 as a sensitivity check), and compare with the member-based list (D4). Compute user activity on all subreddits before restricting.
4. **Incidence matrix.** Build B (users × subreddits) as a sparse matrix in three versions: binary (primary), log1p(counts), and comments-only. Draw the flow diagram (P2).
5. **Projection and backbone.** Primary: SDSM- or BiCM-validated projection with BH-FDR at q = 0.05. Secondary: the *corrected* disparity filter on Newman-weighted co-occurrence, and the noise-corrected backbone (N1–N3).
6. **Communities.** Leiden with 100 seeds and a consensus partition, plus a resolution sweep, compared with a nested degree-corrected SBM. Assess against a configuration-model null (N4–N5).
7. **Node roles.** Strength, participation coefficient, within-module z-score (Guimerà–Amaral), and betweenness under two distance transforms, each with bootstrap CIs (N7).
8. **Semantic validation.** Embed the subreddit descriptions and compute community topic purity against a permutation null (N8).
9. **Recommender.** Use the protocol in §3.5.
10. **User profiles (RQ4).** Use the protocol in §3.6.

### 3.3 Null models

- **Bipartite:** BiCM (maximum-entropy, preserving degrees on both sides), and SDSM (a fast approximation).
- **Unipartite on the backbone:** a degree-preserving double-edge-swap configuration model, plus a strength-preserving weighted rewiring, with ≥ 200 replicates.
- **Statistics to test against the null:** modularity, clustering, assortativity, and the number of communities.
- **Semantic labels:** permute topic labels across nodes, 1,000 times.

### 3.4 Robustness and sensitivity grid (report as one table or heatmap)

| Factor | Levels |
|---|---|
| Item set | top 500 by activity, top 500 by members, top 1,000 by activity |
| Heavy-user handling | none; 1%, 2% or 5% cut; Newman weighting |
| Minimum user breadth | ≥ 2, ≥ 3, ≥ 5 subreddits |
| Weighting | binary, log1p, raw |
| Interaction type | comments, posts, both |
| Backbone | SDSM, BiCM, corrected disparity at α ∈ {.001, .01, .05}, noise-corrected |
| Community algorithm | Leiden at γ ∈ {0.5, 1, 1.5}, SBM |
| Time | each month separately; Jan–Mar vs Apr–Jun |

Outcomes for each cell of the grid: edges, LCC, Q z-score, number of communities, ARI and NMI against the primary partition, Kendall τ of the top-20 bridges, and recsys NDCG@10.

### 3.5 Recommender evaluation protocol

- **Split.** Temporal: train on Jan–Apr, validate on May (for tuning), test on Jun. The positives for each user are subreddits first active in the window that do not appear in that user's history. Exclude history items from the candidates for *every* model. Report results separately for users with history sizes 1, 2–4, 5–19 and 20+, and for cold-start users.
- **Models.** Random, popularity (distinct users in train), ItemKNN (cosine/Jaccard, k, shrink), RP3beta, EASE^R, iALS (`implicit`), BPR. Tune each with Optuna on May with an equal trial budget, then refit on Jan–May and test on Jun.
- **Metrics.** HR@K, Precision@K, Recall@K, NDCG@K, MAP@K and MRR at K ∈ {5, 10, 20}, computed on the full ranking over all non-history items (no sampled metrics; Krichene & Rendle 2020). Add catalogue coverage, Gini of exposure, and novelty (mean self-information).
- **Uncertainty.** Per-user metrics with bootstrap 95% CIs (B = 1,000 user resamples). Paired comparisons by paired bootstrap or Wilcoxon signed-rank, with Holm correction. Five seeds for the stochastic models.
- **Leakage checks.** Assert that the training-data timestamps all precede the test timestamps, that no training interaction appears in the test set, and that the similarity and popularity models are fit only on training data.
- **Reporting.** Follow Ferrari Dacrema et al. (2019) and Sun et al. (2020): publish the configs, seeds and the per-user metric file.

### 3.6 User-profile (RQ4) protocol

- **Features:** log volume, log breadth, Pielou evenness, comment share, active-month count, and topical composition (NMF over the binary user×subreddit matrix).
- **Cluster tendency:** run a Hopkins or dip test first.
- **Models:** compare GMM (BIC over K = 1..12), k-means (gap statistic; n_init = 20), and HDBSCAN on a sample.
- **Stability:** subsample ARI and per-cluster Jaccard.
- **Profiling:** median and IQR per cluster and subreddit lift with FDR. External check: activity in May–Jun by cluster.
- **Fallback:** if there is no clear tendency, report continuous profiles instead of clusters.

### 3.7 Reporting checklist (README / report)

1. Research questions and the contribution each makes.
2. Data:
   - source, version and manifest;
   - population definition and flow diagram;
   - bot handling and its precision;
   - missingness from `[deleted]` accounts;
   - ethics and terms.
3. Methods with exact parameters, seeds and software versions.
4. Results with CIs and null-model comparisons.
5. Robustness grid.
6. Limitations:
   - item selection;
   - no causal identification;
   - six months of 2024 only;
   - dump completeness.
7. Reproduction steps (`make all`) and expected runtime and memory.

### 3.8 Literature anchors

These are from memory: check every DOI and year before citing.
- **Backbones and projections:** Serrano, Boguñá & Vespignani 2009 PNAS; Neal 2014 Social Networks (SDSM); Saracco et al. 2015 Sci Rep and 2017 New J Phys (BiCM); Coscia & Neffke 2017 ICDE (noise-corrected); Newman 2001 PRE (collaboration weighting); Zhou et al. 2007 PRE (bipartite projection). Most directly relevant: Olson & Neal 2015, PeerJ CS, "Navigating the massive world of reddit: using backbone networks to map user interests in social media".
- **Communities:** Blondel et al. 2008 (Louvain); Traag, Waltman & van Eck 2019 Sci Rep (Leiden); Fortunato 2010 and Fortunato & Hric 2016 Phys Rep; Guimerà, Sales-Pardo & Amaral 2004 PRE; Good, de Montjoye & Clauset 2010 PRE; Lancichinetti & Fortunato 2012 Sci Rep (consensus); Peixoto 2014 PRX and 2019 (nested SBM).
- **Node roles and weighted metrics:** Guimerà & Amaral 2005 Nature; Onnela et al. 2005 PRE; Barrat et al. 2004 PNAS; Opsahl, Agneessens & Skvoretz 2010 Social Networks; Brandes 2001.
- **Heavy tails:** Clauset, Shalizi & Newman 2009 SIAM Rev; Alstott, Bullmore & Plenz 2014 PLoS ONE (`powerlaw`); Broido & Clauset 2019 Nat Commun; Jiang 2013 Prof Geogr (HTB).
- **Reddit:** Baumgartner et al. 2020 ICWSM (Pushshift); Gaffney & Matias 2018 PLoS ONE (missing data); Proferes et al. 2021 Social Media + Society; Tan & Lee 2015 WWW (user trajectories); Hamilton et al. 2017 ICWSM (loyalty); Kumar et al. 2018 WWW (inter-community conflict); Waller & Anderson 2021 Nature (community embeddings).
- **Recommender evaluation:** Sarwar et al. 2001; Hu, Koren & Volinsky 2008; Rendle et al. 2009 (BPR); Steck 2019 WWW (EASE); Ferrari Dacrema, Cremonesi & Jannach 2019 RecSys; Krichene & Rendle 2020 KDD; Sun et al. 2020 RecSys; Meng et al. 2020 RecSys (data splitting); Ji et al. 2023 TOIS (data leakage).
- **Clustering:** Kaufman & Rousseeuw 1990; Tibshirani, Walther & Hastie 2001 (gap); Hennig 2007 CSDA (cluster-wise stability); von Luxburg 2010 (clustering stability).

---

## 4. Toy computations (reproducible; in the session scratchpad `toy/`)

| Script | What it shows |
|---|---|
| t1.py, t1b.py | Disparity filter direction. Student code keeps edges at a mean weight percentile of 5.5%; the Serrano rule gives 96.4%. The planted strong edge is dropped by the student code. |
| t2.py | Arithmetic checks on the notebooks' printed outputs: user totals, HTB class-1 counts, interaction retention (~42%), "2× mean" (actually 1.5×), rows vs interactions (14.43% vs 47%), pair counts in 04 c53, the 11 GB dense pivot, and the P@10 bounds. |
| t3.py | Synthetic recsys. Leaky similarity inflates item-item (R@10 0.337 vs 0.324). Popularity without exclusion is handicapped (0.345 vs 0.380), and fair popularity beats item-item. |
| t4.py | `powerlaw` lognormal parameters come from the tail only (μ 1.99 vs true 1.0). The networkx weighted clustering coefficient is normalised by the maximum weight (0.074 unweighted vs 0.0008 weighted, falling to 0.00001 after one outlier edge). |
| t5.py | Louvain on G(500, 8455) gives Q ≈ 0.14 over 5 seeds, with ARI between seeds of 0.03. |
