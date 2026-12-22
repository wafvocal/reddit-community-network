# Research-Grade Standards for a Reddit CSS / Network-Science / ML Project

Audit reference, compiled 2026-12-22. Every source in the list at the end was found during this research session.

**Status labels**
- **VERIFIED**: the primary text (or the checklist itself) was read this session.
- **PARTIAL**: the paper's existence and bibliographic details were confirmed, but only abstracts or secondary summaries were read.
- **UNVERIFIED**: general practice or recollection that was not confirmed against a source this session.

Bracketed tags such as [REFORMS 6b] point to the source list in Section E.

---

## A. What peer reviewers look for

### A.0 How reviewers actually work
- They judge whether the work is technically sound and whether the conclusions follow from the data. PLOS ONE does not judge perceived importance [PLOS-C]. Nature-family reviewers weigh technical quality together with likely impact on the literature [NAT].
- A review report usually opens with a short summary and an overall verdict, then lists numbered major concerns (methods, analysis) and minor ones (figures, unclear text) [SN-PR]. Organise the paper and its rebuttal so each likely concern has an obvious answer.
- Reviewers use venue checklists as evidence. NeurIPS reviewers are told to use the checklist as one input to their evaluation [NEURIPS]. ICWSM has its own checklist, adapted from the NeurIPS one [ICWSM-CL].

### A.1 Research question and contribution
- [ ] One central contribution, stated in the title and in the last paragraph of the introduction [MK Rule 1, Rule 6].
- [ ] The scientific claim names its target population and why that population matters, e.g. "users of r/X between 2019 and 2023", not "online communities" [REFORMS 1a, 1b].
- [ ] The paper explains why ML or network methods are needed for this question [REFORMS 1c].
- [ ] Claims in the abstract and introduction match what the results actually show [NEURIPS Q1 "Claims"; ICWSM-CL General].
- [ ] For hypothesis-driven CSS work: assumptions are stated, competing hypotheses and alternative explanations are considered, and the work is linked to social-science literature [ICWSM-CL "Hypothesis testing"].
- [ ] The work is original and has not been published elsewhere. Preprints and theses are allowed [PLOS-C 1, 2].

### A.2 Related work
- [ ] The introduction moves from the field gap to the subfield gap to the specific gap this paper fills [MK Rule 6].
- [ ] It positions the work against the Reddit-research literature. A systematic review of 727 Reddit studies found that about 30% described data collection incompletely or ambiguously, and that ethics was rarely discussed [PROF] (figure from the authors' project blog, PARTIAL).
- [ ] For community-detection or "ground truth" claims, it engages with Peel et al. (2017): node metadata are not ground truth, and no algorithm is best for every network [PEEL].
- [ ] It states explicitly where the paper agrees or disagrees with prior work (see C.3).

### A.3 Data provenance and ethics
- [ ] Data source, collection time window, sampling frame, and annotation process are reported separately for training and evaluation data [REFORMS 3a, 3b].
- [ ] The paper explains why the data suit the question and why the sample represents the population the claim is about [REFORMS 3c, 3g].
- [ ] The outcome variable is defined, with descriptive statistics, class frequencies, and missingness by class [REFORMS 3d, 3e, 3f].
- [ ] A datasheet covers Motivation, Composition, Collection process, Preprocessing/cleaning/labeling, Uses, Distribution, and Maintenance [GEBRU]. ICWSM's checklist asks about datasheets and FAIR data directly [ICWSM-CL "Assets"].
- [ ] The data access route is stated (Reddit API, Pushshift dumps, a third-party archive) with exact dates. If Pushshift was used, cite Baumgartner et al. (2020) [PUSH]. Also state that Pushshift data may include content later deleted by users (UNVERIFIED as a specific policy claim, so check current Reddit terms).
- [ ] Ethics: IRB or exemption status, participant risk, privacy, vulnerable subreddits, no verbatim quotes that can be traced back to a user, and a de-identification plan [ICWSM-CL "Human subjects"; AOIR; FIESLER; NEURIPS Q14–15].
- [ ] Creators and licences of every asset are cited, and terms of use are respected [NEURIPS Q12–13; ICWSM-CL].
- [ ] An LLM-use declaration, if the venue asks for one [NEURIPS Q16].

### A.4 Methods validity
- [ ] Every model is described in detail, and each model choice is justified [REFORMS 5a, 5b].
- [ ] Every exclusion is listed with a rationale. Corrupt or impossible records (bots, `[deleted]`, duplicates) have a stated handling rule [REFORMS 4a, 4b].
- [ ] The full chain of transformations from raw data to model input is shown, ideally as a flow chart [REFORMS 4c].
- [ ] **Leakage audit** [KN; REFORMS 6a–6c]:
  - Preprocessing (scalers, TF-IDF vocabulary, embeddings, feature selection, oversampling) is fit on the training split only.
  - Dependent units stay in one partition: the same author, thread, or subreddit never appears in both train and test. Use group or temporal splits.
  - Every feature is legitimate at prediction time. No future information, and no proxy for the label (for example, network features computed on the full graph, test edges included).
  - Context: Kapoor and Narayanan found leakage in at least 294 papers across 17 fields. In their civil-war case study, complex models lost their advantage over logistic regression once leakage was fixed [KN] (PARTIAL).
- [ ] Network-specific checks (UNVERIFIED as a set; standard practice): justify the edge definition (reply, co-comment, or shared-subreddit edges; weighted or not; directed or not) and projection choices; compare against a null model (configuration model or degree-preserving rewiring); report resolution and seed sensitivity of community detection; do not treat metadata as ground truth [PEEL].

### A.5 Baselines and evaluation
- [ ] Baselines are appropriate and tuned with the same effort as the proposed model [REFORMS 5f]. Include a trivial baseline (majority class or random) and a simple one (logistic regression, degree-only).
- [ ] The evaluation method is specified (train/validation/test splits, CV folds), along with how the final model was selected [REFORMS 5c, 5d; PINEAU].
- [ ] All hyperparameters are listed: the search ranges, the selection method, and the final values [REFORMS 5e; PINEAU].
- [ ] Every metric used is listed, with a reason why the selection metric fits the task (e.g. macro-F1 or PR-AUC under class imbalance) [REFORMS 7a]. ICWSM also asks about the cost of misclassification [ICWSM-CL].

### A.6 Statistics and uncertainty
- [ ] Uncertainty estimates (CIs, SDs, bootstrap) are reported, and the paper says how they were computed [REFORMS 7b; NEURIPS Q7; PINEAU].
- [ ] The exact number of training and evaluation runs and the seeds are given. Results show a central tendency and a spread [PINEAU].
- [ ] Every statistical test is justified and its assumptions are checked [REFORMS 7c]. Correct for multiple comparisons.
- [ ] Effect sizes are reported. Conclusions do not rest on p-values alone, because a p-value does not measure effect size or the probability that the hypothesis is true [ASA].

### A.7 Robustness and sensitivity
- [ ] Evidence of external validity, e.g. another time window, other subreddits, or a held-out community [REFORMS 8a].
- [ ] The paper names contexts where it does not expect the findings to hold [REFORMS 8b].
- [ ] Sensitivity analyses cover thresholds, graph construction choices, preprocessing order, and random seeds (UNVERIFIED as a list; follows from REFORMS 4c and 8).
- [ ] Ablations show which component drives the result.

### A.8 Reproducibility and artifacts
- [ ] The dataset has a link or DOI. The code has a link or DOI pinned to the exact version (tag or commit) [REFORMS 2a, 2b; ACM].
- [ ] The computing infrastructure is described, with runtime or energy per result [REFORMS 2c; PINEAU; NEURIPS Q8].
- [ ] A README explains how to regenerate the results, and a single reproduction script produces every reported number [REFORMS 2d, 2e; PWC].
- [ ] ACM badge levels to aim for: *Artifacts Available* (permanent public archive, specific version), *Artifacts Evaluated – Functional* (documented, consistent, complete, exercisable), and *Reusable* (well beyond Functional) [ACM]. Note that ACM swapped the meanings of "Reproduced" and "Replicated" in v1.1 (2020) to match NISO usage [ACM].
- [ ] Data and code are FAIR: Findable, Accessible, Interoperable, Reusable. The principles cover code and workflows as well as data [FAIR].
- [ ] A model card for any released model covers intended use, evaluation across conditions and subgroups, and caveats [MC].

### A.9 Writing and figures
- [ ] The language is clear, correct, and unambiguous. PLOS ONE does not copyedit [PLOS-C 5].
- [ ] The paper follows the relevant reporting guidelines (REFORMS for ML-based science) and data-availability standards [PLOS-C 7; REFORMS].
- [ ] Each figure title states the conclusion, and each legend explains the method [MK Rule 7]. See C.6.

### A.10 Limitations
- [ ] A dedicated limitations section [NEURIPS Q2; ICWSM-CL General].
- [ ] It covers broader impacts, misuse potential, and mitigations [NEURIPS Q10–11; ICWSM-CL].
- [ ] It names the threats that remain, not only those already mitigated, and states how each affects the conclusions [LIM-USC; LIM-SE]. See C.7.

---

## B. Components of a research-grade repository

### B.1 Folder layout (adapted from Cookiecutter Data Science v2 [CCDS] and Wilson et al. Box 1 §4 [WILSON])
```
├── README.md            # see B.2
├── LICENSE              # code licence (e.g. MIT); data licence stated separately
├── CITATION.cff         # gives GitHub's "Cite this repository" button [CFF]
├── CONTRIBUTING.md      # + CODE_OF_CONDUCT.md (Turing Way README guidance) [TW]
├── CHANGELOG.md         # Wilson 5f [WILSON]
├── Makefile | dvc.yaml | Snakefile   # one-command pipeline (B.5)
├── pyproject.toml       # package metadata + ruff config [CCDS]
├── requirements.txt / environment.yml / uv.lock   # pinned versions
├── .pre-commit-config.yaml
├── .gitattributes       # nbstripout filter
├── configs/             # YAML for every parameter (seeds, dates, subreddits, thresholds)
├── data/
│   ├── raw/             # immutable original dump [CCDS; WILSON 1a]
│   ├── external/        # third-party data
│   ├── interim/         # intermediate transforms
│   └── processed/       # final canonical datasets for modelling
├── docs/                # datasheet.md, model_card.md, data_dictionary.md, ethics.md
├── models/              # serialized models, predictions
├── notebooks/           # numbered: 01-xx-data-collection.ipynb ... (exploration and narrative only)
├── references/          # data dictionaries, manuals [CCDS]
├── reports/
│   ├── figures/         # generated, never hand-edited
│   └── paper/           # LaTeX/Quarto manuscript
├── src/<package>/       # config.py, dataset.py, features.py, network.py, modeling/{train,predict}.py, plots.py [CCDS]
└── tests/               # pytest: data schema, leakage guards, small synthetic graph
```

### B.2 README sections
Merged from the Turing Way [TW], the Papers with Code ML Code Completeness Checklist [PWC], and REFORMS [REFORMS 2d]:
- [ ] Title, one-line summary, badges (CI, licence, DOI)
- [ ] Research question, contribution, status (preprint/paper link)
- [ ] Data: source, collection window, access route, licence/terms, ethics note, link to the datasheet and data dictionary
- [ ] Installation, with exact Python version and a pinned environment [PWC "dependencies"]
- [ ] Quickstart: one command that reproduces everything (`make all` / `dvc repro` / `snakemake -c4`)
- [ ] A results table, with the exact command behind every number [PWC; PINEAU]
- [ ] Training and evaluation code entry points, plus pretrained models or cached artifacts [PWC]
- [ ] Repository structure (tree)
- [ ] Hardware, runtime, and compute used [REFORMS 2c]
- [ ] How to cite (pointing to CITATION.cff), licence, contributors and team, contact, contributing and code-of-conduct links [TW]
- [ ] Limitations and intended use (short, linking to the model card)

### B.3 Code hygiene
- [ ] Comment at the head of each module. Decompose code into functions. Remove duplication. Use meaningful names. Make dependencies explicit. Do not toggle behaviour by commenting code in and out. Provide a small example or test dataset [WILSON §2].
- [ ] Move logic out of notebooks into `src/`, and import it from the notebooks. Kept notebooks are for narrative only.
- [ ] Do not hard-code paths, dates, or subreddit lists. Put them in `configs/*.yaml`.
- [ ] Linting and formatting: ruff via pre-commit, with `ruff-check` placed *before* `ruff-format` when using `--fix` [RUFF].
- [ ] Use nbstripout as a git filter (`nbstripout --install`) so outputs never enter history [NBSTRIP]. Keep rendered outputs as HTML or PDF exports in `reports/`.
- [ ] Write tests for loaders (schema, dtypes, no duplicate IDs), for split functions (no author or thread overlap: an automated leakage guard), and for graph construction on a toy graph with a known answer (UNVERIFIED as a specific list; standard practice).

### B.4 Reproducibility mechanics (Sandve et al. 10 rules [SANDVE], plus notebook evidence)
- [ ] Track how every result was produced (R1). Avoid manual data edits (R2). Archive exact versions of external programs (R3). Version-control all scripts (R4).
- [ ] Record intermediate results in standard formats (R5). **Record random seeds** (R6) for numpy, random, torch, community detection, and train/test splits.
- [ ] Store the raw data behind every plot (R7). Generate layered output (R8). Link each textual claim to the result behind it (R9). Make scripts, runs, and results public (R10).
- [ ] Run notebooks top to bottom in a clean kernel. A study of 1.4M GitHub notebooks found that only 24.11% of attempted executions ran without errors and only 4.03% reproduced the same results. The main causes were missing dependencies, hidden state, and out-of-order execution [PIM]. Enforce this with `jupyter nbconvert --execute` or papermill (tag a `parameters` cell and inject values at run time) [PAPERMILL].
- [ ] For notebook-specific practice, see Rule et al. (2019) [RULE] (PARTIAL).

### B.5 Pipeline
- [ ] Use a Makefile for simple cases. Use DVC to version data and run stage DAGs: `dvc.yaml` stages, `dvc.lock`, and `dvc repro`, which reruns only the stages whose inputs changed [DVC]. Snakemake is an alternative that emphasises adaptability and transparency [SNAKE].
- [ ] Deposit data (where terms allow) and code in a DOI-issuing repository such as Zenodo, linked to a GitHub release [WILSON 1f, 2j; FAIR].

### B.6 What the paper or report must contain (IMRaD, mapped to Mensh & Kording [MK] and REFORMS)
| Section | What goes here |
|---|---|
| Title | The central contribution, ideally stated as a finding [MK R1] |
| Abstract | Context → gap → "Here we" approach → key results with numbers → conclusion and broader significance [MK R5] |
| Introduction | Field gap → subfield gap → specific gap. The last paragraph summarises what the paper does and finds [MK R6] |
| Related work | Grouped by theme, with explicit agree/disagree/extend statements (C.3) |
| Data | Source, time window, sampling frame, ethics, descriptive stats, datasheet pointer [REFORMS 3; GEBRU] |
| Methods | Preprocessing flow chart, network construction, models, baselines, splits, tuning, metrics, statistics [REFORMS 4–7] |
| Results | Each paragraph opens with a question, gives evidence, and closes with an answer. Figures carry the logic [MK R7] |
| Robustness | Sensitivity, ablations, null models, out-of-sample checks [REFORMS 8a] |
| Discussion | How the gap was filled, limits of interpretation, relevance to the field [MK R8] |
| Limitations and ethics | C.7, A.3 |
| Data/Code availability | DOIs, commit hash, licence [REFORMS 2] |
| Appendix | Full REFORMS checklist with a page or section for each item [REFORMS]; the venue checklist [ICWSM-CL/NEURIPS] |

---

## C. Scientific and technical writing guidance

### C.1 The 7 Cs (check every paragraph)
The common list is Clear, Concise, Concrete, Correct, Coherent, Complete, Courteous [7C-MT; 7C-LUMEN]. Some versions use different labels: SJSU uses "clarity" and "courtesy" [7C-SJSU]. Variants that use "Considerate" or "Credible" exist, but no source checked this session confirmed them, so treat them as UNVERIFIED.
- [ ] **Clear**: one main idea per paragraph, easy to find. *Bad:* "Various aspects of the network were examined." *Good:* "We measured how reply-network modularity changed after the ban."
- [ ] **Concise**: cut words that do no work [S&W "Omit needless words"]. *Bad:* "It is important to note that the results show..." *Good:* "Modularity rose 12%."
- [ ] **Concrete**: numbers, names, and dates instead of adjectives. *Bad:* "a large dataset" *Good:* "1.2M comments from 48k users (Jan 2020 to Dec 2022)."
- [ ] **Correct**: facts, numbers, citations, and grammar are verified. Every number matches the results file.
- [ ] **Coherent**: logical order. Old information comes before new [GS]. Transitions are explicit.
- [ ] **Complete**: the reader can verify and act on the text. Methods have enough detail to reproduce [PLOS-C 3].
- [ ] **Courteous**: fair to prior work, no disparagement. *Bad:* "Prior work naively assumed..." *Good:* "Prior work assumed X; we relax this by..."
- [ ] **Considerate / Credible** (variant Cs, UNVERIFIED): write for the reader's knowledge level [MK R2] and back each claim with evidence.

### C.2 Paragraph structure
- [ ] **PEEL**: Point, Evidence, Explanation (or Evaluation), Link [PEEL-STAFFS; PEEL-NCL]. The Explanation step answers "so what?" [PEEL-HULL].
- [ ] **MEAL**: Main idea, Evidence, Analysis, Link (also called "lead out") [MEAL-KSU; MEAL-TTU]. The order is flexible [MEAL-UNR].
- [ ] **C-C-C at paragraph scale**: the first sentence gives the topic or context, the body gives new content, and the last sentence gives the conclusion the reader should remember [MK R3].
- [ ] Results paragraphs open with the question they answer, e.g. "To test whether the effect depends on community size, ..." The middle gives the data, and the paragraph ends with the answer [MK R7].
- [ ] Avoid zig-zag: keep a subject in one place and do not return to it. Use parallel wording for parallel ideas [MK R4].
- [ ] Typical academic paragraphs run about 200 to 300 words [PEEL-HULL].
- *Example (MEAL):* M "Moderation bans fragmented the reply network." E "Modularity rose from 0.41 to 0.53 (95% CI 0.50–0.56)." A "The rise exceeded all 1,000 degree-preserving null rewirings, so it is not explained by degree changes alone." L "We next ask whether the fragments align with ideological clusters."

### C.3 Handling agreement, disagreement, and hedging
- [ ] **Agree / extend:** "Consistent with Smith (2021), we find X. We extend this to Y."
- [ ] **Disagree:** state the conflict, give a plausible reason (data, period, method), and avoid blame. "Unlike Smith (2021), we find no effect. One explanation is that their sample predates the 2023 API change."
- [ ] **Hedge where the evidence is limited or contested, and state plainly where it is strong.** Hedging everywhere makes readers doubt the author [HEDGE-OX; HEDGE-MUN]. Hedging tools include modals (may, might, could) and verbs such as "seem to" or "suggest" [HEDGE-BRIS]. Boosters (clearly, definitely) are rarer in academic writing and should be used sparingly [HEDGE-MUN].
- [ ] Match verbs to the design: correlational work "is associated with", causal designs "causes". Never write "proves" for empirical findings.

### C.4 Sentence-level rules (Gopen & Swan [GS]; Williams [WILLIAMS]; Strunk & White [S&W])
- [ ] Put old, linking information in the **topic position** (sentence start) and new, emphasised information in the **stress position** (sentence end) [GS].
- [ ] Put the verb soon after the subject. Give context before new material. Make sure the structure stresses what the content should stress [GS].
- [ ] Make the main characters the subjects and the important actions the verbs, and avoid nominalisations [WILLIAMS]. *Bad:* "An analysis of the network was performed." *Good:* "We analysed the network."
- [ ] Use the active voice where the agent matters, and omit needless words [S&W].

### C.5 Abstract template (Mensh & Kording R5 [MK])
1. Context: the broad field (1 sentence) narrowed to the open question.
2. Gap: what is missing and why it matters.
3. Approach: "Here we..." with the data and method.
4. Results: 2 to 3 key findings **with numbers and uncertainty**.
5. Conclusion: the answer to the question, then the broader significance.
- *Example skeleton:* "Online communities often fragment after moderation events, yet [gap]. Here we build reply networks from N comments in K subreddits and compare ... We find ... (Δ = x, 95% CI ...). These results suggest ..., with implications for ..."

### C.6 Figures and captions
- [ ] The figure title states the conclusion. The legend explains how the figure was made [MK R7].
- [ ] The caption stands alone: a reader can interpret the figure without the Methods section [CAP-CALTECH; CAP-NCL]. State n, what the error bars mean, and the test used.
- [ ] Design for the audience and the medium [ROUGIER] (PARTIAL: only Rules 1 and 2 were confirmed). Use a colour-blind-safe palette and label the axes with units.
- [ ] Every figure is generated by code from stored data [SANDVE R7].

### C.7 Limitations section
- [ ] For each limitation, state its likely effect on the conclusions and whether it matters [LIM-USC; LIM-SE].
- [ ] Separate deliberate trade-offs (scope choices) from threats to validity (internal, external, construct). List the threats that remain, not only those mitigated [LIM-SE].
- [ ] A lack of prior research is a justification for the study. It belongs in the introduction, not in the limitations [LIM-ED].
- [ ] Close each limitation with a concrete future-work remedy.
- [ ] Reddit-specific limitations to consider (UNVERIFIED as a set): platform and subreddit selection bias, deleted or removed content, bots, API sampling gaps, demographic skew, temporal drift, and generalisability beyond Reddit's affordances [PROF].

---

## D. AI-writing tells and citation hygiene

### D.1 AI-writing tells to remove
Evidence: an analysis of 14M PubMed abstracts found abrupt excess use of words such as *delves, showcasing, underscores, potential, findings, crucial* in 2024, and puts LLM-assisted abstracts at a lower bound of 10% [KOBAK]. In Computer Science, an estimated 17.5% of abstracts were LLM-modified by Feb 2024 [LIANG]. Wikipedia's guide warns that no single sign proves AI authorship. Look for a combination of signs, and do not rely on automated detectors alone [WIKI-AI] (PARTIAL: coverage read, not the page itself).
- [ ] Excess vocabulary: delve, showcase, underscore, crucial, pivotal, intricate, landscape, realm, tapestry, "plays a vital role".
- [ ] Inflated or promotional framing: "stands as a testament", "groundbreaking", "paves the way" [WIKI-AI].
- [ ] Stock structures: "not only X but also Y", reflexive triads ("robust, scalable, and interpretable"), and one-line summary closers ("In summary, ..." at the end of every paragraph).
- [ ] Vague attribution such as "Studies have shown...", "Researchers argue..." with no citation.
- [ ] Blanket hedging, or the opposite, boosters without evidence (C.3).
- [ ] Bold-label lists and heavy dash use inside running prose. Signposting with no content ("It is important to note that").
- [ ] Generic claims of significance with no number attached. Fix them using C.1 Concrete.
- *Note:* the aim is clarity and honesty, not hiding AI use. Disclose LLM assistance where the venue requires it [NEURIPS Q16].

### D.2 Citation hygiene
- [ ] **Verify every reference against its DOI or the publisher page.** In a study of LLM-generated literature reviews, 55% of GPT-3.5 and 18% of GPT-4 citations were fabricated. Among real citations, 43% (GPT-3.5) and 24% (GPT-4) had substantive errors [WW].
- [ ] Use a reference manager (Zotero/BibTeX). Store DOIs and fetch metadata from Crossref instead of typing it.
- [ ] Cite the primary source, not a blog about it. Cite the published version over a preprint when one exists (e.g. Kapoor & Narayanan in *Patterns*, not only arXiv).
- [ ] Every factual claim has a citation, every citation supports the sentence it is attached to, and every quotation includes a page number.
- [ ] Cite software, datasets, and tools: Pushshift [PUSH], networkx/igraph, scikit-learn, and the repo itself via CITATION.cff [CFF]. Include versions.
- [ ] Check citations for retractions and corrections before submission. Mensh & Kording itself has a published figure correction [MK-ERR].
- [ ] Keep a single `references.bib` in version control and do not duplicate keys.

---

## E. Sources

| Tag | Source | URL / DOI | Status |
|---|---|---|---|
| REFORMS | Kapoor et al., "REFORMS: Consensus-based recommendations for ML-based science," *Science Advances* 10(18) eadk3452, 2024 | https://reforms.cs.princeton.edu/ ; https://arxiv.org/abs/2308.07832 | VERIFIED (Table 1 items read from arXiv PDF) |
| KN | Kapoor & Narayanan, "Leakage and the reproducibility crisis in ML-based science," *Patterns* 4(9), 2023, doi:10.1016/j.patter.2023.100804 | https://reproducible.cs.princeton.edu/ ; https://arxiv.org/abs/2207.07048 | PARTIAL |
| PINEAU | Pineau et al., "Improving Reproducibility in ML Research," *JMLR* 22(164), 2021; ML Reproducibility Checklist v2.0 | https://jmlr.org/papers/v22/20-303.html ; https://www.cs.mcgill.ca/~jpineau/ReproducibilityChecklist.pdf | VERIFIED (checklist read) |
| NEURIPS | NeurIPS Paper Checklist Guidelines | https://neurips.cc/public/guides/PaperChecklist | VERIFIED (16 item titles) |
| ICWSM-CL | AAAI ICWSM Paper Checklist (2024 template) | https://www.overleaf.com/latex/templates/aaai-icwsm-2024-paper-checklist/vxbztbhhrbch | VERIFIED (groups); ICWSM reviewer form itself not found |
| PLOS-C | PLOS ONE Criteria for Publication; Reviewer Guidelines | https://journals.plos.org/plosone/s/criteria-for-publication ; https://journals.plos.org/plosone/s/reviewer-guidelines | VERIFIED |
| NAT | Nature, "Writing your report" (referee guidance) | https://www.nature.com/nrn/for-referees/writing-your-report | PARTIAL |
| SN-PR | Springer Nature, "How to peer review" | https://www.springernature.com/gp/authors/campaigns/how-to-peer-review-3 | PARTIAL |
| EPJ/ANS | EPJ Data Science and Applied Network Science reviewer/data policies | https://appliednetsci.springeropen.com/submission-guidelines | UNVERIFIED: journal-specific reviewer criteria not found; check before submission |
| ACM | ACM Artifact Review and Badging; badging terminology change | https://www.acm.org/publications/policies/artifact-review-badging ; https://www.acm.org/publications/badging-terms | PARTIAL (sources disagree on wording; check v1.1 page) |
| GEBRU | Gebru et al., "Datasheets for Datasets," *CACM* 64(12):86–92, 2021 | https://arxiv.org/abs/1803.09010 | PARTIAL (section list confirmed) |
| MC | Mitchell et al., "Model Cards for Model Reporting," FAT* 2019 | https://arxiv.org/abs/1810.03993 | PARTIAL |
| FAIR | Wilkinson et al., "The FAIR Guiding Principles," *Scientific Data* 3:160018, 2016 | https://www.nature.com/articles/sdata201618 | PARTIAL |
| PROF | Proferes et al., "Studying Reddit: A Systematic Overview...," *Social Media + Society* 7(2), 2021 | https://journals.sagepub.com/doi/10.1177/20563051211019004 ; https://naiyanjones.github.io/reddit/reddit-systematic-review/ | PARTIAL |
| FIESLER | Fiesler et al., "Remember the Human: A Systematic Review of Ethical Considerations in Reddit Research," PACM HCI 8 (GROUP), 2024, doi:10.1145/3633070 | https://researchr.org/publication/FieslerZPGJ24 | PARTIAL |
| AOIR | franzke et al., AoIR Internet Research: Ethical Guidelines 3.0, 2019 | https://aoir.org/reports/ethics3.pdf ; https://aoir.org/ethics/ | PARTIAL |
| PUSH | Baumgartner et al., "The Pushshift Reddit Dataset," ICWSM 2020, doi:10.1609/icwsm.v14i1.7347 | https://arxiv.org/abs/2001.08435 | PARTIAL |
| PEEL | Peel, Larremore & Clauset, "The ground truth about metadata and community detection in networks," *Sci. Adv.* 3(5) e1602548, 2017 | https://www.cs.cornell.edu/courses/cs6241/2019sp/readings/Peel-2017-truth.pdf | PARTIAL |
| ASA | Wasserstein & Lazar, "The ASA Statement on p-Values," *Am. Stat.* 70(2):129–133, 2016 | https://doi.org/10.1080/00031305.2016.1154108 | PARTIAL |
| MLRC | ML Reproducibility Challenge (RC2021 guidelines) | https://paperswithcode.com/rc2021/registration | PARTIAL |
| CCDS | Cookiecutter Data Science v2 | https://cookiecutter-data-science.drivendata.org/ ; https://cookiecutter-data-science.drivendata.org/opinions/ | VERIFIED (tree read) |
| TW | The Turing Way, "Landing Page – README File" | https://book.the-turing-way.org/project-design/pd-overview/project-repo/project-repo-readme | VERIFIED |
| PWC | Papers with Code, ML Code Completeness Checklist | https://medium.com/paperswithcode/ml-code-completeness-checklist-e9127b168501 ; https://github.com/paperswithcode/releasing-research-code | PARTIAL |
| WILSON | Wilson et al., "Good enough practices in scientific computing," *PLOS Comp Biol* 13(6) e1005510, 2017 | https://arxiv.org/abs/1609.00037 | VERIFIED (Box 1 read) |
| SANDVE | Sandve et al., "Ten Simple Rules for Reproducible Computational Research," *PLOS Comp Biol* 9(10) e1003285, 2013 | https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1003285 | VERIFIED (10 rules read) |
| PIM | Pimentel et al., "A Large-scale Study about Quality and Reproducibility of Jupyter Notebooks," MSR 2019 | https://leomurta.github.io/papers/pimentel2019a.pdf | VERIFIED (figures read) |
| RULE | Rule et al., "Ten simple rules for writing and sharing computational analyses in Jupyter Notebooks," *PLOS Comp Biol* 15(7) e1007007, 2019 | https://escholarship.org/uc/item/3hp3p179 | PARTIAL |
| CFF | GitHub Docs, "About CITATION files" | https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-citation-files | PARTIAL |
| NBSTRIP | nbstripout | https://github.com/kynan/nbstripout | PARTIAL |
| PAPERMILL | papermill docs | https://papermill.readthedocs.io/ ; https://github.com/nteract/papermill | PARTIAL |
| RUFF | Ruff integrations / ruff-pre-commit | https://docs.astral.sh/ruff/integrations ; https://github.com/astral-sh/ruff-pre-commit | PARTIAL |
| DVC | DVC, "Defining Pipelines"; `dvc repro` reference | https://dvc.org/doc/user-guide/pipelines/defining-pipelines ; https://doc.dvc.org/command-reference/repro | PARTIAL |
| SNAKE | Mölder et al., "Sustainable data analysis with Snakemake," *F1000Research* 10:33, 2021 | https://doi.org/10.12688/f1000research.29032.1 | PARTIAL |
| MK | Mensh & Kording, "Ten simple rules for structuring papers," *PLOS Comp Biol* 13(9) e1005619, 2017 | https://www.stat.cmu.edu/~brian/rm/764-2018/on%20IMRAD/10%20rules%20for%20better%20organized%20papers.pdf | VERIFIED (full text read) |
| MK-ERR | Correction to Mensh & Kording (Fig 1 key) | https://www.ib.edu.ar/fisica-exp/images/c/c3/ErrataTenSimpleRules.pdf | PARTIAL |
| GS | Gopen & Swan, "The Science of Scientific Writing," *American Scientist* 78(6):550–558, 1990 | https://wstomv.win.tue.nl/quotes/science-of-scientific-writing.html ; https://prod.lsa.umich.edu/content/dam/sweetland-assets/sweetland-documents/Graduates/DWG/The-Science-of-Scientific-Writing.pdf | VERIFIED (principles read) |
| WILLIAMS | Williams & Bizup, *Style: Lessons in Clarity and Grace* (via Yale-NUS handout) | https://yale-nus.edu.sg/academics/wp-content/uploads/sites/8/2021/12/Grammar-Style-Actions-Characters.pdf | PARTIAL (secondary) |
| S&W | Strunk & White, *The Elements of Style* (1918 text, Project Gutenberg) | https://www.gutenberg.org/ebooks/37134 | PARTIAL |
| 7C-MT | Mind Tools, "The 7 Cs of Communication" | https://www.mindtools.com/a5xap8q/the-7-cs-of-communication | PARTIAL |
| 7C-LUMEN | Lumen, "Characteristics of Effective Professional Communication" | https://courses.lumenlearning.com/suny-esc-communicationforprofessionals/chapter/characteristics-of-effective-professional-communication/ | PARTIAL |
| 7C-SJSU | SJSU Writing Center, "7 Cs of Professional Communication" | https://www2.sjsu.edu/writingcenter/docs/handouts/7%20Cs%20of%20Professional%20Communication.pdf | PARTIAL |
| PEEL-STAFFS / -HULL / -NCL | Staffordshire, Hull, Newcastle PEEL guides | https://libguides.staffs.ac.uk/academic_writing/PEEL ; https://libguides.hull.ac.uk/writing/paras ; https://www.ncl.ac.uk/academic-skills-kit/writing/academic-writing/paragraphing/ | PARTIAL |
| MEAL-KSU / -TTU / -UNR | Kennesaw State, Texas Tech, UNR MEAL handouts | https://www.kennesaw.edu/writing-center/resources/docs/writing-process/organizing-paragraphs-with-meal-plan.pdf ; https://www.depts.ttu.edu/provost/uwc/graduate/writing-resources/MEAL-method.php ; https://www.unr.edu/writing-speaking-center/writing-speaking-resources/paragraph-structure | PARTIAL |
| HEDGE-OX / -MUN / -BRIS | Oxford, Memorial Univ., Bristol hedging guides | https://lifelong-learning.ox.ac.uk/about/hedging ; https://www.mun.ca/writingcentre/media/production/memorial/administrative/writing-centre/media-library/docs/WC%20Handout-Hedging%20and%20Boosting.pdf ; https://bristol.ac.uk/academic-language/media/BEAP/5.4/index.html | PARTIAL |
| ROUGIER | Rougier, Droettboom & Bourne, "Ten Simple Rules for Better Figures," *PLOS Comp Biol* 10(9) e1003833, 2014 | https://fdn.montana.edu/research/ord/documents/journal.pcbi.1003833.PDF | PARTIAL |
| CAP-CALTECH / CAP-NCL | Caltech Hixon Writing Center figure-caption handout; Newcastle figure legends | https://writing.caltech.edu/documents/27629/HWC-FigureCaptionHandout.1-2024.pdf ; https://www.ncl.ac.uk/academic-skills-kit/assessment/scientific-and-technical-writing/dissertation/figure-legends/ | PARTIAL |
| LIM-USC / LIM-SE / LIM-ED | USC limitations guide; empirical SE writing primer (threats to validity); Editage limitations guide | https://libguides.usc.edu/writingguide/limitations ; https://arxiv.org/abs/2506.11002 ; https://www.editage.com/blog/how-to-write-limitations-of-the-study-examples-and-tips/ | PARTIAL |
| KOBAK | Kobak et al., "Delving into ChatGPT usage in academic writing through excess vocabulary," arXiv:2406.07016 | https://arxiv.org/abs/2406.07016 | PARTIAL |
| LIANG | Liang et al., "Mapping the Increasing Use of LLMs in Scientific Papers," arXiv:2404.01268 (later *Nat. Hum. Behav.* 2025) | https://arxiv.org/abs/2404.01268 | PARTIAL |
| WIKI-AI | Wikipedia: Signs of AI writing (WikiProject AI Cleanup), via TechCrunch coverage | https://techcrunch.com/2025/11/20/the-best-guide-to-spotting-ai-writing-comes-from-wikipedia/ | PARTIAL (page itself not opened) |
| WW | Walters & Wilder, "Fabrication and errors in the bibliographic citations generated by ChatGPT," *Sci. Rep.* 13:14045, 2023 | https://doi.org/10.1038/s41598-023-41032-5 | PARTIAL |

**Gaps to close before submission:** the ICWSM *reviewer* form, EPJ Data Science and Applied Network Science reviewer criteria, current Reddit Data API terms, and the Rule et al. (2019) rule list were not retrieved this session. Fetch them directly.
