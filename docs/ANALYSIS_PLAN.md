# Analysis plan

Written and tagged (`analysis-plan-v1`) on 22 December 2026, before
any network, community or recommender result was computed on the real
data. Only descriptive counts (rows, users and subreddits per month)
had been computed; they are reported in section 6. Any later change is
logged in section 7 with its date and reason. Settings live in
`config/default.yaml`; this file says which of them are primary and
how each result will be judged.

## 1. Research questions

1. **RQ1. Structure.** Which groups of the 500 subreddits share
   significantly more users than a degree-preserving null model (BiCM)
   predicts?
2. **RQ2. Robustness.** Do those groups hold across (a) Leiden seeds
   and resolution, (b) a second algorithm (Infomap), (c) other
   backbones (noise-corrected, disparity) and (d) the six months?
3. **RQ3. Roles.** Which subreddits bridge communities, measured by
   the participation coefficient P and within-community degree z?
4. **RQ4. Users.** Do active users fall into distinct patterns of
   multi-community participation, or is participation a continuum?
5. **RQ5. Discovery.** Does community structure help predict which new
   subreddits a user joins in June, and what does community-aware
   re-ranking trade between accuracy and cross-community discovery?
6. **RQ6. Two lenses.** How far do the validated network and PPMI-SVD
   embeddings of the same data agree, beyond a permutation null?

## 2. Data

Route A (docs/DATA.md): twelve monthly Parquet files, January to June
2024, comments and submissions, limited to the 500 subreddits of the v0
member list. Checksums are in `data/MANIFEST.csv`. Users are replaced
by salted hashes before analysis. Bots are removed by a named list and
name rules, checked by hand on a sample of 50 accounts; the precision
of that check is reported.

## 3. Primary choices

| Decision | Primary | Sensitivity (reported, never selected) |
|---|---|---|
| Incidence | binary, comments and submissions, pooled Jan-Jun | comments only |
| Users in the network | every non-bot user with at least one action | top 2% most active removed |
| Projection test | BiCM, one-tailed, Benjamini-Hochberg q = 0.05 | q = 0.01 |
| Edge weight | log(observed / expected shared users) | unweighted validated graph |
| Other backbones | none | noise-corrected; corrected disparity filter at alpha 0.05 |
| Communities | Leiden (RB configuration), resolution 1.0, 20 seeds, consensus | resolution 0.75 and 1.25; Infomap, 20 trials |
| Roles | P and z on the primary graph and partition | rank agreement of P across the other backbones |
| Time | pooled | six monthly networks, same pipeline |
| Segmentation | k-means, k from 2 to 10, chosen by gap statistic and bootstrap stability | Gaussian mixture by BIC |
| Recommender split | train Jan-Apr, tune May, test June | tune on April |
| Recommender users | at least 2 subreddits in training, active in June, at least one new subreddit | activity cuts 5, 11, 30 |
| Models | popularity, item kNN, EASE, RP3beta, implicit ALS, equal tuning budget | none |
| Re-ranking | community-aware MMR, lambda chosen on May by the rule below | full lambda curve on June |
| Embeddings | PPMI (context smoothing 0.75), truncated SVD, d = 64 | d = 32 and 128 |
| Semantic axes | topical only (for example news to entertainment) | none; demographic and partisan axes are out of scope |

## 4. Decision rules

- **Stable across months:** the ARI between a month's partition and
  the pooled partition falls within the range of within-month
  split-half ARI, for at least 4 of the 6 months.
- **Infomap agrees with Leiden:** NMI of at least 0.5. If Infomap
  returns one module, that is reported; its settings are not tuned to
  force a split.
- **A model beats popularity:** the paired bootstrap 95% interval of
  the NDCG@10 difference excludes zero after a Holm correction across
  models.
- **Re-ranking lambda:** the largest lambda whose May NDCG@10 is within
  5% (relative) of lambda = 0. It is applied once to June.
- **Networks and embeddings agree:** Spearman correlation of embedding
  cosine with log-lift, and mean overlap of the 10 nearest neighbours,
  each compared with 1,000 label permutations.
- **Number of user types:** the smallest k whose gap statistic is
  within one standard error of the maximum, provided its bootstrap
  Jaccard is at least 0.75 for every cluster; otherwise the result is
  reported as a continuum.

## 5. Leakage guards

The recommender uses its own training-only filters and its own
training-only community partition. A test fails if any recommender
code reads a pooled (January to June) file, and another fails if a
June interaction reaches any training statistic.

## 6. Descriptive counts known before the plan

| Month | Comment rows | Users (comments) |
|---|---|---|
| 2024-01 | 46,483,559 | 4,521,905 |
| 2024-02 | 42,453,175 | 4,406,763 |
| 2024-03 | 45,682,497 | 4,568,010 |
| 2024-04 | 43,923,936 | 4,503,347 |
| 2024-05 | 32,987,387 | 3,860,043 |
| 2024-06 | 41,114,082 | 4,559,616 |

May has about 25% fewer rows and 14% fewer users than the other
months, while the raw May dump is the same size as the others. The v0
extraction of May is therefore suspected to be incomplete; May is
being re-extracted from the raw dump before any analysis.

## 7. Deviations

None yet. Each entry: date, what changed, why, and which results it
affects.
