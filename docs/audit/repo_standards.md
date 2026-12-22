# Repository Standards: Layout, README, Code Hygiene, History

Compiled 2026-12-22 for `reddit-community-network` (package `redditnet`).
Every source in Section F was opened this session unless it is marked
UNVERIFIED. Where a recommendation is my own judgement rather than a
source's, it says so.

Status labels:

- **VERIFIED**: the page was opened and the claim checked against it.
- **UNVERIFIED**: general practice or recall, not confirmed this session.

## 0. Gaps found in the current repo (rcn/, checked 2026-12-22)

These are the concrete differences between the repo as it stands and the
standards below. Fix them before the Day 1 audit.

| # | Gap | Fix | Priority |
|---|---|---|---|
| 1 | No `LICENSE` file at the root | add MIT for code; state CC BY 4.0 for docs and figures in README | high |
| 2 | No `CITATION.cff` | add (template in B.14); GitHub then shows "Cite this repository" | high |
| 3 | No `CHANGELOG.md` | add in Keep a Changelog format, with `v0-baseline` as the first entry | high |
| 4 | `extend-exclude = ["*.ipynb", ...]` stops ruff linting `main.ipynb` | lint notebooks natively (ruff 0.6+ includes `.ipynb` by default); exclude only `archive/` | high |
| 5 | pre-commit `ruff` rev `v0.8.6`, hook id `ruff` | bump with `pre-commit autoupdate`; use hook id `ruff-check` (current README of ruff-pre-commit) | medium |
| 6 | Docstring and comment lines not held to 72 (PEP 8) | set `lint.pycodestyle.max-doc-length = 72` (rule W505) | medium |
| 7 | CI runs one Python version, no coverage, no pre-commit job | add a `lint` job via `pre-commit/action`, a 3.11/3.12 matrix with `fail-fast: false`, and `pytest --cov` | medium |
| 8 | Flat layout (`redditnet/` at root) | move to `src/redditnet/` (one commit, see A.2) | medium |
| 9 | No task runner | add a `Makefile` (A.3) so every README command is one target | medium |
| 10 | No key result or figure at the top of the README | add once the Day 2 gate passes; keep a placeholder line until then | later |
| 11 | No `uv.lock` or exported pinned requirements | `uv lock`, then `uv export --format requirements.txt > requirements-lock.txt` | medium |
| 12 | README has no limitations, ethics, citation, license or acknowledgements sections | follow the template in B | high |

## A. Recommended repository layout

### A.1 Tree

```
reddit-community-network/
├── README.md              value, key figure, results, how to reproduce
├── LICENSE                MIT (code); docs/figures CC BY 4.0, said in README
├── CITATION.cff           machine-readable citation; GitHub "Cite" button
├── CHANGELOG.md           Keep a Changelog; one entry per tag
├── CONTRIBUTING.md        optional for a personal repo; dev setup + checks
├── pyproject.toml         metadata, deps, ruff, pytest, coverage config
├── uv.lock                exact resolved environment (committed)
├── requirements-lock.txt  `uv export` of uv.lock, for pip users
├── Makefile               setup, lint, test, data, pipeline, report, all
├── .pre-commit-config.yaml
├── .gitignore / .gitattributes
├── .github/
│   ├── workflows/ci.yml   lint job + test matrix + coverage
│   └── release.yml        categories for auto-generated release notes
├── config/
│   └── default.yaml       every path, threshold and seed in one place
├── src/
│   └── redditnet/         importable package; no notebook-only logic
│       ├── __init__.py
│       ├── config.py      load + validate default.yaml
│       ├── extract.py     raw dumps -> hashed, filtered parquet
│       ├── network.py     bipartite projection, weights
│       ├── backbone.py    disparity filter, noise-corrected backbone
│       ├── communities.py Leiden, consensus, null model, stability
│       ├── segments.py    user segmentation, validity, bootstrap
│       ├── recommend.py   temporal split, models, metrics, bootstrap CIs
│       └── viz.py         house chart theme and figure helpers
├── scripts/               thin CLIs that call the package, one per stage
│   ├── download_data.py
│   ├── run_pipeline.py    runs every stage in order from config
│   └── build_figures.py
├── tests/                 pytest; mirrors src/redditnet module names
│   └── data/              tiny synthetic fixtures (KB, committed)
├── data/                  gitignored except the small text files below
│   ├── sources.yaml       where every file comes from
│   ├── MANIFEST.csv       name, size, SHA-256 of every input file
│   ├── raw/               immutable downloads (never edited)
│   ├── interim/           filtered, hashed parquet
│   └── processed/         graph, backbone, communities, splits
├── results/               metrics JSON/CSV written by the pipeline
├── figures/               PNG + SVG/PDF + alt-text, written by the pipeline
├── main.ipynb             the report: narrative + calls into the package
├── main.html              rendered export of main.ipynb
├── docs/                  DATA.md, METHODS.md, VISUAL_STYLE.md, audits
│   └── archive/           superseded plans
└── archive/
    └── v0-baseline/       old notebooks, unchanged (also tag v0-baseline)
```

### A.2 Rationale

- **Separate pipeline code from the report.** Cookiecutter Data Science
  v2 says notebooks are for exploration and communication and source
  files are for repetition: refactor repeated notebook code into the
  package and import it back. `main.ipynb` should only load results,
  call `redditnet.viz`, and narrate. Any number in the report must come
  from `results/`, written by `scripts/run_pipeline.py`. (CCDS
  Opinions, VERIFIED)
- **Raw data is immutable and stays out of git.** Both CCDS and Wilson
  et al. (2017) keep raw data unaltered in its own folder and write
  derived data elsewhere. `data/sources.yaml` and `MANIFEST.csv` (with
  SHA-256) are what make the data reproducible without committing it.
  (VERIFIED)
- **`results/` and `figures/` as generated outputs.** Wilson et al. put
  generated files in `results`. CCDS uses `reports/figures`. A flat
  `figures/` is fine and easier to link from the README. (VERIFIED)
- **`src/` layout: recommended, low cost.** The PyPA discussion says
  src layout stops the working directory shadowing the installed
  package, so tests exercise what is installed; the cost is having to
  install first (`pip install -e .`), which this repo already does.
  pyOpenSci "strongly suggests, but does not require" src layout for
  new packages, and the Scientific Python guide's examples assume it.
  Move with `git mv redditnet src/redditnet` and set
  `[tool.setuptools.packages.find] where = ["src"]`. (VERIFIED)
- **Tests at the root, outside the package.** pyOpenSci: tests in
  `tests/` alongside `src/` are not shipped in the wheel. Keep test
  data tiny and synthetic. (VERIFIED)
- **One controller script.** Wilson et al. recommend a controller
  script that runs the whole workflow; CCDS calls the analysis a DAG and
  prefers `make` for dependent steps. `make all` = data, pipeline,
  figures, report. (VERIFIED)
- **Config in one file, secrets never.** CCDS: keep secrets and
  configuration out of version control via a gitignored `.env`. The
  `config/default.yaml` holds non-secret parameters only. (VERIFIED)
- **Notebook naming.** CCDS uses `1.0-jqp-description.ipynb`. That
  suits many exploration notebooks; here there is one report, so
  `main.ipynb` is clearer. Archived v0 notebooks keep their original
  names so the tag and folder match. (judgement)

### A.3 Makefile targets

```make
.PHONY: setup lint test data pipeline figures report all clean

setup:      ## install pinned env and git hooks
	uv sync --locked --all-extras && uv run pre-commit install
lint:       ## ruff on code and notebooks, all hooks
	uv run pre-commit run --all-files
test:       ## unit tests with coverage
	uv run pytest --cov=redditnet --cov-report=term-missing
data:       ## download + verify every file in data/MANIFEST.csv
	uv run python scripts/download_data.py
pipeline:   ## every stage, from config/default.yaml
	uv run python scripts/run_pipeline.py --config config/default.yaml
figures:
	uv run python scripts/build_figures.py
report:     ## execute main.ipynb top to bottom, export HTML
	uv run papermill main.ipynb main.ipynb && \
	uv run jupyter nbconvert --to html main.ipynb
all: data pipeline figures report
clean:
	rm -rf data/interim data/processed results figures/*.png
```

On Windows, `make` runs from Git Bash (or `winget install
GnuWin32.Make`). Keep the same commands written out in the README for
readers without make. (judgement)

## B. README template (in order)

Guidance for each section is in italics; replace it with content.
GitHub builds a table of contents from headings automatically (the
"Outline" button), so no manual TOC is needed. Use relative links
(`docs/DATA.md`), which GitHub resolves per branch. Content past 500 KiB
is truncated. (GitHub docs, VERIFIED)

```markdown
# Reddit Community Network

[CI] [coverage] [Python 3.11 | 3.12] [License: MIT] [DOI] [Binder]
```
*Six badges at most, each one a fact a reader can act on (see B.0).*

1. **One-sentence value proposition.** *What the project finds, for
   whom. E.g. "Maps which of 500 large subreddits share more users
   than their sizes predict, and tests whether those groups help
   recommend the next community a user joins."*
2. **Key figure.** *The single chart that carries the main result,
   e.g. the community map of the backbone, with a one-line caption and
   alt text. Link to `figures/`.*
3. **Key result in two or three bullets.** *Numbers with intervals,
   e.g. "Leiden + consensus recovers K communities (ARI across 20
   seeds 0.xx, 95% CI ...); the co-membership recommender beats
   popularity by +x.x Recall@10 (95% bootstrap CI ...)." Write
   "pending Day 2 gate" until real.*
4. **Status.** *Version, what is done, what is pending; link to
   `CHANGELOG.md`. makeareadme suggests status near the top when work
   is in progress.*
5. **Why it matters.** *Two short paragraphs: scientific (null-model
   backbone and stable communities in a co-membership network) and
   business (community discovery and cold-start recommendation for a
   platform). Link to `docs/` for the long version.*
6. **Research questions.** *The three RQs, numbered, as now.*
7. **Results.** *One table per RQ. Every metric with an uncertainty
   (bootstrap CI or seed spread), the baseline row first, the best
   value bold, the evaluation setup in one line above the table
   (split, k, number of users, seeds). Model this on the Microsoft
   Recommenders "Algorithm Comparison" table, which states data, split,
   k and hardware before the table.*
8. **Methods in brief.** *One bullet per stage: data -> filtering and
   hashing -> bipartite projection -> backbone (disparity filter vs
   noise-corrected) -> Leiden (resolutions, seeds, consensus, null
   model) -> segmentation (k scan, gap statistic, stability) ->
   recommender (temporal split, train-only statistics, three models).
   Link to `docs/METHODS.md`.*
9. **From v0 to this version.** *Keep the current table; it is the
   strongest part of the README for a reader who knows the lab
   version. Link the `v0-baseline` tag and `docs/audit`.*
10. **Data and ethics.** *Source, months, subreddit list, size on
    disk, how it is downloaded (`make data`), licence or terms of the
    source, what is not redistributed, user hashing with a salt, no
    attempt at re-identification, bot handling. Link `docs/DATA.md`.*
11. **Reproduce the results.** *Exact commands in order, the expected
    runtime of each step and the hardware it was measured on (CPU, RAM,
    disk), as nanoGPT does for its runs. Example:*
    ```bash
    git clone https://github.com/<user>/reddit-community-network.git
    cd reddit-community-network
    make setup        # ~2 min
    make data         # ~X GB, ~Y min, verifies SHA-256
    make pipeline     # ~Z min on <CPU>, <RAM> GB
    make report       # rebuilds main.ipynb and main.html
    make test
    ```
    *State the Python version, the lock file, and the seed in config.
    The Papers with Code checklist ends with "a README with a results
    table and exact commands to reproduce those results".*
12. **Repository structure.** *The short tree (A.1), one comment per
    line.*
13. **Limitations.** *Honest list: six months and 500 subreddits only;
    activity as a proxy for membership; deleted accounts and bots;
    hashing prevents some joins; backbone and community results depend
    on null model and resolution; offline recommender metrics are not
    online uplift.*
14. **Citation.** *Point to `CITATION.cff` and give the BibTeX that
    GitHub's "Cite this repository" button produces. Template:*
    ```yaml
    cff-version: 1.2.0
    message: "If you use this software, please cite it as below."
    title: "Reddit Community Network"
    authors:
      - family-names: "<family name>"
        given-names: "<given name>"
    version: 1.0.0
    date-released: 2026-12-25
    license: MIT
    repository-code: "https://github.com/<user>/reddit-community-network"
    ```
    *Add `doi:` after Zenodo issues one.*
15. **License.** *Code MIT, text and figures CC BY 4.0 (the Turing
    Way project template uses this split), data not redistributed and
    governed by its source's terms.*
16. **Acknowledgements and credits.** *The ACCESS Lab course, the
    pair partner on v0 by name, the data providers, key libraries
    (igraph, leidenalg, polars).*
17. **Related work.** *Five to eight links: disparity filter (Serrano
    et al. 2009), noise-corrected backbone (Coscia and Neffke 2017),
    Leiden (Traag et al. 2019), any Reddit community-map papers used in
    `audit/literature.md`.*
18. **Contact.** *GitHub profile or issues link. Wilson et al. list
    "current contact information" as a README must.*

### B.0 Badges: meaningful vs vanity

| Keep (reader can act on it) | Skip (vanity or noise) |
|---|---|
| CI status (tests pass on main) | stars, forks, followers, visitors |
| Coverage (if real, from CI) | "made with Python", "built with love" |
| Python versions tested | code size, repo size, last commit |
| License | "PRs welcome" on a personal repo |
| DOI (Zenodo, after v1.0.0) | badges for services not used |
| Binder or nbviewer for `main.ipynb` | more than one style/colour scheme |

pyOpenSci recommends version, CI, optional coverage, docs and DOI
badges, and warns against overloading. (VERIFIED) Binder badge form:
`[![Binder](https://mybinder.org/badge_logo.svg)](https://mybinder.org/v2/gh/<user>/<repo>/HEAD?labpath=main.ipynb)`
(UNVERIFIED for this exact URL form; the Binder docs page opened shows
the shields.io variant.) Binder will not have the data, so only add it
if the report can render from committed `results/` files; otherwise
link `main.html` via nbviewer or GitHub Pages instead. (judgement)

## C. Ruff and pre-commit config (paste-ready)

### C.1 `pyproject.toml`

```toml
[tool.ruff]
line-length = 79                 # PEP 8 code limit
target-version = "py311"
extend-exclude = ["archive"]     # notebooks ARE linted (ruff >= 0.6)
show-fixes = true

[tool.ruff.lint]
select = [
    "E", "W",   # pycodestyle (PEP 8)
    "F",        # pyflakes
    "I",        # isort import order (PEP 8 groups)
    "N",        # pep8-naming
    "D",        # pydocstyle (PEP 257), numpy convention below
    "UP",       # pyupgrade
    "B",        # bugbear
    "SIM",      # simplify
    "C4",       # comprehensions
    "PTH",      # pathlib over os.path
    "NPY",      # NumPy-specific
    "RUF",      # ruff-specific
    "PT",       # pytest style
    "RET",      # return-statement hygiene
    "PERF",     # perflint
    "T20",      # stray print() in the package
    "ARG",      # unused arguments
]
ignore = [
    "N803", "N806",  # allow X, X_train, A (matrix) names in maths code
    "D105", "D107",  # magic methods / __init__ docstrings optional
    "RET504",        # `x = ...; return x` is fine for readability
]

[tool.ruff.lint.pycodestyle]
max-doc-length = 72              # PEP 8: comments and docstrings

[tool.ruff.lint.pydocstyle]
convention = "numpy"

[tool.ruff.lint.per-file-ignores]
"tests/**" = ["D", "ARG", "T20"]
"scripts/**" = ["T20"]
"*.ipynb" = ["D100", "E402", "T20", "B018"]

[tool.ruff.format]
quote-style = "double"
docstring-code-format = true

[tool.pytest.ini_options]
testpaths = ["tests"]
addopts = "-ra --strict-markers"

[tool.coverage.run]
source = ["redditnet"]
branch = true
```

Notes:

- `PD` (pandas-vet) is left out: the project uses polars, and pandas-vet
  matches method names such as `.values` or `.merge` regardless of
  library, so it would mostly raise false positives. (judgement)
- `PL` (pylint) and `PLR2004` (magic numbers) are left out as noisy for
  research code where thresholds come from config. (judgement)
- `W505` needs `max-doc-length`; without it the check is off (ruff
  settings, VERIFIED). numpydoc itself suggests 75 characters for
  docstrings; 72 follows PEP 8 and is stricter. (VERIFIED)
- `ruff format` honours `line-length = 79` in notebook code cells too.
  Markdown cells are not reflowed; wrap them by hand. (judgement)
- Ruff includes `.ipynb` by default from 0.6.0, so `nbqa` is no longer
  needed for ruff. (ruff settings, VERIFIED)

### C.2 `.pre-commit-config.yaml`

Order follows the Scientific Python advice: hooks that modify files
first, checks after. Run `pre-commit autoupdate` after pasting; the revs
below are those shown on the hooks' pages on 2026-12-22.

```yaml
# Run `pre-commit install` once; hooks then run on every commit.
repos:
  - repo: https://github.com/pre-commit/pre-commit-hooks
    rev: v6.0.0
    hooks:
      - id: trailing-whitespace
      - id: end-of-file-fixer
      - id: mixed-line-ending
      - id: check-yaml
      - id: check-toml
      - id: check-merge-conflict
      - id: check-case-conflict
      - id: debug-statements
      - id: check-added-large-files
        args: [--maxkb=2000]

  - repo: https://github.com/kynan/nbstripout
    rev: 0.9.2
    hooks:
      - id: nbstripout
        # main.ipynb is the report and keeps its outputs
        exclude: ^(archive/|main\.ipynb$)

  - repo: https://github.com/astral-sh/ruff-pre-commit
    rev: v0.17.8
    hooks:
      - id: ruff-check
        args: [--fix, --show-fixes]
      - id: ruff-format

  - repo: https://github.com/codespell-project/codespell
    rev: v2.4.1
    hooks:
      - id: codespell
        args: [--skip=*.ipynb,*.html,*.csv]
```

The codespell rev is UNVERIFIED; `autoupdate` will correct it. Keep the
`dev` extra in `pyproject.toml` at `ruff>=0.17` so the CLI matches the
hook.

### C.3 CI (`.github/workflows/ci.yml`, key parts)

```yaml
concurrency:
  group: ${{ github.workflow }}-${{ github.ref }}
  cancel-in-progress: true
jobs:
  lint:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.x"
      - uses: pre-commit/action@v3.0.1
  tests:
    runs-on: ubuntu-latest
    strategy:
      fail-fast: false
      matrix:
        python-version: ["3.11", "3.12"]
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: ${{ matrix.python-version }}
      - uses: astral-sh/setup-uv@v6
      - run: uv sync --locked --all-extras
      - run: uv run pytest --cov=redditnet --cov-report=xml
```

The Scientific Python guide's example uses newer action majors
(`checkout@v7`, `setup-python@v7`, `setup-uv@v10.3.0`); use whichever
majors `pre-commit autoupdate`-style tools or Dependabot report as
current. The structure (separate lint job, matrix, `fail-fast: false`,
`concurrency`) is from that guide. (VERIFIED)

## D. Checklist: research-grade personal repo (30 items)

Organisation

1. [ ] Root has README, LICENSE, CITATION.cff, CHANGELOG.md,
   pyproject.toml, lock file, Makefile, .gitignore.
2. [ ] Package code under `src/redditnet/`; no analysis logic exists
   only in a notebook.
3. [ ] One controller (`make all` / `run_pipeline.py`) rebuilds every
   result from raw data.
4. [ ] All parameters, paths and seeds in `config/default.yaml`; none
   hard-coded.
5. [ ] Raw data immutable, gitignored, with `sources.yaml` and a
   SHA-256 `MANIFEST.csv`.
6. [ ] Generated outputs (`results/`, `figures/`) written only by
   code, never by hand.
7. [ ] `archive/v0-baseline/` unchanged and matching tag `v0-baseline`.

Code hygiene

8. [ ] `ruff check` and `ruff format --check` pass at 79 characters,
   including `main.ipynb`.
9. [ ] Docstring and comment lines at most 72 characters (W505).
10. [ ] Every public function has a numpydoc docstring (Parameters,
    Returns, Raises, Examples where useful).
11. [ ] Type hints on all public function signatures (PEP 484).
12. [ ] Imports grouped stdlib / third-party / local (ruff `I`); no
    wildcard imports.
13. [ ] PEP 8 names: modules lowercase, classes CapWords, constants
    UPPER_CASE; maths names (X, A) allowed by explicit ignore.
14. [ ] pathlib only; no `os.path` (ruff `PTH`).
15. [ ] No `print` in the package; use `logging`.
16. [ ] pre-commit installed and passing on all files.

Testing and reproducibility

17. [ ] pytest suite covers extraction, backbone, communities,
    splits and metrics, with tiny synthetic fixtures.
18. [ ] A leakage test: no test-month interaction reaches training
    statistics.
19. [ ] Coverage reported in CI; core modules at or above 80%
    (judgement threshold).
20. [ ] CI: lint job + 3.11/3.12 matrix, green on `main`.
21. [ ] Environment pinned (`uv.lock` + exported requirements file).
22. [ ] Seeds fixed and logged; results identical on rerun.
23. [ ] README gives runtime and hardware for each pipeline step.

Report and README

24. [ ] README opens with a one-sentence value proposition and the key
    figure.
25. [ ] Results tables report uncertainty (CI or seed spread) and a
    baseline row.
26. [ ] Data and ethics section: source terms, hashing, no
    redistribution, bot handling.
27. [ ] Limitations section names at least five concrete limits.
28. [ ] `main.ipynb` runs top to bottom from a clean kernel;
    `main.html` regenerated from it.

History and release

29. [ ] Conventional Commit messages, one logical change per commit,
    no tool or assistant names in messages (user rule).
30. [ ] Tags `v0-baseline` and `v1.0.0` (SemVer), GitHub release notes
    for each, CHANGELOG entry per tag, Zenodo DOI on `v1.0.0`.

## D.2 Commit and release practice

- **Conventional Commits 1.0.0** (VERIFIED):
  `<type>[optional scope]: <description>`, optional body and footers.
  `feat` maps to a MINOR release, `fix` to PATCH, and any commit with
  `!` or a `BREAKING CHANGE:` footer to MAJOR. Common extra types:
  `build, chore, ci, docs, style, refactor, perf, test`. The repo
  already follows this (e.g. `ci: check formatting...`,
  `data: record sizes...`). `data:` is a non-standard but harmless
  type; keep it consistent.
- **Small atomic commits**: one logical change, tests and code
  together, so `git bisect` and the audit trail work. (UNVERIFIED as a
  sourced claim; standard practice.)
- **SemVer 2.0.0** (VERIFIED): `0.y.z` is initial development where
  anything may change; `1.0.0` defines the stable public surface. The
  `v` prefix is a tag convention, not part of the version.
  `v0-baseline` is a named tag, not a SemVer version, which is fine.
  Suggested tags: `v0-baseline` (exists), `v0.1.0` (scaffold and data),
  `v0.2.0` (network, backbone, communities), `v0.3.0` (segmentation,
  recommender), `v1.0.0` (report, README results, DOI).
- **Keep a Changelog 1.1.0** (VERIFIED): for people, not machines;
  newest first; one entry per version with a date; groups Added,
  Changed, Deprecated, Removed, Fixed, Security; say whether SemVer is
  followed. Add an `[Unreleased]` section at the top while working.
- **GitHub release notes** (VERIFIED): `.github/release.yml` with
  `changelog.categories` maps PR labels to headings. For a solo repo
  without PRs, paste the CHANGELOG entry as the release body instead.
- **Zenodo DOI** (VERIFIED): repo must be public with a license; log in
  to Zenodo with GitHub, switch the repo on in Zenodo's GitHub
  settings, then create a GitHub release; Zenodo archives it and mints
  a DOI per release. Add the DOI badge and `doi:` in CITATION.cff.
  Wilson et al. also recommend archiving code in a DOI-issuing
  repository.

## E. Exemplar repositories (all opened 2026-12-22)

| Repo | What it does well | Borrow for this project |
|---|---|---|
| [karpathy/nanoGPT](https://github.com/karpathy/nanoGPT) | One-line scope statement; quick start before full reproduction; states hardware and runtime for each run (8xA100 ~4 days; ~3 min on one A100; CPU flags for laptops); baseline table with numbers | runtime + hardware per `make` step; "quick start on a sample month" path |
| [recommenders-team/recommenders](https://github.com/recommenders-team/recommenders) | Algorithm table (type, description, example notebook); benchmark table that states dataset, 75/25 split, k=10 and hardware first; notebooks ordered by task (00 quick start ... 06 benchmarks); uv install | results table layout for RQ3; evaluation setup line above the table |
| [lmcinnes/umap](https://github.com/lmcinnes/umap) | Research software with a JOSS paper; badges for version, license, build, coverage, docs, paper; Citation section with every paper; LICENSE, CODE_OF_CONDUCT, CONTRIBUTING, Makefile, `paper.md` | citation section; meaningful badge set |
| [snap-stanford/ogb](https://github.com/snap-stanford/ogb) | Graph-ML benchmark; short README (overview, install, data loaders, evaluators, citing); automatic dataset download with standard splits; BibTeX block | "one command downloads and verifies data"; standard split as a first-class object |
| [alan-turing-institute/reproducible-project-template](https://github.com/alan-turing-institute/reproducible-project-template) | Turing Way-based template: data raw/processed, models, notebooks, reports/figures, src, plus LICENSE (MIT code, CC BY 4.0 docs), CODE_OF_CONDUCT, CONTRIBUTING, CHANGES.md | licence split; changelog at root |

None of these is a single-author student portfolio project; I did not
find and open one I would rate as an exemplar, so this list leans on
research software. The pattern to copy is the same: a claim, a figure,
a table with uncertainty, exact commands.

## F. Sources

| Source | URL | Status |
|---|---|---|
| Cookiecutter Data Science v2, home and tree | https://cookiecutter-data-science.drivendata.org/ | VERIFIED |
| Cookiecutter Data Science, Opinions | https://cookiecutter-data-science.drivendata.org/opinions/ | VERIFIED |
| Wilson et al. 2017, Good enough practices in scientific computing, PLOS Comp Biol 13(6): e1005510 | https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1005510 | VERIFIED |
| Papers with Code, releasing-research-code (ML Code Completeness Checklist) | https://github.com/paperswithcode/releasing-research-code | VERIFIED |
| Papers with Code README template | https://raw.githubusercontent.com/paperswithcode/releasing-research-code/master/templates/README.md | VERIFIED |
| pyOpenSci, package structure (src vs flat, tests) | https://www.pyopensci.org/python-package-guide/package-structure-code/python-package-structure.html | VERIFIED |
| pyOpenSci, README best practices | https://www.pyopensci.org/python-package-guide/documentation/repository-files/readme-file-best-practices.html | VERIFIED |
| Scientific Python dev guide, style (ruff, pre-commit) | https://learn.scientific-python.org/development/guides/style/ | VERIFIED |
| Scientific Python dev guide, GitHub Actions | https://learn.scientific-python.org/development/guides/gha-basic/ | VERIFIED |
| PyPA, src layout vs flat layout | https://packaging.python.org/en/latest/discussions/src-layout-vs-flat-layout/ | VERIFIED |
| The Turing Way, README chapter | https://book.the-turing-way.org/project-design/pd-overview/project-repo/project-repo-readme | VERIFIED |
| Turing reproducible project template | https://github.com/alan-turing-institute/reproducible-project-template | VERIFIED |
| makeareadme.com | https://www.makeareadme.com/ | VERIFIED |
| Awesome README | https://github.com/matiassingers/awesome-readme | VERIFIED |
| GitHub Docs, About READMEs | https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-readmes | VERIFIED |
| GitHub Docs, CITATION files | https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-citation-files | VERIFIED |
| GitHub Docs, Zenodo DOI for releases | https://docs.github.com/en/repositories/archiving-a-github-repository/referencing-and-citing-content | VERIFIED |
| GitHub Docs, auto-generated release notes | https://docs.github.com/en/repositories/releasing-projects-on-github/automatically-generated-release-notes | VERIFIED |
| Binder docs, badges | https://mybinder.readthedocs.io/en/latest/howto/badges.html | VERIFIED (exact `badge_logo.svg` URL form UNVERIFIED) |
| PEP 8 | https://peps.python.org/pep-0008/ | VERIFIED |
| numpydoc format guide | https://numpydoc.readthedocs.io/en/latest/format.html | VERIFIED |
| Ruff settings (line-length, pydocstyle convention, max-doc-length, notebooks default) | https://docs.astral.sh/ruff/settings/ | VERIFIED |
| ruff-pre-commit (hook ids, rev v0.17.8) | https://github.com/astral-sh/ruff-pre-commit | VERIFIED |
| nbstripout (pre-commit hook, keep_output) | https://github.com/kynan/nbstripout | VERIFIED |
| nbQA | https://github.com/nbQA-dev/nbQA | VERIFIED |
| uv, locking and syncing | https://docs.astral.sh/uv/concepts/projects/sync/ | VERIFIED |
| Conventional Commits 1.0.0 | https://www.conventionalcommits.org/en/v1.0.0/ | VERIFIED |
| Keep a Changelog 1.1.0 | https://keepachangelog.com/en/1.1.0/ | VERIFIED |
| Semantic Versioning 2.0.0 | https://semver.org/ | VERIFIED |
| Exemplars: nanoGPT, recommenders, umap, ogb | URLs in Section E | VERIFIED |
| PEP 257, PEP 484 | https://peps.python.org/pep-0257/ , https://peps.python.org/pep-0484/ | UNVERIFIED (not opened) |
| codespell pre-commit rev v2.4.1 | https://github.com/codespell-project/codespell | UNVERIFIED |
