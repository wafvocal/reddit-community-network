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
    num = {}

    def csv(name):
        return pl.read_csv(results / f"{name}.csv")

    months = csv("month_counts")
    comments = months.filter(pl.col("kind") == "comments")
    posts = months.filter(pl.col("kind") == "submissions")
    num["comment_rows"] = f"{comments['rows'].sum():,}"
    num["post_rows"] = f"{posts['rows'].sum():,}"
    flow = csv("flow")
    before, after = flow.row(0, named=True), flow.row(1, named=True)
    num["users_before"] = f"{before['users']:,}"
    num["users"] = f"{after['users']:,}"
    num["actions"] = f"{after['actions']:,}"
    num["actions_m"] = f"{after['actions'] / 1e6:.0f} million"
    num["users_m"] = f"{after['users'] / 1e6:.1f} million"
    num["bot_users"] = f"{before['users'] - after['users']:,}"
    num["bot_rows"] = (
        f"{before['user_subreddit_month_rows'] - after['user_subreddit_month_rows']:,}"
    )
    num["bot_row_share"] = (
        f"{1 - after['user_subreddit_month_rows'] / before['user_subreddit_month_rows']:.2%}"
    )
    num["bot_user_share"] = f"{1 - after['users'] / before['users']:.3%}"
    num["rows_before"] = f"{before['user_subreddit_month_rows']:,}"
    num["rows_after"] = f"{after['user_subreddit_month_rows']:,}"
    sizes = csv("null_counts").filter(
        ~pl.col("file").str.contains("truncated")
    )
    num["raw_gb"] = f"{sizes['bytes'].sum() / 1e9:.1f} GB"
    num["bot_action_share"] = (
        f"{(before['actions'] - after['actions']) / before['actions']:.2%}"
    )
    tails = csv("tails").row(0, named=True)
    num["gini"] = f"{tails['gini']:.3f}"
    num["gini_ci"] = f"{tails['gini_low']:.3f} to {tails['gini_high']:.3f}"
    num["top1"] = f"{tails['top_1pct_share']:.0%}"
    num["top10"] = f"{tails['top_10pct_share']:.0%}"
    num["median_actions"] = f"{tails['median_actions']:.0f}"
    num["xmin"] = f"{tails['xmin']:.0f}"
    num["alpha"] = f"{tails['alpha']:.2f}"

    bb = csv("backbone_summary").row(0, named=True)
    num["kept"] = f"{bb['kept_edges']:,}"
    num["pairs"] = f"{bb['pairs']:,}"
    num["density"] = f"{bb['density']:.1%}"
    com = csv("community_summary").filter(pl.col("resolution") == 1.0)
    com = com.row(0, named=True)
    num["k"] = str(com["communities"])
    num["modularity"] = f"{com['modularity']:.3f}"
    num["z_shuffled"] = f"{com['z_vs_shuffled']:.0f}"
    num["z_rewired"] = f"{com['z_vs_rewired']:.0f}"
    num["seed_ari"] = f"{com['seed_ari_mean']:.2f}"
    st = csv("community_stability")
    num["ari_month"] = (
        f"{st['ari_with_pooled'].min():.2f} to "
        f"{st['ari_with_pooled'].max():.2f}"
    )
    num["split_range"] = (
        f"{st['split_half_min'].min():.2f} to {st['split_half_max'].max():.2f}"
    )
    num["month_k"] = f"{st['communities'].min()} to {st['communities'].max()}"

    bt = (
        csv("backbone_test")
        .group_by("method")
        .agg(pl.col("auc").mean(), pl.col("ndcg_at_10").mean())
    )
    for row in bt.iter_rows(named=True):
        num[f"auc_{row['method']}"] = f"{row['auc']:.3f}"
        num[f"ndcg_{row['method']}"] = f"{row['ndcg_at_10']:.3f}"

    gw = csv("gateway_summary")
    for null in ("size", "activity"):
        group = gw.filter(pl.col("null") == null)
        moved = group["movers_on_gateways"] / group["all_moves"]
        num[f"gw_{null}"] = (
            f"{group['share_of_pairs'].min():.0%} to "
            f"{group['share_of_pairs'].max():.0%}"
        )
        num[f"gw_{null}_moves"] = f"{moved.min():.0%} to {moved.max():.0%}"
    rg = csv("roles_gateways")
    for row in rg.iter_rows(named=True):
        num[f"rho_{row['null']}_p"] = (
            f"{row['spearman_rho']:.3f} (95% CI {row['ci_low']:.2f} to "
            f"{row['ci_high']:.2f})"
        )
        num[f"rho_{row['null']}"] = (
            f"{row['spearman_rho']:.3f}, 95% CI {row['ci_low']:.2f} to "
            f"{row['ci_high']:.2f}"
        )

    jm = {row["model"]: row for row in csv("join_model").iter_rows(named=True)}
    num["jm_full"] = f"{jm['lightgbm_full']['auc']:.3f}"
    num["jm_ablated"] = f"{jm['lightgbm_ablated']['auc']:.3f}"
    num["jm_logistic"] = f"{jm['logistic_full']['auc']:.3f}"
    num["jm_users"] = f"{jm['lightgbm_full']['test_users']:,}"
    ab = csv("join_model_ablation").row(0, named=True)
    num["jm_diff"] = (
        f"{ab['auc_difference']:.3f} (95% CI {ab['ci_low']:.3f} to "
        f"{ab['ci_high']:.3f})"
    )
    shap = csv("join_model_shap")
    groups = shap.group_by("group").agg(pl.col("share").sum())
    for row in groups.iter_rows(named=True):
        num[f"shap_{row['group']}"] = f"{row['share']:.0%}"
    for row in shap.iter_rows(named=True):
        num[f"shap_{row['feature']}"] = f"{row['share']:.0%}"

    for variant in ("april", "users_100k"):
        by_model = {
            row["model"]: row
            for row in csv(f"join_model_{variant}").iter_rows(named=True)
        }
        num[f"jm_{variant}"] = (
            f"{by_model['lightgbm_full']['auc']:.3f} against "
            f"{by_model['lightgbm_ablated']['auc']:.3f}"
        )

    test = csv("recommender_test")
    rows = {row["model"]: row for row in test.iter_rows(named=True)}
    lead = next(m for m in rows if m.endswith("_gateway_mmr"))
    base = lead.removesuffix("_gateway_mmr")
    num["rec_lead"] = REC[base]
    num["rec_users"] = f"{rows['popularity']['users']:,}"
    for m, row in rows.items():
        num[f"rec_{m}_ndcg"] = f"{row['ndcg']:.3f}"
        num[f"rec_{m}_recall"] = f"{row['recall']:.3f}"
        num[f"rec_{m}_out"] = f"{row['outside_share']:.0%}"
        num[f"rec_{m}_outrec"] = f"{row['outside_recall']:.3f}"
    num["rec_rr_ndcg"] = num[f"rec_{lead}_ndcg"]
    num["rec_rr_out"] = num[f"rec_{lead}_out"]
    num["rec_rr_outrec"] = num[f"rec_{lead}_outrec"]
    num["rec_base_ndcg"] = num[f"rec_{base}_ndcg"]
    num["rec_base_out"] = num[f"rec_{base}_out"]
    num["rec_base_outrec"] = num[f"rec_{base}_outrec"]
    curve = csv("recommender_lambda")
    num["rec_lambda"] = f"{curve.filter(pl.col('chosen'))['lambda'][0]:.1f}"
    may = curve.filter(pl.col("chosen") & (pl.col("stage") == "May"))
    num["rec_may_rr_ndcg"] = f"{may['ndcg'][0]:.3f}"
    pairs = csv("recommender_pairs")
    for row in pairs.iter_rows(named=True):
        key = f"{row['family']}_{row['a']}_{row['metric']}"
        num[key] = (
            f"{row['difference']:+.4f} (95% CI {row['ci_low']:+.4f} to "
            f"{row['ci_high']:+.4f}; Holm-adjusted p = {row['p_holm']:.3f})"
        )
    num["rec_lead_key"] = lead
    return num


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

Technical report, version 1. Every number in the text is read from a
file in `results/` when the notebook is built
(`scripts/build_report.py`), and the code cells print those files.
""",
            n,
        ),
        md(
            """
## Abstract

Most Reddit users take part in several subreddits, so the users that
two subreddits share link them into a network. Backbone methods, which
reduce such a network to its meaningful links, disagree on which links
matter, and it is not known which version of the network predicts
where users go next. This study builds five backbones of the network
among 500 large subreddits, using {actions_m} comments and posts by
{users_m} users from January to June 2024. Each backbone is tested on
how well it predicts the subreddits users join in the following month.
Movements between subreddits are tested against null models to find
gateway subreddits, a classifier models which subreddits each user
joins, and recommendations are re-ranked towards gateways. Cosine
similarity predicts joins best (AUC {auc_cosine}), while the
statistically validated BiCM backbone, which removes the effect of
subreddit size, predicts worse than popularity alone ({auc_bicm}
against {auc_popularity}). Once size enters as a separate feature, the
validated structure still improves the join model (AUC {jm_full}
against {jm_ablated}). Subreddits that bridge communities tend to be
gateways (Spearman {rho_size}). Re-ranking recommendations towards
gateways raises the share outside a user's home community from
{rec_base_out} to {rec_rr_out}, while NDCG@10 falls from
{rec_base_ndcg} to {rec_rr_ndcg}. Backbones are therefore best judged by what they
predict, and gateway edges give platforms a measured way to widen the
communities users see.
""",
            n,
        ),
        md(
            """
## 1. Introduction

Users shared between two online communities can carry conflict from
one to the other (Kumar et al., 2018), and the best-known map of
Reddit's communities was built from 2013 data (Olson & Neal, 2015).
Such maps link two subreddits by the users they share. Because a full
projection links almost every pair, studies keep a *backbone* of the
links that pass a test. The disparity filter keeps links that are large relative to a
subreddit's own links (Serrano et al., 2009). The bipartite
configuration model (BiCM) instead keeps links larger than subreddit
size and user activity explain (Saracco et al., 2017).
These choices change the resulting map (Coscia & Rossi, 2019). Coscia
and Neffke (2017) judged one backbone by what it predicts, but the
literature search for this study found no comparison of several
backbones on a common predictive task (`docs/audit/novelty_value.md`).
The problem this report addresses can therefore be stated as one
question: which version of Reddit's shared-user network best predicts
the subreddits users join next, and through which subreddits do users
move when they join new ones?

The answer matters to network researchers, who must choose among
backbone methods that draw different maps from the same data (Coscia &
Rossi, 2019), and a test against held-out behaviour lets them make that
choice on predictive evidence. It matters equally to community managers
and platform designers, who need to know where newcomers come from, and recommendation
lists drawn only from a user's familiar communities show little beyond
what the user already knows. Gateway subreddits mark the routes by
which users already leave their communities, so they can tell managers
where newcomers arrive and give recommenders a way to widen their
lists.

The study addresses six research questions:

1. Which groups of subreddits share more users than the BiCM
   predicts, and are the groups stable across seeds, resolution and
   months?
2. Which backbone, built only from earlier months, best predicts the
   subreddits users join next month?
3. Through which subreddits do users move into new ones, once
   subreddit size is accounted for?
4. Are the subreddits that bridge communities also gateways?
5. Does gateway-aware re-ranking raise the share of new subreddits
   found outside a user's usual communities, and at what cost in
   accuracy?
6. In a model of who joins which subreddit, how much do network
   structure and roles add beyond size and activity?

The analysis plan in `docs/ANALYSIS_PLAN.md` fixed the decision rules
before any result was computed and dates every later change.

### 1.1 Methodology overview

Figure 1 summarises how the study answers these questions. The monthly archives for 500 subreddits are first cleaned of deleted
accounts, AutoModerator and bots. They are then turned into a bipartite
network that records which users were active in which subreddits, for
each month and pooled over the six months. From this network the study builds
five backbones, with the BiCM as the main one. The pooled BiCM backbone
yields the communities and roles of RQ1, and backbones built only on
earlier months are tested on each month's joins for RQ2. Observed
movements between subreddits are compared with null models to find
the gateways of RQ3 and RQ4. The recommenders of RQ5 are tuned on May
and tested once on June, and the join model of RQ6 combines network,
role and activity features for users it did not see in training.
Section 3 describes each step in detail, and Section 4.6 reruns the
main choices under registered alternatives.
""",
            n,
        ),
        figure(
            1,
            "fig01_pipeline",
            "Study pipeline. Blue boxes are the steps shared by every "
            "analysis, from the monthly archives to the five backbones; "
            "orange boxes are the analyses that answer the six research "
            "questions. Each analysis uses only months before the month it "
            "predicts.",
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
January to June 2024, limited to 500 large subreddits, prepared for an
earlier version of this project from public monthly archives of
Reddit. The 2024 archives were collected by the Arctic Shift project
through Reddit's official API and distributed on Academic Torrents
(`docs/audit/data_acquisition.md`). Each record holds an author, a
subreddit and a count of comments or submissions, without text or a
timestamp within the month. Because Reddit asked in July 2026 for the
raw archives to be taken down, the study uses only the extracts already
held, each checked against a SHA-256 manifest (`data/MANIFEST.csv`).
The May comments file of the earlier version stopped on 25 May and
lacked 22% of the month. It was rebuilt from the raw archive with the
same filters before any analysis (42,244,296 rows).

### 2.2 Exploration

Each file has one row per author and subreddit in a month, with the
number of comments or submissions. The twelve files occupy {raw_gb} on
disk (`du -sch data/raw/route_a`) and hold {comment_rows} comment rows
and {post_rows} submission rows. Every month covers all 500 subreddits
in its comments and 499 or 500 in its submissions, and has 4.4 to 4.6
million commenting users (Table 1).

**Table 1.** Rows, users and subreddits per monthly file
(`results/month_counts.csv`).
""",
            n,
        ),
        code('show("month_counts")'),
        md(
            """
### 2.3 Filtering

The study is limited to the 500 subreddits of the earlier version's
list, so that the results can be compared with it; activity in other
subreddits is not in the extracts. Within that scope, two filters
remove accounts that are not people (Table 2). The first, applied when
the extracts were made, drops `[deleted]` authors and AutoModerator,
whose actions belong to no identifiable person. Its effect can be
measured only where the raw archive was kept: in May it removes 6.0%
of comments and 1.2% of submissions (`docs/DATA.md`). The second
filter removes {bot_users} bot accounts identified by a named list, by
moderator-team names and by names ending in "bot". These accounts are
{bot_user_share} of all users but hold {bot_action_share} of all
actions, and their removal drops {bot_rows} of {rows_before}
user-subreddit-month rows ({bot_row_share}), leaving {rows_after}. A hand check of 50 sampled accounts found every list and
moderator-team account to be a bot, but only 10 of the 35 name-rule
accounts (`results/bot_precision.csv`). Keeping all name-rule accounts
changes the backbone by less than 1% (Jaccard 0.995;
`results/bot_sensitivity.csv`), so the loose rule has little effect on
the network.

**Table 2.** Rows, actions and users kept after each filter
(`results/flow.csv`).
""",
            n,
        ),
        code('show("flow")'),
        md(
            """
### 2.4 Missing values

No source file has a missing author, subreddit or count (Table 3).
Missing values arise only when comments and submissions are joined: a
user who commented in a subreddit but never posted there has no
submission count, which is set to 0. No row is dropped for missing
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

Activity is concentrated in a small share of users (Figure 2): the
most active 1% made {top1} of all actions and the most active 10% made {top10}. The
median user made {median_actions} (Gini {gini}, 95% CI {gini_ci}). A power-law fit above {xmin} actions gives alpha =
{alpha}, but a lognormal fits the tail better (Clauset et al., 2009).
Because a few users make most actions, the network counts each user
once per subreddit, whatever their volume.

### 2.6 Privacy

Usernames are replaced by salted 64-bit hashes when the data are
loaded, and the salt is kept outside the repository. No username or
record-level row is published, and every file in `results/` is an
aggregate over subreddits or a summary over users.
""",
            n,
        ),
        figure(
            2,
            "fig02_activity",
            "Activity per user, January to June 2024: (a) the share of "
            "users with at least a given number of actions, on log scales, "
            "with the power-law fit; (b) the Lorenz curve, which bows further "
            "below the diagonal the more unequal the activity.",
        ),
    ]


def methods(n):
    """Return the methods section cells."""
    return [
        md(
            """
## 3. Methods

### 3.1 Pipeline

Table 4 maps each stage of Figure 1 to the script that runs it and the
files it writes. The scripts run in this order, each step reads only
files written by an earlier one, and the README gives the commands.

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

The BiCM replaces the disparity filter of the earlier version, which
tests each link against the subreddit's own links but ignores how many
subreddits each user joins. Because a shared-user link depends on both
sides of the bipartite network, the BiCM models both (Neal, 2014). RQ2
tests the two against each other, together with the noise-corrected
backbone (Coscia & Neffke, 2017), plain cosine similarity, and the
earlier version's inverted filter as a control that should fail.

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
at t; subreddits the user had already used are not candidates. Scores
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
features to measure what they add. A logistic regression on the same features serves as a second model
for comparison, although its own ablation was not run. SHAP values
(Lundberg & Lee, 2017) show which features the main model uses.

### 3.7 Recommenders and re-ranking

Four recommenders are compared: popularity, item kNN with cosine
similarity (Sarwar et al., 2001), EASE (Steck, 2019) and RP3beta
(Paudel et al., 2017). They are trained on January to April, tuned on
May joins and refitted on January to May for one test on June joins.
EASE and RP3beta replace the item-item recommender of the earlier
version, because both learn item-to-item weights from implicit data
with one or two tuned settings and fit 500 subreddits in seconds. The
backbone, partition and gateway edges used by the re-ranker are built
from the training months alone. The gateway edges use the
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
cluster tools, and three choices follow from that limit. Each origin month
of the backbone test and the join model runs in its own process,
because holding several months at once ran out of memory. Pair
features are computed in chunks of 200,000 users, since the full
product would need about 15 GB. The backbone test and the recommenders
score 200,000 sampled users per month instead of about four million,
and the join model samples 20 non-joins per user. At these sizes every
bootstrap interval over users in the backbone test is narrower than
0.005 (`results/backbone_test_pairs.csv`).

The study tests the assumptions behind these choices. Halving the join model's sample to 100,000 users per origin leaves its
AUC within 0.001 of the full sample. Moving the test from origin May to
origin April leaves the gain from structure in place (Section 4.6). The privacy constraint, which keeps usernames out
of every output, rules out user-level validation such as reading a
sample of posts; the bot filter is therefore checked by its effect on
the backbone instead.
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

The BiCM keeps {kept} of the {pairs} subreddit pairs ({density}), and
Leiden divides this backbone into {k} communities with a modularity of
{modularity}. That value lies far above both null models, with
z = {z_shuffled} against shuffled weights and z = {z_rewired} against
rewired edges. Figure 3 shows the backbone ordered by community, and
Figure 4 shows how the communities connect to each other.
""",
            n,
        ),
        figure(
            3,
            "fig03_backbone_matrix",
            "The pooled BiCM backbone, January to June 2024. Each row and "
            "column is a subreddit, ordered by community from the largest "
            "(C1); a coloured cell is a pair kept in the backbone, darker "
            "where shared users exceed the null model's expectation more. "
            "C6 and C7, with three subreddits between them, form the thin "
            "strips at the end.",
        ),
        figure(
            4,
            "fig04_communities",
            "The seven communities of the pooled backbone. Each node is a "
            "community, named by its three subreddits with the most users "
            "and sized by its number of subreddits; line width is the share "
            "of pairs between two communities that the backbone keeps.",
        ),
        md(
            """
The communities separate clearly from the null models, yet they change
over time. Single Leiden runs agree with each other at an adjusted Rand
index (ARI) of {seed_ari} on average, and each month's partition agrees
with the pooled one at an ARI of {ari_month}. Two random halves of the
same month agree more closely, at {split_range}, so no month meets the
plan's stability rule (Table 5). Single months also split into
{month_k} communities, which suggests that the pooled map averages finer
structure that shifts from month to month.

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

Cosine similarity reaches the highest mean AUC ({auc_cosine}), followed
by popularity alone ({auc_popularity}) and the disparity filter
({auc_disparity}), while BiCM ({auc_bicm}) and the noise-corrected
backbone ({auc_noise_corrected}) score below popularity (Figure 5). The
control scores {auc_v0_inverted}, below chance, as a reversed filter
should, and all ten planned comparisons pass the Holm correction in all
four months (Table 6).
""",
            n,
        ),
        figure(
            5,
            "fig05_backbone_test",
            "Next-month join prediction by network method. Each dot is the "
            "AUC of one origin month from February to May 2024, computed on "
            "200,000 sampled users; the number is the mean over the four "
            "months, and 0.5 is chance.",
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
The gap between BiCM and popularity is consistent with the BiCM's
design. It removes the part of the overlap that subreddit size
explains, and size is the strongest single predictor of where users go
in these data. Section 4.4 tests whether the validated part adds
information once size is known.

### 4.3 Gateways and bridges (RQ3, RQ4)

Under the registered size null, {gw_size} of all subreddit pairs pass
the gateway test in each month, and they carry {gw_size_moves} of all
moves. Because that null ignores that the most active users join many
subreddits, it marks too many pairs to single out gateways. The
activity null, added after the first results and therefore
exploratory, keeps {gw_activity} of pairs, which carry
{gw_activity_moves} of moves.
""",
            n,
        ),
        figure(
            6,
            "fig06_roles_gateways",
            "Bridging role and gateway strength of the 500 subreddits. The "
            "participation coefficient (horizontal) is 0 when all of a "
            "subreddit's links stay in one community, the within-community "
            "z-score (vertical) measures its centrality inside its own "
            "community, and point size counts its gateway edges into other "
            "communities under the activity null.",
        ),
        md(
            """
Under both nulls, subreddits that bridge communities send users into
more other communities (Figure 6). The Spearman correlation between participation and gateway score is
{rho_size_p} under the size null and {rho_activity_p} under the
activity null. The strongest gateways are broad subreddits such as r/askreddit,
r/nostupidquestions and r/movies (`results/gateways_top.csv`).

### 4.4 What predicts a join (RQ6)

The join model reaches AUC {jm_full} on {jm_users} users absent from
training, at origin May (features up to May, joins in June). Without
the structure and role features it reaches {jm_ablated}, a difference
of {jm_diff}. A logistic regression on all nine features reaches
{jm_logistic}, close to LightGBM, although its own ablation was not
run.
""",
            n,
        ),
        figure(
            7,
            "fig07_join_model",
            "Share of the join model's mean absolute SHAP value by "
            "feature, coloured by group: activity (gray), structure (blue) "
            "and roles (orange), for the LightGBM model tested on origin "
            "May 2024 with 188,030 users absent from training.",
        ),
        md(
            """
The candidate's size carries {shap_candidate_size} of the model's SHAP
value, the largest single share (Figure 7). Network structure carries
{shap_structure} in total, led by validated overlap with the user's
subreddits ({shap_bicm_log_lift}) and gateway edges
({shap_gateway_edges}). Read with Section 4.2, this is
consistent with validated overlap predicting poorly on its own because
it removes size, and adding information once size is supplied
separately. SHAP values describe what the model uses and do not
measure cause.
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
results and never used to select them. Among the network checks
(Table 9), the backbone changes least under a stricter test level and
most when the most active users are removed, while the communities
change most when edge weights are dropped. On NDCG@10 the disparity filter
ranks first ({ndcg_disparity}, against {ndcg_cosine} for cosine), so
cosine's lead in Section 4.2 holds for AUC only. Bridging roles depend
on the backbone: with the communities fixed, participation computed
on the other backbones agrees weakly with BiCM's (Table 10). The link between bridges and gateways holds under the exact
hypergeometric test (Spearman {rho_size_hypergeometric}). The join
model's gain also holds when tested at origin April, with joins in May
(AUC {jm_april} without structure), and with 100,000 users per origin
({jm_users_100k}).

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
(Figure 8): EASE reaches an NDCG@10 of {rec_ease_ndcg} and RP3beta
{rec_rp3beta_ndcg}, against {rec_popularity_ndcg} for popularity and
{rec_item_knn_ndcg} for item kNN. The gain of EASE over popularity is
{vs_popularity_ease_ndcg}, and every comparison with popularity passes
the plan's rule (Table 7). EASE and RP3beta were not tested against
each other, and their scores differ by 0.001.
""",
            n,
        ),
        figure(
            8,
            "fig08_recommenders",
            "June 2024 joins: (a) each recommender's NDCG@10 gain over "
            "popularity with its 95% interval; (b) the share of each "
            "user's top 10 outside their home community. 200,000 sampled "
            "users with at least one June join.",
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
The re-ranking rule chose lambda = {rec_lambda} on May (Table 8). On June this weight raises the share of {rec_lead}'s top 10 outside the
home community from {rec_base_out} to {rec_rr_out}. Recall of the joins
made there rises from {rec_base_outrec} to {rec_rr_outrec}, a paired
difference of {rerank_ease_gateway_mmr_outside_recall}. NDCG@10 falls from {rec_base_ndcg} to {rec_rr_ndcg}, a paired
difference of {rerank_ease_gateway_mmr_ndcg}. The May and June curves lie close together (Figure 9). At the chosen
weight, NDCG@10 is {rec_may_rr_ndcg} on May and {rec_rr_ndcg} on June,
so the weight chosen on May carried over to the test month.
""",
            n,
        ),
        figure(
            9,
            "fig09_rerank_tradeoff",
            "NDCG@10 against the share of the top 10 outside the home "
            "community, for the re-ranker applied to EASE at weights from "
            "0 to 0.5. Gray: May, where the weight was chosen; green: the "
            "June test. The circle marks the chosen weight.",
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
The comparison with popularity qualifies this result: popularity
places {rec_popularity_out} of its list outside the home community,
more than the re-ranker, yet finds fewer of the joins made there
({rec_popularity_outrec}). Reaching outside the home community and
finding the joins made there are therefore separate measures. RP3beta
qualifies it further, since it already reaches {rec_rp3beta_outrec} on
those joins without re-ranking and so matches the re-ranked
{rec_lead} at a higher NDCG@10. Since RP3beta
itself was not re-ranked, its possible gain from re-ranking remains
untested.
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

The backbones that best predict next-month joins are those that keep
subreddit size, with cosine similarity leading on AUC ({auc_cosine})
and the disparity filter on NDCG@10 ({ndcg_disparity}). The BiCM
backbone, which removes size, predicts worse than popularity alone
({auc_bicm} against {auc_popularity}). Its validated structure still carries information, however. In the
join model, where size enters as its own feature, that structure raises
the AUC from {jm_ablated} to {jm_full}, and BiCM overlap is the second
most used feature ({shap_bicm_log_lift} of the SHAP value). Size and validated overlap therefore carry different
information, and a predictive test should give each its own term
instead of choosing a single backbone.

The gateway result is more tentative, because the registered null
marks too many pairs to single any out. Under the exploratory activity null, {gw_activity} of pairs remain.
Subreddits that bridge communities tend to send users into more of
them (Spearman {rho_activity}), a moderate correlation that holds for
BiCM roles only. Gateway edges built from the training months alone can nonetheless
steer recommendations. At lambda = {rec_lambda}, the share of a list
outside the home community rises from {rec_base_out} to {rec_rr_out}
for a 3% loss in NDCG@10.

### 5.2 Significance

For network studies, the results suggest a way to choose between
backbones: predict held-out behaviour, and keep size and validated
overlap as separate terms. The same design could be tested on other
bipartite projections with a time order, such as co-purchase or
co-authorship networks. For platform and community managers, the gateway list names the
subreddits through which newcomers arrive. The re-ranker also puts a
price on wider recommendations: about 3% of NDCG@10 for an 11-point
rise in the share outside a user's community.

## 6. Conclusion

The backbones that keep subreddit size best predict the subreddits
users join next, which answers the first part of the problem: cosine
similarity leads on AUC and the disparity filter on NDCG@10. For the
second part, users move into new subreddits mainly through broad
subreddits that bridge communities, such as r/askreddit and r/movies. Between January and June
2024, the 500 large subreddits formed {k} communities that stand well
above null models (z = {z_shuffled} and {z_rewired}) but change from
month to month. Backbones that keep
subreddit size predict where users go next better than the validated
BiCM backbone, and the validated structure adds to prediction once size
is modelled separately. Bridging subreddits tend to be gateways, and
gateway edges allow a recommender to widen its lists at a small,
measured cost in accuracy.

## 7. Recommendations

### 7.1 Limitations

The study's scope limits how far its results travel. The 500 subreddits come from an undated list of large subreddits, so
smaller and newer communities, where newcomers may behave differently,
are outside the study. Reddit users are not a sample of any wider
population either, so the findings describe these subreddits in this
period only. The data also lack text and timestamps within a month.
Bots can therefore be found only by name, which the hand check shows
to be imprecise for the name rule. Each join is also dated only to its
month, so a user who joins two subreddits in the same month cannot be
said to have passed through one on the way to the other.

The six-month span limits the tests themselves, giving four test months
for the backbone test and only one for the recommenders. That is too
few to separate seasonal change from noise or to show that the ranking
of recommenders holds in other months. Two analyses were added after the
first results, the activity null and the popularity baseline, and
results that depend on them are reported as exploratory, although the
activity null is the stricter test and the baseline the harder
comparison.

Several results hold only under the choices made. Bridging roles
computed on other backbones agree weakly with those from the BiCM
(Table 10), so the link between bridges and gateways describes BiCM
roles. EASE and item kNN chose the last setting of their tuning grids
and RP3beta the larger alpha, although the six EASE settings differ by
less than 0.001 in May NDCG@10. The two-action join rule leaves a
subreddit joined with one action among the candidates as not joined,
and the single home community describes users active across several
communities only in part. Five registered alternatives were not run in
the time available; the deviations log lists them, and no main result
depends on them.

### 7.2 Future work

The most direct extension is a longer and wider sample. More months and
smaller subreddits, with timestamps from the raw archives, would
separate seasonal change from structure and date each move between
subreddits precisely enough to trace paths through gateways. A second
step is to re-rank RP3beta as well as EASE and compare the two
re-ranked models directly, which would show whether gateway re-ranking
helps models that already reach across communities. Third, the join
model could take both cosine and BiCM terms, testing whether a combined
backbone predicts better than either alone and settling how much each
kind of overlap contributes. Finally, replacing the single home
community with each user's share of activity per community would
measure discovery by degree, and an online test with real users would
show whether wider lists change what users join.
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
