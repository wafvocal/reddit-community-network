# Integration review: seven additions to the 3-day rebuild

Reviewer stance: demanding methods reviewer (network science,
recommender systems, statistics). No repository file was changed.

Read for this review: `docs/schedule_tasks.csv`, `config/default.yaml`,
`docs/AUDIT_RUBRIC.md`, `docs/DATA.md`, `data/sources.yaml`,
`README.md`, `docs/VISUAL_STYLE.md`, `docs/audit/methods_audit.md`,
`docs/audit/literature.md`, `redditnet/*.py`, `tests/*.py`,
`pyproject.toml`, `data/raw/route_a/MANIFEST.csv`.

Evidence labels:

- **CONFIRMED**: checked in the repo files, or by arithmetic in this
  session.
- **PLAUSIBLE**: from memory of the library or paper. Check it before
  relying on it. The bare `python` here has none of the scientific
  libraries installed (CONFIRMED: `NEMtropy`, `bicm`, `infomap`,
  `implicit`, `leidenalg`, `igraph`, `polars` and `graph_tool` were all
  missing). So no install or wheel claim below has been tested.

Scales in the scorecard: **value and feasibility** are scored 5 =
best. **Risk, cost and dependency** are scored 5 = worst: most error
prone, most hours, most upstream steps that must be finished first.

---

## 0. Verdict in one paragraph

Six of the seven additions fit, but only after one design decision
that the current plan does not make: **the BiCM-validated projection
becomes the primary network, and every downstream method (Leiden,
Infomap, roles, monthly stability, the explorer) reads the same
lift-weighted BiCM backbone.** Disparity and noise-corrected backbones
become sensitivity runs. Semantic axes (part of addition 4) and
implicit ALS (part of addition 6) move to v2. The interactive explorer
ships last and slips to v1.1 if day 5 overruns. With these cuts the
work is **50 hours (5 days of 10 h)** with about 2 hours of slack. That
is tight, and the slack is not enough for a bad day. The largest
single risk is not compute. It is that, with millions of users, the
BiCM test finds almost every positively associated pair significant,
so the "backbone" is nearly complete and Infomap and the roles lose
meaning unless edges are weighted by effect size (section D1).

---

## A. Scorecard per addition

| # | Addition | Sci. value | Biz. value | Feasible here | Risk of error | Cost (h) | Dependency | Verdict |
|---|---|---|---|---|---|---|---|---|
| 1 | BiCM / SDSM backbone with BH-FDR, as primary | 5 | 3 | 4 | 4 | 3.0 (cost 3) | 2 (needs incidence only; everything else depends on it) | **Adopt as primary** |
| 2 | Infomap + ARI/NMI vs Leiden | 3 | 1 | 4 | 3 | 1.0 (1) | 3 (backbone, Leiden) | **Adopt as sensitivity** |
| 3 | Node roles (P, z; Guimerà & Amaral 2005) | 4 | 4 | 5 | 2 | 1.0 (1) | 3 (backbone, consensus partition) | **Adopt; replaces betweenness** |
| 4a | PPMI + truncated SVD embeddings, compared with the network | 3 | 3 | 5 | 2 | 1.5 (2) | 1 (incidence only) | **Adopt, reduced** |
| 4b | Semantic axes (Waller & Anderson 2021 style) | 2 here (4 with the full universe) | 2 | 2 | 5 (ethics, seed availability) | 2.5 (3) | 2 | **Move to v2** |
| 5 | Monthly stability + alluvial | 4 | 3 | 4 | 3 (May data, seed noise) | 3.0 (3) | 4 (BiCM, Leiden, alignment) | **Adopt** |
| 6a | RP3beta | 3 | 4 | 5 | 1 | 0.75 (1) | 2 (split) | **Adopt** |
| 6b | Implicit ALS | 2 (with 500 items, EASE is the stronger linear model) | 3 | 3 (wheel uncertain) | 3 | 1.5 (2) | 2 | **Move to v2** |
| 6c | Community-aware re-ranking for discovery | 4 | 5 | 4 | 4 (leakage, target definition) | 2.5 (3) | 5 (split, train-only partition, base recommenders) | **Adopt, with a train-only partition** |
| 7 | Interactive HTML explorer | 1 | 4 (portfolio) | 4 | 3 (privacy, time sink) | 2.5 to 3 (3) | 5 (needs final results) | **Adopt last; v1.1 if day 5 overruns** |

Notes on the scores:

- **1 (BiCM).** Feasible because the BiCM has one multiplier per
  distinct degree, not per node. User degrees in a 500-subreddit
  universe lie in 1..500, so the fit has at most 500 + 500 unknowns
  however many users there are (CONFIRMED by construction; NEMtropy
  and the `bicm` package both exploit this, PLAUSIBLE). The risk score
  is high for a different reason (D1, D2): p-value approximations and
  a near-complete backbone.
- **3 (roles).** High business value: "connector" subreddits (high
  participation coefficient) are the natural cross-promotion and
  onboarding bridges. Guimerà & Amaral's role thresholds (z = 2.5 and
  the P cut points) were set on metabolic networks. Report P and z as
  continuous values and show the cut lines for reference only.
- **4a (embeddings).** Value is capped by circularity: PPMI is a
  transform of the same co-occurrence counts that the BiCM tests.
  Levy & Goldberg (2014, NeurIPS) showed that skip-gram with negative
  sampling implicitly factorises a shifted PMI matrix, which justifies
  PPMI + SVD as a stand-in for community2vec. Agreement with the
  network is therefore expected and is not a finding on its own
  (section C4).
- **6c (re-ranking).** This is the best link between the network half
  and the recommender half, and so the most valuable addition for the
  business story. It is also the most leakage-prone (section B6).

---

## B. Clashes and conflicts

### B1. Which backbone is primary (Critical for the plan)

- `config/default.yaml` says
  `backbones: [disparity, noise_corrected]  # sdsm deferred to v2`
  (CONFIRMED). The README's RQ1 promises "a degree-preserving null
  model" (CONFIRMED), which neither disparity nor noise-corrected
  provides: both are unipartite nulls on the projected graph and do
  not condition on user degrees. Addition 1 resolves the
  contradiction, but the config, README and schedule must change
  together.
- **Resolution:** primary = BiCM-validated projection. Sensitivity =
  noise-corrected (Coscia & Neffke 2017) and the corrected disparity
  filter (Serrano et al. 2009). The disparity filter is kept mainly as
  the v0-continuity comparison: it shows what fixing the inverted test
  (N1) does.

### B2. BiCM vs SDSM are the same null in practice (redundancy and a naming conflict)

- Neal, Domagalski & Sagan (2021, Sci Rep) compared estimators of the
  SDSM edge probabilities and recommended the BiCM. The R `backbone`
  package uses BiCM probabilities for `sdsm()` by default from v2
  (PLAUSIBLE). So "BiCM / SDSM" is one method with two names, not two
  backbones.
- One real difference: Saracco et al. (2017) test one tail
  (over-representation). `backbone::sdsm` tests both tails and can
  return negative (avoidance) edges (PLAUSIBLE). **Declare:**
  one-tailed upper test, positive edges only. Cite both lineages and
  call it "BiCM-validated projection (equivalent to SDSM with BiCM
  probabilities)".

### B3. Binary vs count incidence

- BiCM is a model of **binary** bipartite graphs. Counts need a
  weighted bipartite model (BiWCM and related models), which is out of
  scope. So BiCM forces binary incidence. The config already says
  `incidence: binary` (CONFIRMED), so the network is consistent.
- Disparity and noise-corrected take a **weighted projection**. Their
  input must be the co-occurrence count of the same binary incidence
  (number of shared users), not cosine and not comment counts.
  Otherwise the sensitivity runs differ from the primary in two ways
  at once (weighting and null), and differences cannot be attributed.
- Recommenders: use the same binary user-item history (item in history
  if active in any training month). Counts would only enter iALS as
  confidence, which is now v2. Segmentation features (volume) are the
  only place where counts are used. Say so.
- Comments and submissions: primary = union of both, binary.
  Comments-only = one sensitivity row. Submissions-only is dropped: at
  about 2.4M rows a month, most users will have degree 1.

### B4. Monthly vs pooled networks

- The pooled Jan–Jun network answers RQ1. Six monthly networks answer
  RQ2a. The two must use **the same pipeline with the same declared
  parameters** (binary, BiCM, the same q, the same edge weight,
  Leiden at the same gamma). Otherwise "instability" is confounded
  with a parameter change.
- Pooled binary incidence ("active in any month") is denser than any
  monthly one. Significance depends on N: months with fewer users
  produce fewer validated edges by power alone, which looks like
  instability. Mitigation in D4.

### B5. Recommender split vs the pooled analysis (Critical: leakage)

The existing plan builds communities, bot flags and activity filters
on day 1 from all six months, and only then splits by month on day 2.
Anything computed on the pooled data and then used by the
recommender carries June information into training:

| Object | Built on | Used by the recommender? | Leak? |
|---|---|---|---|
| Pooled consensus partition (Jan–Jun) | all months | by re-ranking (6c) if reused | **Yes** |
| Activity filter (`min_interactions: 11`) | all months | defines the evaluated users | **Yes** (selection on the future) |
| Top-2% flag | all months | sensitivity run | **Yes** |
| Bot list by name rule | names only | user filter | No |
| Bot list by volume | all months | user filter | Mild; compute on train months |
| Popularity, kNN, EASE, RP3beta | `train` in config | scoring | No, if fitted on train only |

**Resolution:** two explicit artefacts.
`results/partition_pooled.csv` (descriptive, RQ1 and RQ2) and
`results/partition_train.csv` (Jan–Apr for tuning on May, refit
Jan–May for the June test), used only by the recommender. A test
asserts that the recommender module never opens the pooled file and
that every user filter used in evaluation is computed from training
months.

### B6. Re-ranking leaks test-month communities

Even with B5, re-ranking can leak in two quieter ways:

1. Choosing the diversity weight lambda by looking at June. Tune it on
   May with a rule declared in advance (E2), then apply it once to
   June.
2. Defining "out-of-community" relative to the user's June activity.
   The user's home communities must come from training history only.

### B7. Universe fixed by the member list vs embeddings that need the long tail

- Route A is limited to the 500 v0 subreddits, all with 1.8M to 67M
  members (CONFIRMED in methods_audit D4). Waller & Anderson (2021)
  trained community2vec on about 10,000 communities and needed seed
  pairs spread across the space. With 500 general, mostly large
  subreddits, the embedding space has few dimensions of real variety,
  and many seed communities for gender, age or partisan axes are not
  in the universe. Also, user context vectors are truncated to these
  500, the same bias as D4 in the v0 audit.
- **Resolution:** embeddings stay, framed as "a dense representation
  of the same 500-node co-participation, used to check what the
  backbone discards". Semantic axes move to v2 with route B or C data
  and an ethics review (D7).

### B8. Backbone consumed by roles and Infomap

- Guimerà & Amaral roles are defined relative to a partition **and**
  a graph. If roles are computed on the disparity backbone and the
  partition comes from the BiCM backbone, P and z mix two graphs.
  Declare: roles use the primary graph and the primary consensus
  partition. Report role stability across the sensitivity backbones
  as one column (Spearman of P).
- Infomap must run on the **same weighted primary graph** as Leiden
  for the ARI/NMI to compare algorithms and not inputs.

### B9. The activity threshold `min_interactions: 11` is a v0 artefact

The value 11 is the mapclassify head/tail break of 10.78 that the v0
audit (P3) says to drop (CONFIRMED). It is now a config default. Under
BiCM the network needs no activity filter at all: the null conditions
on user degree, so heavy and light users are handled by the model.
Declare: network = all non-bot users with at least one action;
segmentation and recommender = at least 2 distinct subreddits in the
training window (the minimum that carries co-membership
information), with {5, 11, 30} interactions as the sensitivity sweep.

### B10. The audit rubric's day-1 check is too weak for the new design

"Leiden modularity beats the null" (`AUDIT_RUBRIC.md`) will pass
almost surely on any real network. Replace it with: the BiCM fit
reproduces both degree sequences (maximum absolute error below 1e-6);
the BH count is stable when the p-value approximation changes (D2);
and the partition's ARI across seeds is reported.

---

## C. Redundancies

| # | Overlap | What to keep | What to cut or merge |
|---|---|---|---|
| C1 | Three backbones (BiCM, NC, disparity) and an alpha grid | BiCM primary at q = 0.05; one sensitivity row at q = 0.01 | NC at one setting only; disparity at alpha = 0.05 only (v0 comparison). No alpha sweep for disparity; it adds rows, not insight |
| C2 | BiCM vs SDSM | one method, both names cited (B2) | separate SDSM code |
| C3 | Infomap vs consensus Leiden | both, but for different questions: seeds and gamma test Leiden's own stability; Infomap tests the choice of objective (modularity vs map equation) | the third Leiden resolution can go if time is short (keep 0.75 and 1.25 as the sweep around 1.0) |
| C4 | Embedding cosine vs projection cosine vs BiCM lift | embeddings as one comparison: Spearman of embedding cosine with log-lift over all pairs, plus k-NN overlap (k = 10) | any separate "projection cosine" analysis; v0's cosine is replaced by lift |
| C5 | Roles vs betweenness "bridges" | participation coefficient as the bridge measure | betweenness. On a dense validated graph with similarity weights it needs a distance transform (Opsahl et al. 2010) and adds a forking path. Drop it, or keep one appendix row with distance = 1 / log-lift |
| C6 | Five recommenders (popularity, item kNN, EASE, RP3beta, iALS) | popularity, item kNN, EASE, RP3beta | iALS to v2. With 500 items, EASE is a closed-form 500 x 500 solve and is the strong linear baseline (Steck 2019). RP3beta stays because it is a graph random-walk model (Paudel et al. 2017, ACM TiiS), so it links to the network theme, and it costs under an hour |
| C7 | Segmentation (existing) vs roles vs embeddings | all three, but each answers a different unit: users (segments), subreddits in the graph (roles), subreddits in a dense space (embeddings) | do not add a fourth: no user embeddings, no topical NMF in v1 |
| C8 | Figure catalog: 13 figures + roles + alluvial + embeddings + Pareto | about 12 main figures, the rest in an appendix | merge fig 1 and 2 (CCDF and Lorenz as two panels); show the backbone comparison as one small-multiple figure |

---

## D. Weaknesses, gaps and loopholes

### Statistical

**D1. Everything is significant at this N (Critical).** With millions
of users, the expected co-occurrence E_ij of two large subreddits is in
the tens of thousands or more. Under a roughly normal approximation,
the z-score of a pair with observed V_ij = (1 + d) E_ij is about
d sqrt(E_ij). With E = 100,000 and a lift of only 5% (d = 0.05),
z ≈ 15.8 (CONFIRMED arithmetic). So BH at q = 0.05 will validate
nearly every positively associated pair, and the backbone may hold a
large share of the 124,750 pairs. Consequences: Leiden still works,
but Infomap may return one module, P values drift toward 1, and "the
backbone" no longer means sparse. **Fix, declared in advance:**
validated edges carry weight w_ij = log(V_ij / E_ij), the log-lift
under the BiCM. Community detection, roles and the explorer use the
weighted graph. Report the edge count and the lift distribution of
validated edges. Do not add a post hoc minimum-lift threshold to make
the graph sparser; if one is wanted, declare it now (for example,
lift ≥ 1.5 as a sensitivity row, not the primary).

**D2. p-value computation (Major).** Under the BiCM, V_ij is a sum of
independent Bernoulli variables, one per user (Poisson-binomial). An
exact PMF over millions of users for 124,750 pairs is not feasible.
With users grouped into at most 500 degree classes, V_ij is a sum of at
most 500 binomials, which helps but is still not cheap for an exact
upper tail at V in the millions. Use the normal approximation with a
skewness correction (the refined normal approximation; Hong 2013,
Computational Statistics & Data Analysis, compares it with the exact
DFT-CF method) and compute log p-values (for example via `scipy.stats.norm.logsf`) so that values below 1e-308 do not
underflow to ties at zero. Only accuracy near the BH cut-off matters.
Verify by computing exact p-values (DFT-CF) for about 200 pairs whose
approximate p-value is near the cut-off, and report the agreement.
The `bicm` Python package offers Poisson, Poisson-binomial, normal and
refined normal approximations (PLAUSIBLE: check the `approx_method`
argument name before writing code against it).

**D3. Garden of forking paths (Major).** The grid as planned: 3
backbones x alpha levels x 3 gammas x 20 seeds x 2 algorithms x 6
months x comments-or-all x top-2% on or off x 3 activity cuts. That
is hundreds of cells. Picking the "cleanest" one for the headline is
the classic researcher degree of freedom. Fix: the analysis plan in
E2 fixes the primary cell before the network is built. Every other
cell is reported in one robustness table, all rows shown, with no
selection. **Never pick a backbone or gamma by modularity, number of
communities or how good a figure looks.**

**D4. Monthly stability has no noise floor (Major).** An ARI of 0.6
between January and February means nothing without the ARI between
two Leiden seeds in the same month, and between two random halves of
the same month's users. Report three numbers: within-month seed ARI,
within-month split-half ARI (a user bootstrap), and between-month
ARI. "Stable" means the between-month value falls inside the
split-half range. Also align each month's communities to the pooled
reference partition (Hungarian matching on Jaccard overlap), not
month to month in a chain, so that label drift does not accumulate in
the alluvial figure.

**D5. Multiplicity outside the backbone.** Recommender comparisons
(4 models plus the re-ranker against the best baseline): paired
bootstrap with Holm. Segment profiling (features x segments): BH.
Monthly ARI and role tables are descriptive: no p-values, intervals
only. Say this in the plan, so a grader does not ask for tests the
design does not need.

### Data (route A)

**D6. May may be incomplete (Major, PLAUSIBLE).** The May comments file
is 384.7 MB against a mean of 512.6 MB for the other five months, 75%
of the typical size (CONFIRMED from `data/sources.yaml`). May
submissions are normal size. Either May had less activity, or the
extract is missing days. A missing week would show up as fewer users
and fewer validated edges in May, and the plan would read it as
community change. It also affects tuning, since May is the validation
month. **First hour of day 1:** row and distinct-user counts per month
and kind. If May comments are more than 15% below the others, the
paper says so. Stability uses user-normalised measures, and
validation-month tuning is checked against April as a second
validation month in one sensitivity run.

**D7. Other route A limits.**

- No post IDs: duplicates cannot be detected. Report it as a
  limitation, not a check.
- No timestamps within a month: the split is month-level. "Discovery"
  means "first active in June, not active in January to May". It
  cannot be time-ordered within June.
- Member-list universe (D4 in the v0 audit): every user degree is
  truncated to these 500. The BiCM conditions on the truncated
  degree. State it in the methods: "significant relative to activity
  within the 500 studied subreddits".
- Bots: only names and volume are available, no text and no
  timing. Use name rules plus a volume flag computed on training
  months, a manual check of the top 50 accounts, and report the
  precision of the check. The behavioural flags in the v0 audit (D5)
  need route B.

### Evaluation

**D8. The discovery target needs exact definitions.**

- Positives for user u in June: subreddits with any activity in June
  and none in the training window (Jan–May at refit).
- Evaluated users: active in training (at least 2 distinct
  subreddits), active in June, with at least one positive. Report the
  share of users kept at each step. Most users will have no new
  subreddit in June, and the evaluated group over-represents
  explorers. Say so.
- Cold users (no training history) are reported separately with
  popularity only, or excluded and counted.
- Candidates: all 500 minus the user's training history, the same set
  for every model, no sampled negatives (Krichene & Rendle 2020).
- Bucket results by history size (1, 2–4, 5–19, 20+), as the v0
  audit protocol already asks.

**D9. Popularity bias is expected to dominate.** In a universe of 500
very large subreddits, popularity is a strong baseline. A result where
EASE beats popularity by a small margin, or not at all, is a valid
finding. Re-ranking must be judged on a declared trade-off, not on
novelty alone:

- Accuracy: NDCG@10 and Recall@10.
- Discovery: novelty (mean self-information, -log2 of training
  popularity), out-of-community hit rate (hits in communities the user
  was not active in during training), and catalogue coverage.
- Show the full Pareto curve over lambda on June, with the
  May-selected lambda marked.

### Ethics

**D10. Semantic axes (Major).** Waller & Anderson's axes (age, gender,
partisanship) score communities, not users. On Reddit data, a
portfolio project that publishes gender or partisan scores, even at
community level, invites misuse (inferring traits of users from
their community lists) and stereotyping. Reddit's Data API terms also
restrict profiling (PLAUSIBLE, check the current text). The universe
problem (B7) means the axes would also be weakly validated. Move them
to v2. If one axis is kept for demonstration, use a non-sensitive
one, community level only, never joined back to any user, with its
seed pairs listed and a held-out validation.

**D11. Explorer privacy.** Only subreddit-level aggregates: node size,
community, P and z, lift and shared-user counts per validated edge.
No usernames, no hashes, no per-user rows, no segment membership. All
500 subreddits are large, so small-cell risk is low. Still, suppress
any edge with fewer than 100 shared users and round counts to 2
significant figures. The README notes that the aggregates come from
data later subject to the July 2026 takedown request (DATA.md). Your
adviser should confirm that publishing derived aggregates is
acceptable (PLAUSIBLE that it is; not legal advice).

### Reproducibility

**D12. Determinism.**

- Leiden: `leidenalg` takes a `seed` argument. Fix the seed list in
  config.
- Infomap: pass `seed` and `num_trials`, and run single-threaded
  (PLAUSIBLE that multi-trial OpenMP runs can change results).
- BiCM: a deterministic solver if the initial guess is
  degree-based, not random. Store the solution vector and the maximum
  degree error.
- Truncated SVD: fix `random_state`. SVD signs are arbitrary: fix
  each component's sign (for example, largest-magnitude loading
  positive).
- Salt: authors are hashed with a salt from `REDDITNET_SALT`
  (CONFIRMED in config). Results do not depend on the salt, but the
  bot list and any user-level output do. Record the salt's SHA-256 in
  the run log, never the salt.
- Pin exact versions (`requirements.txt` from a working environment).

### Compute (16 GB RAM, Windows, Python 3.12)

**D13. Loading.** About 46M comment rows a month, roughly 290M rows
over six months with strings (data facts given). Do not concatenate
raw rows. For each month, aggregate to unique (author, subreddit)
pairs with a count, map authors to a global integer id, and write a
compact Parquet. Then build one CSR matrix (users x 500, int32
indices). At tens of millions of non-zeros this is under 1 GB
(PLAUSIBLE; depends on the unique pair count).

**D14. Co-occurrence.** B^T B for 500 columns: do it in chunks of
about 200,000 users, each turned into a dense float32 block and
multiplied with BLAS. The cost is about N x 500^2 flops (7.5e11 for
3M users), minutes on a laptop. `scipy` sparse-times-sparse costs the
sum of the squared user degrees and can be slower. Either is
feasible.

**D15. BiCM fit and p-values.** The fit is a fixed-point iteration on
at most 1,000 class multipliers, under a second once degrees are
grouped. p-values for 124,750 pairs: each needs a mean, variance and
third moment summed over at most 500 user-degree classes, so about 6e7
operations in total. Seconds in NumPy. The exact check on 200 pairs
(D2) is the slow part: budget 20 minutes. **Conclusion: BiCM on 500 x
millions is feasible on this laptop because the null reduces to
degree classes.** Implementing the grouped fit in NumPy (about 40
lines) and cross-checking it against NEMtropy on a 50,000-user
subsample is safer than depending on NEMtropy for the full run.

**D16. Library installs on Windows (all PLAUSIBLE, test in hour 1).**

| Library | Expected on Windows, Python 3.12 | Fallback |
|---|---|---|
| `leidenalg`, `igraph` | wheels on PyPI | none needed |
| `infomap` | wheels on PyPI | conda-forge; or drop to v2 |
| `NEMtropy` | pure Python on `numba`; numba has Windows wheels for 3.12 | own NumPy BiCM (D15) |
| `bicm` | pure Python | own NumPy BiCM |
| `implicit` | wheels uncertain on Windows | v2 (already cut) |
| `graph-tool` (nested SBM) | no native Windows wheels; conda on Linux/macOS, WSL or Docker | stays out; Infomap is the Windows-friendly second method |

---

## E. Resolved, integrated design

### E1. Primary and sensitivity choices

| Decision | Primary (declared) | Sensitivity (reported, never selected) |
|---|---|---|
| Incidence | binary, comments + submissions, pooled Jan–Jun | comments only |
| Users in the network | all non-bot users with ≥ 1 action | top 2% removed (v0 comparison) |
| Projection test | BiCM, one-tailed, BH q = 0.05, log p-values with the refined normal approximation | q = 0.01 |
| Edge weight | log(V / E) on validated edges | unweighted validated graph |
| Comparison backbones | none | noise-corrected (one setting); corrected disparity alpha = 0.05 on shared-user counts |
| Communities | Leiden, RBConfiguration, gamma = 1.0, 20 seeds, consensus | gamma 0.75 and 1.25; Infomap (seeded, 20 trials) |
| Roles | P and z on the primary graph and partition | Spearman of P across the two comparison backbones |
| Time | pooled | six monthly networks, same pipeline |
| Recommender population | ≥ 2 distinct subreddits in train, active in June, ≥ 1 positive | activity cuts 5, 11, 30 |
| Models | popularity, item kNN, EASE, RP3beta; equal tuning budget on May | — |
| Re-ranking | community-aware MMR-style with lambda chosen on May by rule | full lambda curve on June |
| Embeddings | PPMI (context smoothing 0.75) + truncated SVD, d = 64 | d = 32, 128 |

### E2. Pre-registration-style analysis plan

Write `docs/ANALYSIS_PLAN.md` and commit it, with a tag such as
`plan-v1`, **before** any network or recommender result is computed
on real data. Descriptive counts (rows, users, degree distributions)
may be computed first; they are needed to set the plan. The plan
holds:

1. The research questions (README RQ1 to RQ3), with RQ2 split into
   (a) seeds and resolution, (b) algorithm, (c) backbone, (d) months.
2. Every primary choice in E1, with its reason in one line.
3. Decision rules, written before results:
   - "Communities are stable across months" if the between-month ARI
     to the pooled partition falls within the within-month split-half
     ARI range for at least 4 of 6 months.
   - "Infomap agrees with Leiden" if NMI ≥ 0.5. If Infomap returns one
     module, report that and do not tune Markov time to force a split.
   - "A model beats popularity" if the paired bootstrap 95% CI of the
     NDCG@10 difference excludes zero after Holm correction.
   - Re-ranking lambda: the largest lambda on May whose NDCG@10 is
     within 5% (relative) of lambda = 0. Applied once to June.
   - Embedding agreement: Spearman of embedding cosine with log-lift,
     and mean 10-NN overlap, both with a permutation null (1,000
     shuffles of node labels).
4. The robustness table layout (rows fixed now).
5. A "Deviations" section, empty at the start, where any later change
   is logged with date and reason.

### E3. Dropped, merged, moved to v2

- **Dropped:** betweenness "gatekeepers"; SDSM as separate code;
  disparity alpha sweep; submissions-only incidence; the
  `min_interactions: 11` default (B9).
- **Merged:** BiCM = SDSM (B2); CCDF and Lorenz into one figure;
  backbone comparison into one small-multiple figure.
- **v2:** semantic axes; implicit ALS and BPR; nested SBM; whole-
  pipeline null (sampling bipartite graphs from the BiCM and rerunning
  Leiden); the activity-ranked or 1,000-subreddit universe (needs
  route B); user embeddings or topical NMF; ProbS/HeatS.

### E4. Order of operations

```
0  wheel smoke test, pins, month row counts (May check)
1  load -> per-month (user_id, sub, n) -> bots -> flow table
2  ANALYSIS_PLAN.md committed and tagged
3  binary incidence -> co-occurrence -> BiCM -> BH -> log-lift graph
4  NC and disparity (sensitivity) on the same shared-user counts
5  Leiden consensus (pooled) -> Infomap -> roles
6  monthly: 6 x (BiCM -> Leiden) -> alignment -> alluvial
7  embeddings vs log-lift (needs only step 3 counts)
8  split -> train-only filters and train-only partition
9  popularity, kNN, EASE, RP3beta -> June test
10 re-ranking: lambda on May -> June Pareto
11 segmentation; sensitivity runs
12 robustness table, figures, number audit
13 report, README, explorer export (from results/ only), release
```

### E5. Revised hour budget (5 days x 10 h)

Day 1: data and the primary network

| Task | h |
|---|---|
| Pins, pre-commit, wheel smoke test (leidenalg, infomap, NEMtropy) | 0.75 |
| Month row and user counts; May check; MANIFEST check | 0.5 |
| Loader: per-month aggregation, integer ids, salted hashes, tests | 1.25 |
| Bots (name rules, volume flag, 50-account check); flow table | 1.25 |
| ANALYSIS_PLAN.md, commit and tag | 1.0 |
| Incidence, chunked co-occurrence, tests | 0.75 |
| BiCM grouped fit, log p-values, BH, log-lift; tests; NEMtropy subsample check; exact check near the cut-off | 3.0 |
| Heavy tails (discrete fit) and Lorenz, one figure | 0.75 |
| Audit 1 | 0.75 |
| **Total** | **10.0** |

Day 2: communities, roles, months

| Task | h |
|---|---|
| Fix audit 1 findings | 0.75 |
| NC and disparity on shared-user counts; comparison table | 0.75 |
| Leiden 3 gammas x 20 seeds, consensus, seed ARI | 1.25 |
| Infomap and the agreement matrix | 0.75 |
| Roles (P, z), z-P figure | 1.0 |
| Six monthly networks, alignment, split-half floor | 2.0 |
| Alluvial figure | 1.0 |
| Community-ordered matrix and meta-graph | 0.75 |
| Audit 2 | 1.5 |
| Buffer | 0.25 |
| **Total** | **10.0** |

Day 3: users and recommenders

| Task | h |
|---|---|
| Fix audit 2 findings | 0.75 |
| Split, train-only filters, train-only partition, leakage tests | 1.5 |
| Popularity, item kNN, EASE, RP3beta; tuning on May | 2.0 |
| June test: NDCG, Recall, coverage, bootstrap CIs, Holm, forest plot | 1.25 |
| Segmentation: k scan, bootstrap Jaccard, profile figure | 2.5 |
| Audit 3 | 1.5 |
| Buffer | 0.5 |
| **Total** | **10.0** |

Day 4: discovery, embeddings, robustness

| Task | h |
|---|---|
| Fix audit 3 findings | 0.75 |
| Community-aware re-ranking; novelty and out-of-community metrics; lambda on May | 2.0 |
| Pareto figure on June | 0.5 |
| Embeddings (PPMI, SVD), agreement with log-lift, permutation null, UMAP panel | 1.5 |
| Sensitivity runs (top 2%, comments only, activity cuts, April as validation) | 1.5 |
| Robustness table and backbone small multiples | 1.0 |
| Results registry: every number written to `results/` | 0.75 |
| Audit 4 | 1.5 |
| Buffer | 0.5 |
| **Total** | **10.0** |

Day 5: report, release, explorer

| Task | h |
|---|---|
| Fix audit 4 findings | 0.75 |
| main.ipynb report | 3.0 |
| README, CITATION.cff, LICENSE | 0.75 |
| Number audit and prose pass | 1.0 |
| Audit 5: two independent reviews, clean-clone rerun, tag v1.0 | 1.75 |
| Explorer: JSON export from `results/`, single HTML page, precomputed layout, privacy checks | 2.5 |
| Buffer | 0.25 |
| **Total** | **10.0** |

**Total 50 h, with 1.75 h of buffer.** The explorer is last on
purpose: if anything slips, tag v1.0 without it and ship it as v1.1
the next day. The cut order if a day overruns: (1) explorer to v1.1,
(2) Infomap, (3) third Leiden gamma, (4) embeddings UMAP panel, (5)
the April-as-validation sensitivity. Do not cut the analysis plan,
the leakage tests or the audits.

On realism: five consecutive 10-hour days is a heavy pace. The BiCM
day carries most of the technical risk, and its 3 hours assume the
grouped fit is written by hand and the exact check passes on the first
attempt. A realistic estimate with normal friction is 55 to 60 hours.
Budget a sixth half-day, or accept the cut order above.

---

## F. Top 15 risks and mitigations

| # | Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|---|
| 1 | BiCM validates nearly every positive pair (D1) | High | High | log-lift edge weights declared in the plan; report density; no post hoc lift cut |
| 2 | June leaks into the recommender via the pooled partition or pooled filters (B5, B6) | High if not guarded | Critical | two partition files; train-only filters; a test that fails if the recommender reads pooled artefacts |
| 3 | Post hoc choice of backbone or gamma (D3) | Medium | High | ANALYSIS_PLAN.md tagged before results; full robustness table |
| 4 | May comments incomplete (D6) | Medium | High | row and user counts in hour 1; state it; April as second validation month |
| 5 | p-value underflow or a poor tail approximation (D2) | Medium | High | log p-values; exact DFT-CF check on 200 pairs near the cut-off |
| 6 | Windows install failures (D16) | Medium | Medium | smoke test in hour 1; own NumPy BiCM; Infomap and iALS can drop |
| 7 | Memory blow-up from raw rows (D13) | Medium | Medium | per-month aggregation to integer ids before any join |
| 8 | Infomap returns one module on the weighted dense graph | Medium | Low | declared rule: report, do not tune Markov time |
| 9 | Monthly "instability" is seed noise or user-count effects (D4) | High | Medium | seed and split-half floors; align to the pooled reference |
| 10 | Popularity beats every model; re-ranking gains are novelty only (D9) | Medium | Medium | declared trade-off rule; Pareto curve; report a null result as a result |
| 11 | Semantic axes create ethics problems (D10) | High if kept | High | moved to v2 |
| 12 | Explorer exposes user-level data or runs over time (D11) | Low | High | aggregates only; small-edge suppression; built from `results/`; last in the order |
| 13 | Bots remain without timing or text signals (D7) | Medium | Medium | name rules, train-month volume flag, manual check with precision reported; sensitivity without the top 2% |
| 14 | Novelty is overstated | Medium | Medium | frame as a rigorous replication and extension of Olson & Neal (2015, PeerJ CS) and Waller & Anderson (2021); the new part is the validated backbone with monthly stability linked to a temporal discovery evaluation |
| 15 | Schedule overrun from 10-hour days | High | Medium | the cut order in E5; the explorer is designed to slip to v1.1 |

---

## G. Files the author needs to change (no file was changed in this review)

- `config/default.yaml`: `network.backbones` becomes
  `primary: bicm`, `sensitivity: [noise_corrected, disparity]`; add
  `edge_weight: log_lift`, `bh_q: 0.05`, `tail: upper`; replace
  `min_interactions: 11` (B9); add `infomap: {trials: 20}`,
  `embeddings: {dim: 64, cds: 0.75}`, `rerank: {lambda_grid, rule}`.
- `README.md`: the backbone row of the v0-to-v1 table; the RQ2 split;
  the plan length (5 days); the note that SDSM is no longer deferred.
- `docs/schedule_tasks.csv`: replace with the E5 tables.
- `docs/AUDIT_RUBRIC.md`: 5 audit days; replace the day-1 check (B10);
  add the leakage test from B5 to the day-3 audit.
- `docs/VISUAL_STYLE.md`: add the z-P role plane and the re-ranking
  Pareto plot; merge figures 1 and 2 (C8).
- New: `docs/ANALYSIS_PLAN.md` (E2).
