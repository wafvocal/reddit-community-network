# Analysis plan

Written and tagged (`analysis-plan-v1`) on 22 December 2026 and
amended twice (`analysis-plan-v2` and `analysis-plan-v3`, see
section 7) on 23 December 2026, each time before any network,
community, model or recommender result was computed on the real
data. Only descriptive counts (rows, users and subreddits per month)
had been computed; they are reported in section 6. Any later change is
logged in section 7 with its date and reason. Settings live in
`config/default.yaml`; this file says which of them are primary and
how each result will be judged.

## 1. Research questions

1. **RQ1. Structure.** Which groups of the 500 subreddits share
   more users than a degree-preserving null model (BiCM) predicts at a
   false discovery rate of 0.05, and are they stable across seeds,
   resolution and the six months?
2. **RQ2. Predictive validity of backbones.** Which backbone method
   (BiCM, noise-corrected, disparity, plain cosine, and the v0 inverted
   filter as a known-bad control), built only from earlier months,
   best predicts the new subreddits users join in the following month?
3. **RQ3. Gateways.** Which subreddits do users pass through when they
   join a new subreddit, once a null model for the size of each
   subreddit is accounted for?
4. **RQ4. Roles and flows.** Are the subreddits that bridge communities
   (high participation coefficient) also the gateways users move
   through?
5. **RQ5. Discovery.** Does a gateway-aware re-ranking raise the share
   of new subreddits found outside a user's usual communities, and at
   what cost in accuracy?
6. **RQ6. What drives joining.** In a learned model of who joins which
   subreddit next month, how much do validated structure (BiCM overlap,
   gateway edges, communities) and roles add beyond size and activity
   alone, and which signals matter most?

## 2. Data

Route A (docs/DATA.md): twelve monthly Parquet files, January to June <!-- prose-ok -->
2024, comments and submissions, limited to the 500 subreddits of the v0
member list. Checksums are in `data/MANIFEST.csv`. Users are replaced
by salted hashes before analysis. Bots are removed by a named list and
name rules, checked by hand on a sample of 50 accounts; the precision
of that check is reported.

## 3. Primary choices

| Decision | Primary | Sensitivity (reported, never selected) |
|---|---|---|
| Incidence | binary, comments and submissions | comments only |
| Users in the network | every non-bot user with at least one action | top 2% most active removed |
| Projection test | BiCM, one-tailed, Benjamini-Hochberg q = 0.05 | q = 0.01 |
| Edge weight | log(observed / expected shared users) | unweighted validated graph |
| Communities | Leiden (RB configuration), resolution 1.0, 20 seeds, consensus | resolution 0.75 and 1.25 |
| Roles | participation coefficient and within-community z | rank agreement across backbones |
| Time | pooled for RQ1; monthly for RQ1 stability | none |
| Backbone test (RQ2) | rolling origin: build on months up to t, predict joins in t+1, for t = February to May | each comparison backbone also built on pooled earlier months |
| Join | a user's first action in a subreddit in month t+1, with no action there in January to t (January is a burn-in month only) | joins with at least 2 actions |
| Backbone score | for a user and a candidate subreddit, the summed edge weight from the user's month-t subreddits | unweighted neighbour count |
| Backbone metrics | AUC and Recall@10 per origin month, paired bootstrap 95% CI over users | NDCG@10 |
| Gateway null (RQ3) | expected joins A to B = (users active in A at t) x (joins of B at t+1) / (users active at t), one-tailed Poisson test, Benjamini-Hochberg q = 0.05 | hypergeometric test |
| Gateway score | a subreddit's validated out-links into other communities, pooled over origins | per-origin counts |
| Recommender split | train Jan-Apr, tune May, test June | tune on April |
| Recommender users | at least 2 subreddits in training, active in June, at least one join | activity cuts 5, 11, 30 |
| Models | popularity, item kNN, EASE, RP3beta, equal tuning budget | none |
| Re-ranking | gateway-aware MMR, lambda chosen on May by the rule below | full lambda curve on June |
| Join model (RQ6) | LightGBM classifier of (user, candidate subreddit) pairs: does the user join the candidate in t+1? | logistic regression on the same features |
| Join-model candidates | per origin month, 200,000 sampled users; all subreddits they have not used from January to t | 100,000 users |
| Join-model features | structure: BiCM log-lift and gateway edge from the user's month-t subreddits, same-community share; roles: participation coefficient and z of the candidate; activity: candidate size and growth, user activity and breadth; every feature from months up to t only | none |
| Join-model split | train on origins February to April (joins in March to May), early stopping on a 10% user hold-out of those origins, test on origin May (joins in June) | test on origin April |
| Join-model ablation | full model against the same model without the structure and role features, same hyperparameters | none |
| Join-model explanation | SHAP values on the test origin, summarised by feature and by group (structure, roles, activity) | none |

## 4. Decision rules

- **Stable across months:** the ARI between a month's partition and
  the pooled partition falls within the range of within-month
  split-half ARI, for at least 4 of the 6 months.
- **One backbone predicts better than another:** the paired bootstrap
  95% interval of the AUC difference excludes zero after a Holm
  correction across all pairs, in at least 3 of the 4 origin months.
  The v0 inverted filter must rank last; if it does not, the test
  harness is checked before any result is reported.
- **A gateway edge exists:** its Benjamini-Hochberg adjusted p-value is
  below 0.05 and at least 20 users made that move.
- **Bridges are gateways:** Spearman correlation between participation
  coefficient and gateway score, with a 95% bootstrap interval over
  subreddits that excludes zero.
- **A model beats popularity:** the paired bootstrap 95% interval of
  the NDCG@10 difference excludes zero after a Holm correction.
- **Re-ranking lambda:** the largest lambda whose May NDCG@10 is within
  5% (relative) of lambda = 0. It is applied once to June.
- **Structure adds to the join model:** the paired bootstrap 95%
  interval (over users) of the AUC difference between the full and the
  ablated model excludes zero on the test origin. The share of mean
  absolute SHAP value held by each feature group is reported either
  way; SHAP is read as association within the model, not as cause.

## 5. Leakage guards

The recommender, the backbone test and the gateway test use only
months before the month they predict: each origin month t has its own
backbones and partition built from January to t. The recommender uses
its own training-only filters and partition. A test fails if any recommender
code reads a pooled (January to June) file, and another fails if a
June interaction reaches any training statistic.

## 6. Descriptive counts known before the plan

| Month | Comment rows | Users (comments) |
|---|---|---|
| 2024-01 | 46,483,559 | 4,521,905 |
| 2024-02 | 42,453,175 | 4,406,763 |
| 2024-03 | 45,682,497 | 4,568,010 |
| 2024-04 | 43,923,936 | 4,503,347 |
| 2024-05 (v0 file) | 32,987,387 | 3,860,043 |
| 2024-05 (rebuilt) | 42,244,296 | 4,439,510 |
| 2024-06 | 41,114,082 | 4,559,616 |

The v0 May comments file was found to be the first 32,987,387 rows of
the raw dump, identical for all 9.48 million user-subreddit pairs, and
to stop at 2024-05-25 02:20 UTC. May was rebuilt from the raw dump with
the same filters before any analysis (42,244,296 rows); every analysis
uses the rebuilt file. May submissions matched the dump exactly.

## 7. Deviations

- **23 December 2026 (`analysis-plan-v2`).** Before any result, the
  plan was refocused to raise novelty within a 4-day budget. Added:
  the predictive test of backbones (RQ2), validated gateways (RQ3), the
  link between roles and gateways (RQ4) and a gateway-aware re-ranking
  (RQ5). Moved to v2: Infomap, PPMI-SVD embeddings and topical axes,
  implicit ALS, user segmentation and the interactive explorer. Reason:
  those parts added rigour or breadth but no new finding, while the
  literature search found no time-split test of backbone methods and
  no null-model test of gateway subreddits on Reddit. Affects every
  result; none had been computed.
- **23 December 2026 (`analysis-plan-v3`).** Before any result, added
  an interpretable join-prediction model (RQ6): a LightGBM classifier
  with an ablation of the structure and role features and SHAP values.
  Reason: it measures how much the validated structure explains about
  joining beyond size and activity, which turns RQ2 and RQ3 into one
  learned, testable comparison. To stay within 4 days, the
  comments-only and April-tuning sensitivity runs are dropped and two
  buffers are used. Affects RQ6 only; no result had been computed.
- **24 December 2026.** Before any RQ2 result, the backbone test was
  limited to a random sample of 200,000 eligible users per origin
  month, the same size as the join model. Scoring every user would need
  dense matrices of about 4 million users by 500 subreddits per method.
  Eligible users were active at t and made at least one join in t + 1.
  The bootstrap intervals are over this sample.
- **24 December 2026.** The plan wording "share significantly more  <!-- prose-ok -->
  users" was changed to name the test level (false discovery rate
  0.05). The test itself is unchanged.
- **24 December 2026.** After the first origin month of RQ2 had run,
  a popularity baseline was added: each candidate scores its number of
  active users at t. In February, cosine and disparity, whose weights
  keep subreddit size, scored AUC 0.84 and 0.81 against 0.69 for BiCM.
  The baseline tests whether size alone explains that gap. It is
  reported as a separate family of five pairs with its own Holm
  correction; the planned family of ten pairs and its decision rule are
  unchanged. The user sample now uses its own random stream.
- **24 December 2026.** After the first run of RQ3, an activity null
  was added to the gateway test. Under the registered size null, 34% to
  38% of all subreddit pairs passed in every origin month and carried
  92% of all moves, because that null ignores that active users join
  more subreddits. The activity null spreads each user's own joins over
  subreddits by their share of all joins. Both nulls are reported. The
  join model uses the activity null for its gateway feature.
- **24 December 2026.** Before any RQ6 result, the join model was
  limited to every join plus 20 non-joins sampled uniformly per user,
  instead of all candidates (about 98 million pairs per origin). Uniform
  sampling of non-joins leaves the AUC unbiased; average precision
  depends on the sampling rate and is reported for comparison between
  models only. The AUC bootstrap uses 200 draws over users.
- **25 December 2026.** After the main results, the comments-only
  sensitivity run, dropped on 23 December, was reinstated because time
  allowed; it is reported with the other network checks. Four
  registered alternatives were not run: the backbone test on pooled
  earlier months, the unweighted neighbour score, per-origin gateway
  scores and April tuning for the recommenders. No main result depends
  on them. (Corrected on 25 December after audit 4: the recommender's
  activity cuts of 5, 11 and 30 actions were not run either.)
- **25 December 2026.** Before any RQ5 result, four details the plan
  left open were fixed. (1) Each stage scores a random sample of
  200,000 eligible users, as in the backbone test; models are fitted
  on all training users. (2) A user's home community is the community
  of the backbone built from the training months that holds most of
  the user's training subreddits. (3) Gateway MMR re-ranks the top 50
  candidates. Each pick maximises (1 - lambda) times the score scaled
  to 0 to 1, plus lambda times a discovery term. The discovery term is
  1 for a candidate outside the home community that a gateway edge
  from one of the user's subreddits leads to, minus 1 if a pick from
  the same community is already listed. (4) The re-ranker is applied
  to the model with the best May NDCG@10. Each tuned model gets six
  settings, the same budget for all.
- **24 December 2026 (logged on 25 December after audit 4).** After the
  first join-model result, test users who also appeared in the training
  origins were dropped, so the test measures users the model has never
  seen. This removed 11,970 of 200,000 test users and left 188,030; the
  AUC is reported on that set. The change was committed on 24 December
  (0668071) but not logged then.
- **25 December 2026 (logged after audit 4).** For the June test, each
  recommender is refitted on January to May with the setting chosen on
  May, and the re-ranker's backbone, partition and gateways are rebuilt
  from the same months. The plan named training on January to April
  only; refitting uses the last month before the test, as is usual for
  a time-split recommender test. The re-ranker's gateway edges use the
  activity null, the same as the join model.
