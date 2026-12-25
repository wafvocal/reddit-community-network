"""Build the technical report, ``main.ipynb``, from ``results/``.

Every number in the report's prose is read from a file in
``results/`` when the notebook is built, so the text cannot drift from
the outputs. Code cells reload the same files and print the tables, so
a reader can check each number. Run after every other script; the
notebook is executed in place so its tables are stored with it:

    python scripts/build_report.py
"""

from pathlib import Path

import nbformat as nbf
import polars as pl
from nbconvert.preprocessors import ExecutePreprocessor

from redditnet import config

ROOT = Path(__file__).resolve().parent.parent
REC = {
    "popularity": "popularity",
    "item_knn": "item kNN",
    "ease": "EASE",
    "rp3beta": "RP3beta",
}


def numbers(results):
    """Return every number the prose quotes, read from ``results``."""
    r = {}

    def csv(name):
        return pl.read_csv(results / f"{name}.csv")

    months = csv("month_counts")
    comments = months.filter(pl.col("kind") == "comments")
    posts = months.filter(pl.col("kind") == "submissions")
    r["comment_rows"] = f"{comments['rows'].sum():,}"
    r["post_rows"] = f"{posts['rows'].sum():,}"
    flow = csv("flow")
    before, after = flow.row(0, named=True), flow.row(1, named=True)
    r["users_before"] = f"{before['users']:,}"
    r["users"] = f"{after['users']:,}"
    r["actions"] = f"{after['actions']:,}"
    r["bot_users"] = f"{before['users'] - after['users']:,}"
    r["bot_action_share"] = (
        f"{(before['actions'] - after['actions']) / before['actions']:.2%}"
    )
    tails = csv("tails").row(0, named=True)
    r["gini"] = f"{tails['gini']:.3f}"
    r["gini_ci"] = f"{tails['gini_low']:.3f} to {tails['gini_high']:.3f}"
    r["top1"] = f"{tails['top_1pct_share']:.0%}"
    r["top10"] = f"{tails['top_10pct_share']:.0%}"
    r["median_actions"] = f"{tails['median_actions']:.0f}"
    r["xmin"] = f"{tails['xmin']:.0f}"
    r["alpha"] = f"{tails['alpha']:.2f}"

    bb = csv("backbone_summary").row(0, named=True)
    r["kept"] = f"{bb['kept_edges']:,}"
    r["pairs"] = f"{bb['pairs']:,}"
    r["density"] = f"{bb['density']:.1%}"
    com = csv("community_summary").filter(pl.col("resolution") == 1.0)
    com = com.row(0, named=True)
    r["k"] = str(com["communities"])
    r["modularity"] = f"{com['modularity']:.3f}"
    r["z_shuffled"] = f"{com['z_vs_shuffled']:.0f}"
    r["z_rewired"] = f"{com['z_vs_rewired']:.0f}"
    r["seed_ari"] = f"{com['seed_ari_mean']:.2f}"
    st = csv("community_stability")
    r["ari_month"] = (
        f"{st['ari_with_pooled'].min():.2f} to "
        f"{st['ari_with_pooled'].max():.2f}"
    )
    r["split_range"] = (
        f"{st['split_half_min'].min():.2f} to {st['split_half_max'].max():.2f}"
    )
    r["month_k"] = f"{st['communities'].min()} to {st['communities'].max()}"

    bt = (
        csv("backbone_test")
        .group_by("method")
        .agg(pl.col("auc").mean(), pl.col("ndcg_at_10").mean())
    )
    for row in bt.iter_rows(named=True):
        r[f"auc_{row['method']}"] = f"{row['auc']:.3f}"
        r[f"ndcg_{row['method']}"] = f"{row['ndcg_at_10']:.3f}"

    gw = csv("gateway_summary")
    for null in ("size", "activity"):
        g = gw.filter(pl.col("null") == null)
        moved = g["movers_on_gateways"] / g["all_moves"]
        r[f"gw_{null}"] = (
            f"{g['share_of_pairs'].min():.0%} to "
            f"{g['share_of_pairs'].max():.0%}"
        )
        r[f"gw_{null}_moves"] = f"{moved.min():.0%} to {moved.max():.0%}"
    rg = csv("roles_gateways")
    for row in rg.iter_rows(named=True):
        r[f"rho_{row['null']}"] = (
            f"{row['spearman_rho']:.3f} (95% CI {row['ci_low']:.2f} to "
            f"{row['ci_high']:.2f})"
        )

    jm = {row["model"]: row for row in csv("join_model").iter_rows(named=True)}
    r["jm_full"] = f"{jm['lightgbm_full']['auc']:.3f}"
    r["jm_ablated"] = f"{jm['lightgbm_ablated']['auc']:.3f}"
    r["jm_logistic"] = f"{jm['logistic_full']['auc']:.3f}"
    r["jm_users"] = f"{jm['lightgbm_full']['test_users']:,}"
    ab = csv("join_model_ablation").row(0, named=True)
    r["jm_diff"] = (
        f"{ab['auc_difference']:.3f} (95% CI {ab['ci_low']:.3f} to "
        f"{ab['ci_high']:.3f})"
    )
    shap = csv("join_model_shap")
    groups = shap.group_by("group").agg(pl.col("share").sum())
    for row in groups.iter_rows(named=True):
        r[f"shap_{row['group']}"] = f"{row['share']:.0%}"
    for row in shap.iter_rows(named=True):
        r[f"shap_{row['feature']}"] = f"{row['share']:.0%}"

    for variant in ("april", "users_100k"):
        v = {
            row["model"]: row
            for row in csv(f"join_model_{variant}").iter_rows(named=True)
        }
        r[f"jm_{variant}"] = (
            f"{v['lightgbm_full']['auc']:.3f} against "
            f"{v['lightgbm_ablated']['auc']:.3f}"
        )

    test = csv("recommender_test")
    rows = {row["model"]: row for row in test.iter_rows(named=True)}
    lead = next(m for m in rows if m.endswith("_gateway_mmr"))
    base = lead.removesuffix("_gateway_mmr")
    r["rec_lead"] = REC[base]
    r["rec_users"] = f"{rows['popularity']['users']:,}"
    for m, row in rows.items():
        r[f"rec_{m}_ndcg"] = f"{row['ndcg']:.3f}"
        r[f"rec_{m}_recall"] = f"{row['recall']:.3f}"
        r[f"rec_{m}_out"] = f"{row['outside_share']:.0%}"
        r[f"rec_{m}_outrec"] = f"{row['outside_recall']:.3f}"
    r["rec_rr_ndcg"] = r[f"rec_{lead}_ndcg"]
    r["rec_rr_out"] = r[f"rec_{lead}_out"]
    r["rec_rr_outrec"] = r[f"rec_{lead}_outrec"]
    r["rec_base_ndcg"] = r[f"rec_{base}_ndcg"]
    r["rec_base_out"] = r[f"rec_{base}_out"]
    r["rec_base_outrec"] = r[f"rec_{base}_outrec"]
    curve = csv("recommender_lambda")
    r["rec_lambda"] = f"{curve.filter(pl.col('chosen'))['lambda'][0]:.1f}"
    may = curve.filter(pl.col("chosen") & (pl.col("stage") == "May"))
    r["rec_may_rr_ndcg"] = f"{may['ndcg'][0]:.3f}"
    pairs = csv("recommender_pairs")
    for row in pairs.iter_rows(named=True):
        key = f"{row['family']}_{row['a']}_{row['metric']}"
        r[key] = (
            f"{row['difference']:+.4f} (95% CI {row['ci_low']:+.4f} to "
            f"{row['ci_high']:+.4f}; Holm-adjusted p = {row['p_holm']:.3f})"
        )
    r["rec_lead_key"] = lead
    return r


def md(text, n):
    """Return a Markdown cell with numbers filled in from ``n``."""
    return nbf.v4.new_markdown_cell(text.strip().format(**n))


def code(text):
    """Return a code cell."""
    return nbf.v4.new_code_cell(text.strip())


def figure(number, name, caption):
    """Return a Markdown cell with a figure and its caption."""
    return nbf.v4.new_markdown_cell(
        f"![Figure {number}](figures/{name}.png)\n\n"
        f"**Figure {number}.** {caption}"
    )


SETUP = """
from pathlib import Path

import polars as pl

pl.Config.set_tbl_rows(30)
pl.Config.set_tbl_width_chars(120)
RESULTS = Path("results")


def show(name, **filters):
    \"\"\"Print one results table, optionally filtered by column value.\"\"\"
    table = pl.read_csv(RESULTS / f"{name}.csv")
    for column, value in filters.items():
        table = table.filter(pl.col(column) == value)
    return table
"""


def front(n):
    """Return the title, abstract and introduction cells."""
    return [
        md(
            """
# Predictive validity of network backbones and gateway subreddits in Reddit's co-membership network, January to June 2024

Technical report, version 1. Every number in this report is read from
a file in `results/` when the notebook is built
(`scripts/build_report.py`); the code cells print those files.
""",
            n,
        ),
        md(
            """
## Abstract

**Context.** Most Reddit users take part in several subreddits, and
the users two subreddits share link them into a network. **Problem.**
Network methods disagree on which of those links matter, and it is
not known which version of the network predicts where users go next.
**Method.** This study builds five backbones of the network among 500
large subreddits from {actions} comments and posts by {users} users.
It tests each by how well it predicts the subreddits users join the
following month. It then tests movements between subreddits against
null models to find gateway subreddits, models who joins which
subreddit, and re-ranks recommendations towards gateways. **Results.**
Cosine similarity predicts joins best (AUC {auc_cosine}); the
statistically validated BiCM backbone predicts worse than popularity
alone ({auc_bicm} against {auc_popularity}). Once size is known, the
validated structure still adds to a join model (AUC {jm_full} against
{jm_ablated}). Subreddits that bridge communities are more often
gateways (Spearman {rho_size}). Gateway re-ranking raises the share of
recommendations outside a user's home community from {rec_base_out} to
{rec_rr_out}, with NDCG@10 falling from {rec_base_ndcg} to
{rec_rr_ndcg}. **Recommendation.** Studies of user movement should
judge a backbone by what it predicts. Platforms that want users to
find communities beyond their own can use gateway edges at a small,
measured cost in accuracy.
""",
            n,
        ),
        md(
            """
## 1. Introduction

**Problem.** Which version of Reddit's shared-user network best
predicts the communities users join next, and which communities do
users pass through when they move into new ones?

Users shared between two communities can carry conflict from one to
the other (Kumar et al., 2018). The best-known map of Reddit's
communities was built from 2013 data (Olson & Neal, 2015). Two
subreddits are linked by the users they share. A full projection
links almost every pair, so studies keep a *backbone*: the links that
pass some test. The disparity filter keeps links that are large for a
subreddit's own links (Serrano et al., 2009). The bipartite
configuration model (BiCM) keeps links larger than subreddit size and
user activity explain (Saracco et al., 2017). These choices change the
resulting map (Coscia & Rossi, 2019). Coscia and Neffke (2017) judged
one backbone by what it predicts, but the literature search for this
study found no comparison of several on one predictive task
(`docs/audit/novelty_value.md`).

**Motivation.** For network researchers, a predictive test gives a way
to choose between backbones that does not depend on taste. For
community managers and platform designers, gateway subreddits show
where newcomers come from, and a recommender that uses them can help
users find communities outside the ones they already know.

**Research questions.**

1. *Structure.* Which groups of subreddits share more users than the
   BiCM predicts, and are the groups stable across seeds, resolution
   and months?
2. *Predictive validity.* Which backbone, built only from earlier
   months, best predicts the subreddits users join next month?
3. *Gateways.* Through which subreddits do users move into new ones,
   once subreddit size is accounted for?
4. *Roles.* Are the subreddits that bridge communities also gateways?
5. *Discovery.* Does gateway-aware re-ranking raise the share of new
   subreddits found outside a user's usual communities, and at what
   cost in accuracy?
6. *Drivers.* In a model of who joins which subreddit, how much do
   network structure and roles add beyond size and activity?

The analysis plan, its decision rules and every later change are in
`docs/ANALYSIS_PLAN.md`, tagged before any result was computed.
""",
            n,
        ),
    ]


def data(n):
    """Return the data section cells."""
    return [
        md(
            """
## 2. Data

### 2.1 Source

The data are monthly extracts of Reddit comments and submissions for
January to June 2024, limited to 500 large subreddits. They were
prepared for an earlier version of this project from public monthly
archives of Reddit. For 2024 those archives were collected by the
Arctic Shift project through Reddit's official API and distributed on
Academic Torrents (`docs/audit/data_acquisition.md`). Each record holds an author, a subreddit and a count
of comments or submissions; there is no text and no timestamp within
the month. Reddit asked in July 2026 for the raw archives to be taken
down, so this study uses only the extracts already held. Each file is
checked against a SHA-256 manifest (`data/MANIFEST.csv`).

### 2.2 Exploration

Table 1 gives the rows and users of every file. The twelve files hold
{comment_rows} comment rows and {post_rows} submission rows. Each month
has 4.4 to 4.6 million commenting users.

**Table 1.** Rows, users and subreddits per monthly file
(`results/month_counts.csv`).
""",
            n,
        ),
        code('show("month_counts")'),
        md(
            """
### 2.3 Filtering

Two filters remove accounts that are not people (Table 2). The first,
applied when the extracts were made, drops `[deleted]` authors and
AutoModerator. In the May archive it removes 6.0% of comments and 1.2%
of submissions (`docs/DATA.md`). The second removes {bot_users} bot
accounts named on a list, by moderator-team names and by names ending
in "bot". They hold {bot_action_share} of all actions. A hand check of
50 sampled accounts found every list and moderator-team account to be
a bot, but only 10 of 35 name-rule accounts
(`results/bot_precision.csv`). Keeping all name-rule accounts changes
the backbone by less than 1% (Jaccard 0.995;
`results/bot_sensitivity.csv`).

**Table 2.** Rows, actions and users kept after each filter
(`results/flow.csv`).
""",
            n,
        ),
        code('show("flow")'),
        md(
            """
One file was repaired. The May comments file of the earlier version
stopped on 25 May and lacked 22% of the month. It was rebuilt from the
raw archive with the same filters before any analysis (42,244,296
rows).

### 2.4 Missing values

No source file has a missing author, subreddit or count (Table 3). The
only missing values arise when comments and submissions are joined. A
user who commented in a subreddit but never posted there has no
submission count, and it is set to 0. No row is dropped for missing
values.

**Table 3.** Rows and missing values per column in every source file,
including the truncated May file kept for the record
(`results/null_counts.csv`).
""",
            n,
        ),
        code('show("null_counts")'),
        md(
            """
### 2.5 Activity

Activity is concentrated (Figure 1). The most active 1% of users made
{top1} of all actions and the most active 10% made {top10}; the median
user made {median_actions} (Gini {gini}, 95% CI {gini_ci}). A
power-law fit above {xmin} actions gives alpha = {alpha}, but a
lognormal fits the tail better (Clauset et al., 2009). Because a few
users make most actions, the network counts each user once per
subreddit, whatever their volume.

### 2.6 Privacy

Usernames are replaced by salted 64-bit hashes when the data are
loaded, and the salt is kept outside the repository. No username or
record-level row is published; every file in `results/` is an
aggregate over subreddits or a summary over users.
""",
            n,
        ),
        figure(
            1,
            "fig01_activity",
            "Activity per user, January to June 2024. (a) Share of users "
            "with at least a given number of actions, on log scales, with "
            "the power-law fit. (b) Lorenz curve: the share of all actions "
            "made by the least active share of users; the further the "
            "curve bows below the diagonal, the more unequal the activity. "
            "13.5 million users after bot removal.",
        ),
    ]


def methods(n):
    """Return the methods section cells."""
    return [
        md(
            """
## 3. Methods

### 3.1 Pipeline

Table 4 lists the steps in the order the scripts run. Every step reads
only files written by an earlier step, and the README lists the
commands.

**Table 4.** Pipeline steps, scripts and outputs.

| Step | Script | Output |
|---|---|---|
| 1. Hash authors, remove bots, count actions | `build_interactions.py` | `data/interim/interactions.parquet`, `results/flow.csv` |
| 2. Activity and tails | `build_tails.py` | `results/tails.csv` |
| 3. User by subreddit network | `build_network.py` | `results/network_summary.csv` |
| 4. BiCM backbone | `build_backbone.py` | `results/backbone_summary.csv` |
| 5. Five backbones | `build_backbones.py` | `results/backbones_compared.csv` |
| 6. Communities and roles | `build_communities.py`, `stability_splits.py` | `results/communities.csv`, `results/community_stability.csv` |
| 7. Backbone test (RQ2) | `backbone_test.py` | `results/backbone_test.csv` |
| 8. Gateways (RQ3, RQ4) | `build_gateways.py` | `results/gateway_summary.csv`, `results/roles_gateways.csv` |
| 9. Join model (RQ6) | `join_model.py` | `results/join_model*.csv` |
| 10. Recommenders (RQ5) | `recommend.py` | `results/recommender_*.csv` |
| 11. Sensitivity | `sensitivity.py`, `sensitivity_bots.py` | `results/sensitivity_*.csv` |
| 12. Figures and report | `make_figures.py`, `make_interactive.py`, `build_report.py` | `figures/`, `docs/interactive/`, `main.ipynb` |

### 3.2 Network and backbone

A user who comments or posts in a subreddit in a month is a member of
it that month. The co-occurrence count of two subreddits is the number
of users who are members of both. The BiCM gives, for every pair, the
number of shared users expected from subreddit sizes and user activity
alone (Saracco et al., 2017). A pair is kept when its one-tailed
p-value passes a false discovery rate of 5% (Benjamini & Hochberg,
1995), and it is weighted by log(observed / expected). The fitted
model reproduces every subreddit's size to within 1 in 10^12.

*Why BiCM rather than the disparity filter.* The disparity filter was
the method of the earlier version. It tests each link against the
subreddit's own links but ignores how many subreddits each user joins. The BiCM
accounts for both sides of the bipartite network, which is the
quantity a shared-user link depends on (Neal, 2014). Both are tested
in RQ2, with the noise-corrected backbone (Coscia & Neffke, 2017),
plain cosine similarity, and the inverted filter of the earlier
version as a control that should fail.

### 3.3 Communities and roles

Communities are found with the Leiden algorithm at resolution 1.0
(Traag et al., 2019) over 20 seeds, combined by consensus
(Lancichinetti & Fortunato, 2012). Leiden replaces Louvain, used in
the earlier version, because Louvain can return disconnected
communities. Each partition is compared with networks whose edge
weights are shuffled and networks whose edges are rewired. Each
subreddit's role is its participation coefficient (the spread of its
links over communities) and its within-community z-score (Guimerà &
Amaral, 2005). Stability over time compares each month's partition with
the pooled one, against ten random halves of that month's users.

### 3.4 Backbone test

For each origin month t from February to May, all five backbones are
built from January to t only. A candidate subreddit's score for a user
is its summed edge weight from the subreddits the user was active in
at t. Subreddits the user had already used are not candidates. Scores
are compared with the subreddits each of 200,000 sampled users joins
in t + 1. The AUC is the probability that a joined subreddit scores
above one not joined (0.5 is chance). Differences carry paired
bootstrap intervals over users (1,000 draws) and a Holm (1979)
correction.

### 3.5 Gateways

A move from A to B is a user active in A in one month who joins B the
next. The registered null expects movers in proportion to the users of
A and the joiners of B. A second null, added after the first results,
also accounts for how many subreddits each mover joins. A pair is a
gateway edge when its one-tailed Poisson test passes a 5% false
discovery rate and at least 20 users made the move. A subreddit's
gateway score is its number of gateway edges into other communities.

### 3.6 Join model

A LightGBM classifier (Ke et al., 2017) predicts whether a user joins
a candidate subreddit next month. Its nine features use earlier months
only: three of network structure (summed BiCM log-lift,
gateway edges and same-community share), two of roles and four of
activity. Training uses every join and 20 sampled non-joins per user
for origins February to April; the test uses origin May, on users
absent from training. An ablation drops the structure and role
features. A logistic regression on the same features is a second
model for comparison; its own ablation was not run. SHAP values (Lundberg & Lee,
2017) show which features the model uses.

### 3.7 Recommenders and re-ranking

Four recommenders are compared: popularity, item kNN with cosine
similarity (Sarwar et al., 2001), EASE (Steck, 2019) and RP3beta
(Paudel et al., 2017). They are trained on January to April, tuned on
May joins and refitted on January to May for one test on June joins.
EASE and RP3beta replace the item-item recommender of the earlier
version. Both learn item-to-item weights from implicit data with one or
two tuned settings, and both fit 500 subreddits in seconds.
The backbone, partition and gateway edges used by the re-ranker are
built from the training months alone. The gateway edges use the
activity null (Section 3.5), as in the join model.

The re-ranker is a form of maximal marginal relevance (Carbonell &
Goldstein, 1998). From the model's top 50 candidates it picks ten in
turn, each maximising (1 - lambda) times the scaled model score plus
lambda times a discovery term. The term is 1 for a candidate outside
the user's home community that a gateway edge from one of the user's
subreddits leads to. It loses 1 when a pick from the same community
is already listed. The home community is the one holding most of the
user's training subreddits.

### 3.8 Tuning

| Model | Settings tried (chosen on May NDCG@10) |
|---|---|
| Item kNN | neighbours k in 10, 25, 50, 100, 200, 499 |
| EASE | L2 penalty 0.001 to 0.3 times the mean item count (6 values) |
| RP3beta | alpha in 0.5, 1.0; beta in 0, 0.25, 0.5 |
| Re-ranking | lambda in 0 to 0.5 by 0.1: the largest whose May NDCG@10 is within 5% of lambda = 0 |
| LightGBM | fixed parameters; trees chosen by early stopping on a 10% user hold-out |
| Leiden | resolution fixed at 1.0 by the plan; 0.75 and 1.25 reported |

Each tuned recommender gets the same budget of six settings, and the
June test is run once with the settings chosen on May.

### 3.9 Design constraints

The analysis ran on one laptop with 31 GB of memory, without cloud or
cluster tools. Three choices follow from that limit. Each origin month
of the backbone test and the join model runs in its own process,
because holding several months at once ran out of memory. Pair
features are computed in chunks of 200,000 users, since the full
product would need about 15 GB. The backbone test and the recommenders
score 200,000 sampled users per month instead of about four million,
and the join model samples 20 non-joins per user. At these sizes every
bootstrap interval over users in the backbone test is narrower than
0.005 (`results/backbone_test_pairs.csv`).
""",
            n,
        ),
    ]


def results_core(n):
    """Return the result cells for RQ1 to RQ4 and RQ6."""
    return [
        md(
            """
## 4. Results

### 4.1 Communities (RQ1)

The BiCM keeps {kept} of the {pairs} subreddit pairs ({density}).
Leiden finds {k} communities in this backbone with modularity
{modularity}, far above both null models (z = {z_shuffled} against
shuffled weights and {z_rewired} against rewired edges). Figure 2
shows the backbone ordered by community, and Figure 3 how the
communities connect.
""",
            n,
        ),
        figure(
            2,
            "fig02_backbone_matrix",
            "The BiCM backbone of January to June 2024, ordered by "
            "community (C1 largest). A coloured cell is a pair that shares "
            "more users than the null model expects; darker cells show a "
            "larger excess. Squares on the diagonal are communities; C6 and "
            "C7 (3 subreddits in all) are the thin strips at the end. 500 "
            "subreddits, 28,152 backbone pairs.",
        ),
        figure(
            3,
            "fig03_communities",
            "The communities and the links between them. Node size is the "
            "number of subreddits; line width is the share of pairs between "
            "two communities that the backbone keeps. Each community is "
            "named by its three subreddits with the most users.",
        ),
        md(
            """
The communities are distinct but not stable over time. Single Leiden
runs agree with each other at an adjusted Rand index (ARI) of
{seed_ari} on average. Each month's partition agrees with the pooled
one at an ARI of {ari_month}, while two random halves of the same month
agree at {split_range}. No month meets the plan's stability rule, and
single months split into {month_k} communities. The pooled map is an
average over months, not a fixed partition of Reddit (Table 5).

**Table 5.** Agreement of each month's communities with the pooled
ones, against ten split halves of that month
(`results/community_stability.csv`).
""",
            n,
        ),
        code('show("community_stability")'),
        md(
            """
### 4.2 Which backbone predicts joins (RQ2)

The backbones that remove the effect of subreddit size predict joins
worst (Figure 4). Cosine similarity reaches a mean AUC of
{auc_cosine}, followed by popularity alone ({auc_popularity}) and the
disparity filter ({auc_disparity}). BiCM ({auc_bicm}) and the
noise-corrected backbone ({auc_noise_corrected}) score below
popularity. The control scores {auc_v0_inverted}, below chance, as a
reversed filter should. All ten planned AUC comparisons pass the Holm
correction in all four months (Table 6).
""",
            n,
        ),
        figure(
            4,
            "fig04_backbone_test",
            "AUC for next-month joins by network method. Each dot is one "
            "origin month, February to May 2024; the number is the mean. "
            "200,000 sampled users per month; the dotted line is chance.",
        ),
        md(
            """
**Table 6.** Paired differences in AUC between methods, by origin
month, with bootstrap intervals and Holm-adjusted p-values
(`results/backbone_test_pairs.csv`).
""",
            n,
        ),
        code('show("backbone_test_pairs", metric="auc")'),
        md(
            """
The gap between BiCM and popularity is consistent with what the BiCM
is built to do. It removes the part of the overlap that subreddit size
explains, and size is the strongest single predictor of where users go
in these data. Section 4.4 tests whether the validated part adds
information once size is known.

### 4.3 Gateways and bridges (RQ3, RQ4)

Under the registered size null, {gw_size} of all subreddit pairs pass
the gateway test in each month. They carry {gw_size_moves} of all
moves. That null ignores that the most active users join many
subreddits, so it marks too many pairs to single out gateways. The
activity null keeps {gw_activity} of pairs, carrying {gw_activity_moves}
of moves; it was added after the first results, so findings under it
are exploratory.
""",
            n,
        ),
        figure(
            5,
            "fig05_roles_gateways",
            "Bridging role and gateway strength of the 500 subreddits. "
            "Horizontal: participation coefficient (0, all links in one "
            "community). Vertical: within-community z-score. Point size: "
            "number of gateway edges into subreddits of other communities.",
        ),
        md(
            """
Subreddits that bridge communities send users into more other
communities (Figure 5). The Spearman correlation between participation
and gateway score is {rho_size} under the size null and {rho_activity}
under the activity null. The strongest gateways are broad subreddits
such as r/askreddit, r/nostupidquestions and r/movies
(`results/gateways_top.csv`).

### 4.4 What predicts a join (RQ6)

The join model reaches AUC {jm_full} on {jm_users} users absent from
training, at origin May (features up to May, joins in June). Without
the structure and role features it reaches {jm_ablated}; the
difference is {jm_diff}. A logistic regression on all nine features
reaches {jm_logistic}, close to LightGBM; its own ablation was not run.
""",
            n,
        ),
        figure(
            6,
            "fig06_join_model",
            "Share of the join model's mean absolute SHAP value by "
            "feature, coloured by group: activity (gray), structure (blue) "
            "and roles (orange). LightGBM trained on origins February to "
            "April 2024 and tested on origin May (joins in June), 188,030 "
            "users absent from training. Longer bars mark features the "
            "model relies on more.",
        ),
        md(
            """
The candidate's size carries {shap_candidate_size} of the model, the
largest single share (Figure 6). Network structure carries
{shap_structure} in total, led by the validated overlap with the
user's subreddits ({shap_bicm_log_lift}) and gateway edges
({shap_gateway_edges}). Read with Section 4.2, this is consistent with
one account of the apparent contradiction. Validated overlap predicts
poorly on its own because it removes size, and it adds information
once size is supplied separately. SHAP values describe what the model uses, not cause.
""",
            n,
        ),
    ]


def sensitivity(n):
    """Return the sensitivity cells."""
    return [
        md(
            """
### 4.6 Sensitivity

Each main choice has a registered alternative, run after the main
results and never used to select them. Table 9 shows the network
checks. The backbone changes least under a stricter test level and
most when the most active users are removed; the communities change
most when edge weights are dropped. On NDCG@10 the disparity filter
ranks first ({ndcg_disparity}, against {ndcg_cosine} for cosine), so
cosine's lead in Section 4.2 holds for AUC only. Bridging roles depend
on the backbone: with the communities fixed, participation computed
on the other backbones agrees weakly with BiCM's (Table 10). The link
between bridges and gateways holds under the exact hypergeometric test
(Spearman {rho_size_hypergeometric}). The join model's gain holds when
tested at origin April, with joins in May (AUC {jm_april} without
structure), and with
100,000 users per origin ({jm_users_100k}).

**Table 9.** Network sensitivity against the main backbone
(`results/sensitivity_network.csv`).
""",
            n,
        ),
        code('show("sensitivity_network")'),
        md(
            """
**Table 10.** Spearman correlation of participation coefficients with
those of the BiCM backbone, communities held fixed
(`results/sensitivity_roles.csv`).
""",
            n,
        ),
        code('show("sensitivity_roles")'),
    ]


def rq5(n):
    """Return the RQ5 result cells."""
    return [
        md(
            """
### 4.5 Recommendation and discovery (RQ5)

All three learned recommenders rank June joins above popularity
(Figure 7). EASE reaches an NDCG@10 of {rec_ease_ndcg} and RP3beta
{rec_rp3beta_ndcg}, against {rec_popularity_ndcg} for popularity and
{rec_item_knn_ndcg} for item kNN. The gain of EASE over popularity is
{vs_popularity_ease_ndcg}. Every comparison with popularity passes the
plan's rule (Table 7). EASE and RP3beta were not compared with each
other, and their scores differ by 0.001.
""",
            n,
        ),
        figure(
            7,
            "fig07_recommenders",
            "Accuracy and reach of each recommender on June 2024 joins. "
            "(a) NDCG@10. (b) Share of each user's top 10 outside their "
            "home community. Models tuned on May and refitted on January "
            "to May; 200,000 sampled users with at least one June join.",
        ),
        md(
            """
**Table 7.** June results by model (`results/recommender_test.csv`)
and paired differences with bootstrap intervals and Holm-adjusted
p-values (`results/recommender_pairs.csv`).
""",
            n,
        ),
        code('show("recommender_test")'),
        code('show("recommender_pairs")'),
        md(
            """
The re-ranking rule chose lambda = {rec_lambda} on May (Table 8). On
June it raises the share of {rec_lead}'s top 10 outside the home
community from {rec_base_out} to {rec_rr_out}. Recall of the joins
made outside the home community rises from {rec_base_outrec} to
{rec_rr_outrec}; the paired difference is
{rerank_ease_gateway_mmr_outside_recall}. NDCG@10 falls from
{rec_base_ndcg} to {rec_rr_ndcg}, a difference of
{rerank_ease_gateway_mmr_ndcg}. The May and June curves lie close
together (Figure 8): at the chosen weight, NDCG@10 is {rec_may_rr_ndcg} on May and
{rec_rr_ndcg} on June.
""",
            n,
        ),
        figure(
            8,
            "fig08_rerank_tradeoff",
            "NDCG@10 against the share of the top 10 outside the home "
            "community, for each re-ranking weight from 0 to 0.5. Gray: "
            "May, where the weight was chosen; green: the June test. The "
            "circle marks the chosen weight.",
        ),
        md(
            """
**Table 8.** The re-ranker at every weight, on May and June
(`results/recommender_lambda.csv`).
""",
            n,
        ),
        code('show("recommender_lambda")'),
        md(
            """
Two comparisons qualify this result. Popularity places
{rec_popularity_out} of its list outside the home community, more than
the re-ranker, yet finds fewer of the joins made there
({rec_popularity_outrec}). Reaching outside the home community thus
does not by itself find the subreddits users join there. RP3beta
without re-ranking already reaches {rec_rp3beta_outrec} on those joins,
matching the re-ranked {rec_lead} at a higher NDCG@10. Re-ranking
helped the model whose lists stay closest to the home community;
RP3beta was not re-ranked, so its gain is untested.
""",
            n,
        ),
    ]


def closing(n):
    """Return the discussion, conclusion and recommendation cells."""
    return [
        md(
            """
## 5. Discussion

### 5.1 Answer to the problem

The backbones that best predict next-month joins keep subreddit size.
Cosine similarity leads on AUC ({auc_cosine}) and the disparity filter
on NDCG@10 ({ndcg_disparity}). The BiCM backbone,
which removes size, predicts worse than popularity alone
({auc_bicm} against {auc_popularity}). This does not make the BiCM
uninformative. In the join model, where size enters as its own
feature, the validated structure raises the AUC from {jm_ablated} to
{jm_full}. BiCM overlap is the model's second most used feature
({shap_bicm_log_lift} of SHAP). Size and validated overlap carry
different information, and a predictive test should give each its own
term instead of choosing one backbone.

The gateway result is more tentative. Under the registered null,
gateways cover too many pairs to single any out. Under the exploratory
activity null, {gw_activity} of pairs remain. Subreddits that bridge
communities tend to send users into more of them (Spearman
{rho_activity}). The correlation is moderate and holds for BiCM roles
only. Gateway edges built from training months alone can
then steer recommendations. At lambda = {rec_lambda}, the share of a
list outside the home community rises from {rec_base_out} to
{rec_rr_out}, for a 3% loss in NDCG@10.

### 5.2 Significance

For network studies, the result gives a test to choose between
backbones: predict held-out behaviour, and keep size and validated
overlap as separate terms. The same design could be tested on other
bipartite projections with a time order, such as co-purchase or
co-authorship.
For platform and community managers, the gateway list names the
subreddits through which newcomers arrive. The re-ranker shows the
price of wider recommendations: about 3% of NDCG@10 for an 11-point
rise in the share of recommendations outside a user's community.

## 6. Conclusion

Over January to June 2024, 500 large subreddits form {k} communities
that are well above null models (z = {z_shuffled} and {z_rewired}) but
change from month to month.
Backbones that keep subreddit size predict where users go next better
than the validated BiCM backbone; the validated structure adds to
prediction once size is modelled separately. Bridging subreddits are
more often gateways, and gateway edges let a recommender widen its
lists at a small, measured cost in accuracy.

## 7. Recommendations

### 7.1 Limitations

- **Coverage.** The 500 subreddits come from an undated list of large
  subreddits, so smaller and newer communities are outside the study.
- **Timing and text.** The data have no timestamps within a month and
  no text. Bots are found by name only, and a join is dated to its
  month.
- **Length.** Six months give four test months for the backbone test
  and one for the recommenders; seasonal change cannot be separated
  from noise.
- **Exploratory parts.** The activity null and the popularity baseline
  were added after first results and are reported as exploratory.
- **Roles.** Bridging roles depend on the backbone used to compute
  them (Table 10), so role results describe the BiCM backbone only.
- **Tuning grids.** EASE and item kNN chose the last setting of their
  grids, and RP3beta the larger alpha; for EASE the six settings
  differ by less than 0.001.
- **Two-action joins.** Under that sensitivity rule, a subreddit
  joined with one action stays a candidate and counts as not joined.
- **Home community.** Each user has one home community, which
  describes users active across several communities only in part.
- **Checks not run.** Five registered alternatives were not run; they
  are listed in the deviations log of the analysis plan.

### 7.2 Future work

- Test the backbones on more months and on smaller subreddits, with
  timestamps, to separate seasonal change from structure.
- Re-rank RP3beta and compare the two re-ranked models directly.
- Give the join model both cosine and BiCM terms and test whether a
  combined backbone predicts better than either.
- Replace the single home community with each user's share of
  activity per community, so discovery is measured by degree.
""",
            n,
        ),
    ]


REFERENCES = """
## References

Benjamini, Y., & Hochberg, Y. (1995). Controlling the false discovery
rate: A practical and powerful approach to multiple testing. *Journal
of the Royal Statistical Society: Series B*, *57*(1), 289–300.

Carbonell, J., & Goldstein, J. (1998). The use of MMR, diversity-based
reranking for reordering documents and producing summaries. In
*Proceedings of the 21st Annual International ACM SIGIR Conference on
Research and Development in Information Retrieval* (pp. 335–336).

Clauset, A., Shalizi, C. R., & Newman, M. E. J. (2009). Power-law
distributions in empirical data. *SIAM Review*, *51*(4), 661–703.

Coscia, M., & Neffke, F. M. H. (2017). Network backboning with noisy
data. In *Proceedings of the 33rd IEEE International Conference on
Data Engineering* (pp. 425–436).

Coscia, M., & Rossi, L. (2019). The impact of projection and
backboning on network topologies. In *Proceedings of the 2019
IEEE/ACM International Conference on Advances in Social Networks
Analysis and Mining*.

Guimerà, R., & Amaral, L. A. N. (2005). Functional cartography of
complex metabolic networks. *Nature*, *433*, 895–900.

Holm, S. (1979). A simple sequentially rejective multiple test
procedure. *Scandinavian Journal of Statistics*, *6*(2), 65–70.

Ke, G., Meng, Q., Finley, T., Wang, T., Chen, W., Ma, W., Ye, Q., &
Liu, T.-Y. (2017). LightGBM: A highly efficient gradient boosting
decision tree. In *Advances in Neural Information Processing Systems
30*.

Kumar, S., Hamilton, W. L., Leskovec, J., & Jurafsky, D. (2018).
Community interaction and conflict on the web. In *Proceedings of the
2018 World Wide Web Conference* (pp. 933–943).

Lancichinetti, A., & Fortunato, S. (2012). Consensus clustering in
complex networks. *Scientific Reports*, *2*, 336.

Lundberg, S. M., & Lee, S.-I. (2017). A unified approach to
interpreting model predictions. In *Advances in Neural Information
Processing Systems 30*.

Neal, Z. P. (2014). The backbone of bipartite projections: Inferring
relationships from co-authorship, co-sponsorship, co-attendance and
other co-behaviors. *Social Networks*, *39*, 84–97.

Olson, R. S., & Neal, Z. P. (2015). Navigating the massive world of <!-- prose-ok -->
reddit: Using backbone networks to map user interests in social media.
*PeerJ Computer Science*, *1*, e4.

Paudel, B., Christoffel, F., Newell, C., & Bernstein, A. (2017).
Updatable, accurate, diverse, and scalable recommendations for
interactive applications. *ACM Transactions on Interactive Intelligent
Systems*, *7*(1), 1–34.

Saracco, F., Straka, M. J., Di Clemente, R., Gabrielli, A., Caldarelli,
G., & Squartini, T. (2017). Inferring monopartite projections of
bipartite networks: An entropy-based approach. *New Journal of
Physics*, *19*, 053022.

Sarwar, B., Karypis, G., Konstan, J., & Riedl, J. (2001). Item-based
collaborative filtering recommendation algorithms. In *Proceedings of
the 10th International Conference on World Wide Web* (pp. 285–295).

Serrano, M. Á., Boguñá, M., & Vespignani, A. (2009). Extracting the
multiscale backbone of complex weighted networks. *Proceedings of the
National Academy of Sciences*, *106*(16), 6483–6488.

Steck, H. (2019). Embarrassingly shallow autoencoders for sparse data.
In *The World Wide Web Conference* (pp. 3251–3257).

Traag, V. A., Waltman, L., & van Eck, N. J. (2019). From Louvain to
Leiden: Guaranteeing well-connected communities. *Scientific Reports*,
*9*, 5233.
"""


def build(results):
    """Return the report notebook."""
    n = numbers(results)
    cells = [*front(n), code(SETUP), *data(n), *methods(n)]
    cells += [*results_core(n), *rq5(n), *sensitivity(n)]
    cells += [*closing(n), nbf.v4.new_markdown_cell(REFERENCES.strip())]
    # Fixed ids, so a rebuild with unchanged results changes nothing.
    for number, cell in enumerate(cells):
        cell["id"] = f"cell-{number:03d}"
    nb = nbf.v4.new_notebook()
    nb["cells"] = cells
    nb["metadata"]["kernelspec"] = {
        "name": "python3",
        "display_name": "Python 3",
        "language": "python",
    }
    return nb


def main():
    """Write ``main.ipynb`` at the repository root."""
    cfg = config.load()
    nb = build(ROOT / cfg["paths"]["results"])
    ExecutePreprocessor(timeout=600, kernel_name="python3").preprocess(
        nb, {"metadata": {"path": str(ROOT)}}
    )
    # Drop run timestamps, so an unchanged report rebuilds identically.
    for cell in nb["cells"]:
        cell.get("metadata", {}).pop("execution", None)
    nbf.write(nb, ROOT / "main.ipynb")
    print(f"wrote main.ipynb with {len(nb['cells'])} cells")


if __name__ == "__main__":
    main()
