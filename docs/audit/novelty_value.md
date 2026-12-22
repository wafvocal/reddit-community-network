# Novelty, contribution, and value audit

Project: Reddit, Jan-Jun 2024, top 500 subreddits, ~13M authors,
author x subreddit monthly interaction counts (comments + submissions).

Audit date: 2026-12-22. Method: web search (standard, extended when
thin), opening pages where possible.

Verification labels used below and in Sources:

- **VERIFIED**: page opened, or bibliographic facts (authors, venue,
  year, DOI) confirmed by several independent search results.
- **VERIFIED-META**: title/venue confirmed in search metadata only; the
  claims attributed to it come from the abstract or snippets.
- **UNVERIFIED**: secondary source only, conflicting reports, or from
  memory. Check before citing in the README or a paper.

Bottom line first: no single element is new as a method. The project's
defensible novelty sits in (a) the 2024, post-API-change time window,
(b) running several backbones and community methods side by side and
reporting how much the conclusions move, and (c) linking that structure
to an out-of-sample outcome: next-month subreddit adoption. Overall
rating: **incremental, with one moderate angle** (structure ->
discovery), if the robustness work is real and reported honestly.

---

## A. Novelty assessment per element

### A1. Bipartite projection + validated backbone (BiCM/SDSM + FDR; disparity filter and noise-corrected as sensitivity)

Prior work:

- Olson & Neal (2015), PeerJ Computer Science 1:e4,
  doi:10.7717/peerj-cs.4. Built a subreddit network from shared users,
  extracted a backbone (alpha = 0.05), and found 59 "interest
  meta-communities". It also found scale-free, small-world and modular
  structure, and released ~850k anonymised user interest profiles.
  This is the direct ancestor of this project.
- Cirulli, Desiderio, Cimini & Saracco (2025), arXiv:2510.27467.
  Applied **BiCM** validation to a user-subreddit projection of 498
  political subreddits (2013-2017), plus BiWCM. They used Louvain for
  communities and Infomap and an SBM as robustness checks. This closes
  the "first BiCM on Reddit" angle.
- Aleksic et al. (2025?), Temple University preprint. A weighted
  approximate BiCM (WABiCM) for pruning user-subreddit projections.
  UNVERIFIED (seen in a search snippet only).
- Method sources: Saracco et al. (2017), New J. Phys. 19:053022
  (BiCM projection); Neal (2014), Social Networks 39:84-97 (SDSM);
  Neal, Domagalski & Sagan (2021), Sci. Rep. (recommend SDSM for most
  bipartite projections); Serrano, Boguna & Vespignani (2009), PNAS
  106:6483 (disparity filter); Coscia & Neffke (2017), ICDE
  (noise-corrected backbone).
- Methods comparison: Coscia & Rossi (2019), arXiv:1906.09081, "The
  impact of projection and backboning on network topologies". Yassin et
  al. (2023), Sci. Rep., the `netbone` package with 20 methods and
  evaluation metrics. Neal's R `backbone` package (17 methods).

Rating: **incremental**. Validated projections of Reddit exist (2015
and 2025). New here: an all-topic top-500 set, 2024 data, and a
statistical-versus-structural backbone comparison on the same data.

### A2. Leiden + consensus + configuration-model null; Infomap as a second method

Prior work: Traag, Waltman & van Eck (2019), Sci. Rep. (Leiden);
Lancichinetti & Fortunato (2012), Sci. Rep. 2:336 (consensus
clustering); Rosvall & Bergstrom (2008), PNAS 105:1118 (map equation /
Infomap). Cirulli et al. (2025) already used Louvain + Infomap + SBM on
Reddit. Datta & Adar (2019, ICWSM) and Olson & Neal (2015) used
modularity-type clustering on subreddit graphs.

Critical prior: Peixoto (2023), "Descriptive vs. inferential community
detection in networks" (Cambridge Element; arXiv:2112.00183). It
argues that modularity maximisation overfits, and it lists "consensus
clustering can eliminate overfitting" among its myths. Reviewers from
network science will cite it.

Rating: **none** (standard practice). Adding a nested SBM
(graph-tool) as an inferential check would answer the Peixoto
objection and is cheap at 500 nodes.

### A3. Node roles (participation coefficient P, within-module z)

Prior work: Guimera & Amaral (2005), Nature 433:895 (functional
cartography, 7 roles, z >= 2.5 hubs). On Reddit: my searches found no
study that applies P/z roles to **subreddits** as nodes. The closest
uses were a Reddit benchmark dataset (community-aware node features,
arXiv:2311.04730) and P/z on conversation graphs (arXiv:1901.11281).
Absence in search is not proof of absence.

Rating: **incremental to moderate as an application** (none as a
method). "Bridge subreddits" (high P) is a useful, interpretable result
if it is shown to be stable across backbones and months.

### A4. Subreddit embeddings (PPMI + SVD, community2vec style) + semantic axes, compared to the network

Prior work:

- Martin (2017), community2vec, NLP+CSS workshop at ACL,
  doi:10.18653/v1/W17-2904. Subreddit vectors from co-commenting,
  Jan 2015 - Apr 2017, with analogies ("subreddit algebra").
- Waller & Anderson (2019), WWW, doi:10.1145/3308558.3313729
  (GS-score, generalists vs specialists, from community embeddings).
- Waller & Anderson (2021), Nature 600:264,
  doi:10.1038/s41586-021-04167-x (social axes such as age, gender and
  partisanship; polarisation around 2016). Code and embeddings:
  github.com/CSSLab/social-dimensions.
- Partridge et al. (2023), arXiv:2309.14259, "Here Be Livestreams".
  One month of comments is enough for good snapshot embeddings; they
  compare clusterings for quality and temporal stability (2021-2022)
  and power RedditMap.social.
- SNAP also hosts subreddit embeddings for 2014-2017.

Rating: **incremental**. The network-versus-embedding agreement check
(for example, adjusted mutual information between Leiden communities
and embedding clusters, or correlation of P with embedding-space
centrality) is the newer part. Applying Waller-Anderson axes to 2024 is
a replication. Do not claim political polarisation findings from 500
top subreddits without the paper's validation steps.

### A5. Month-by-month community stability

Prior work: Partridge et al. (2023) measured the temporal stability of
monthly embedding clusters. Lancichinetti & Fortunato (2012) used
consensus across snapshots. Hamilton et al. (2017, ICWSM) studied user
loyalty over time. TeBlunthuis & Hill (2022, ICWSM) model the time
series of overlapping subreddits (more mutualism than competition).

Rating: **incremental**. Six months is short. Frame it as a robustness
check ("are the communities real or noise?"), not as dynamics.

### A6. User segmentation by multi-community participation

Prior work: Tan & Lee (2015), WWW (users spread across more communities
over time; multi-community features predict future activity). Waller &
Anderson (2019), GS-score. Hamilton et al. (2017), loyalty. Zhang et
al. (2017), ICWSM (community identity typology; engagement depends on
distinctiveness and dynamism). TeBlunthuis et al. (2022), CSCW (why
people join overlapping communities: information, similar people,
audience). Hessel, Tan & Lee (2016), ICWSM (spinoff communities are
complementary).

Rating: **incremental**. A k-means typology of community portfolios is
less common than the GS-score. Reviewers will ask why it beats a
one-dimensional GS-score or entropy and whether the clusters are stable.
Report the gap statistic, bootstrap ARI, and a comparison against
GS-score and entropy.

### A7. Next-month subreddit recommendation (popularity, item-kNN, EASE, RP3beta, iALS, community-aware re-ranking)

Prior work on Reddit:

- Das et al. (2019), arXiv:1905.01263, personalised subreddit
  recommender evaluated with AUC.
- Cheng, Yan, Keung & Smith (2022), LREC, "The Engagement Corpus".
  Predicts whether a user will engage with a subreddit within the next
  three months; NCF baseline; top-10 ranking metrics. The task
  description comes from a search snippet; the PDF did not decode
  (VERIFIED-META).
- Janchevski (2019), ICT Innovations (Springer), compares models for
  subreddit recommendation (VERIFIED-META).
- Hobby projects using implicit ALS exist (blog posts, GitHub).

Method sources: Hu, Koren & Volinsky (2008), ICDM (iALS); Steck (2019),
WWW (EASE); Christoffel, Paudel, Newell & Bernstein (2015), RecSys
(random walks P3alpha). RP3beta is a popularity-penalised variant by
Paudel et al. (~2016-2017); I could not open the primary source
(UNVERIFIED). Steck (2018), RecSys, "Calibrated Recommendations" (the
closest prior for community-aware re-ranking). Ferrari Dacrema et al.
(2019), RecSys: well-tuned simple baselines beat most neural models.
That paper justifies this baseline set.

Rating: **moderate**, and this is the strongest angle. A subreddit
recommender on its own is not new. Testing whether *validated
community structure* improves discovery (novel, cross-community
adoptions) over strong linear baselines under a strict temporal split
is uncommon. It also gives the descriptive network results an
out-of-sample test.

### A8. Heavy-tail activity analysis

Prior work: Clauset, Shalizi & Newman (2009), SIAM Review 51:661
(fitting and testing power laws). Machado et al. (2025),
arXiv:2503.02661: Gini rises with subreddit size (2021 data). Olson &
Neal (2015): scale-free degree structure.

Rating: **none**. Keep it as descriptive context and data-quality
evidence (bots, power users). Use Clauset-style likelihood-ratio tests;
do not claim "power law" from a log-log plot.

### A9. Interactive network explorer

Prior work: Olson's interactive reddit map (2013-2014,
randalolson.com), RedditMap.social (Partridge et al. 2023).

Rating: **none** scientifically. It still has portfolio and
communication value.

### A10. 2024 / post-API-change context (what exists)

- Reddit cut off Pushshift in May 2023 and introduced API pricing
  (Wikipedia, 2023 Reddit API controversy).
- "Digital Sabotage and Inter-Community Dynamics" (2025, ACM,
  doi:10.1145/3717867.3717873): 2023 moderator strike. Short-term
  platform dip; participating subreddits lost engagement in a lasting
  way, and users shifted to non-participating ones (VERIFIED-META).
- Waltenberger et al. (2025), arXiv:2503.19513, "Reddit Rehab"
  (Jan-Nov 2023): ~22% of third-party-app users left permanently, with
  no noticeable platform-level effect.
- Schmitz & Samory (2025), Social Media + Society,
  doi:10.1177/20563051241309497: 2015 vs 2023 blackouts.
- I found **no** published 2024 study of the all-topic subreddit
  co-membership map with validated backbones. That is a real but narrow
  gap: a replication-and-update gap, not a theory gap.

### Summary table

| # | Element | Closest prior | Novelty |
|---|---------|---------------|---------|
| 1 | Validated backbone | Olson & Neal 2015; Cirulli et al. 2025 | incremental |
| 2 | Leiden/consensus/Infomap | Cirulli 2025; Peixoto 2023 critique | none |
| 3 | P/z roles on subreddits | none found on Reddit | incremental-moderate |
| 4 | Embeddings + axes | Martin 2017; Waller & Anderson 2019/21; Partridge 2023 | incremental |
| 5 | Monthly stability | Partridge 2023 | incremental |
| 6 | User segmentation | Tan & Lee 2015; Waller & Anderson 2019 | incremental |
| 7 | Next-month recsys + community re-rank | Cheng 2022; Steck 2018 | moderate |
| 8 | Heavy tails | Clauset 2009; Machado 2025 | none |
| 9 | Explorer | Olson map; RedditMap.social | none |
| - | Overall | | incremental, one moderate angle |

---

## B. Candidate contribution statements

1. **Post-API-change replication (2024).** "We re-map the co-membership
   structure of Reddit's 500 largest communities in Jan-Jun 2024, ten
   years after Olson & Neal, using statistically validated backbones,
   and we test month-to-month stability." Value: a documented update
   and a reusable pipeline. Weakness: there is no direct comparison
   with 2013 unless the same subreddits and method are re-run on
   historical dumps.
2. **Robustness of conclusions to backbone choice (methods paper).**
   "On the same Reddit projection, statistical (BiCM, SDSM) and
   structural (disparity, noise-corrected) backbones yield community
   partitions that agree only to degree X (AMI). Node roles and
   bridge-subreddit lists change by Y." This builds directly on Coscia &
   Rossi (2019) and Yassin et al. (2023), with a real social-platform
   case and with stability over months.
3. **Structure predicts discovery.** "Validated community structure
   predicts next-month subreddit adoption. Community-aware re-ranking
   increases cross-community (novel) adoptions at a cost of Z in
   NDCG@10 relative to EASE/RP3beta under a temporal split." This
   links descriptive network science to an outcome.
4. **Multi-community participation types.** "Users fall into K stable
   participation types (bootstrap ARI > 0.8). These types differ in
   next-month retention and exploration beyond what the GS-score
   captures."
5. **Network vs embedding agreement.** "Co-membership networks and
   PPMI-SVD embeddings agree on coarse structure (AMI = ...) but
   disagree on bridge subreddits." This is a short-paper or poster
   result.

**Most publishable:** (2) combined with (3). Suggested venues:

- **Complex Networks & Their Applications** (Springer, annual). It is a
  good fit for (2); Neal & Neal's SDSM-EC appeared in its proceedings.
- **Applied Network Science** (journal companion to Complex Networks)
  or **EPJ Data Science** for a full (2)+(3) paper.
- **ICWSM** (full paper is a stretch; workshops or the dataset/poster
  track are realistic for (1) or (4)).
- **WebSci** or **CSCW posters** for (3) or (4) as short papers.

I did not look up 2027 deadlines; check each venue's call for papers.

**Likely reviewer objections:**

- **Data provenance and ToS.** 2024 data must come from a community
  archive (for example, Arctic Shift dumps), not Reddit's API or the
  Reddit for Researchers programme. See D (risks). Expect an ethics
  question.
- **Sampling.** Using the top 500 by size biases towards generalist and
  default-like communities. Results do not generalise to the long tail.
- **Bots and deleted accounts.** Filter AutoModerator, known bots and
  "[deleted]", and report how sensitive results are to these filters.
- **Descriptive community detection used for inference** (Peixoto
  2023). Add an SBM check, or keep the claims descriptive.
- **Six months** is too short for "dynamics". Call it stability.
- **Recommender evaluation.** Leakage, popularity bias, a tuned
  popularity baseline, and sampled versus full ranking metrics. Report
  full-ranking metrics with confidence intervals.
- **Echo-chamber language.** De Francisci Morales et al. (2021) found
  no echo chambers in Reddit political interaction. Co-membership is
  not interaction, so avoid polarisation claims.
- **"Replication" without the original pipeline.** Either re-run Olson
  & Neal's method on 2024 data, or call it an update.

---

## C. Scientific value

The project speaks to these questions:

- **Online community ecology.** How do communities relate when they
  share members: competition or mutualism? TeBlunthuis & Hill (2022)
  found mutualism more common among overlapping subreddits; Hessel et
  al. (2016) found spinoffs complementary. A validated 2024 overlap map
  plus P/z roles describes the ecology's skeleton.
- **Multi-community engagement.** Tan & Lee (2015), Zhang et al.
  (2017), Hamilton et al. (2017) and TeBlunthuis et al. (2022) show
  that people spread across communities for distinct needs.
  Segmentation and the adoption model test whether those patterns hold
  in 2024 and whether they predict behaviour.
- **Cross-community spillover.** Kumar et al. (2018, WWW): under 1% of
  communities start ~74% of conflicts. Russo et al. (2023, ICWSM):
  antisocial behaviour spills over via co-participation. Bridge
  subreddits (high P) are candidate channels; this project can only
  identify them, not test spillover.
- **Polarisation, with caution.** Waller & Anderson (2021) quantify
  social axes. De Francisci Morales et al. (2021) caution against
  echo-chamber assumptions. Co-membership maps should be presented as
  descriptive.
- **Participation inequality.** Machado et al. (2025) find activity
  concentration rising with community size. Clauset et al. (2009) give
  the testing standard.
- **Migration and platform shocks.** Newell et al. (2016) found that
  Reddit's niche long tail kept users during the 2015 unrest. The 2023
  strike studies (Digital Sabotage 2025; Reddit Rehab 2025) cover the
  API-change shock. A 2024 snapshot is a post-shock baseline.
- **Network-science methods.** It provides evidence on how backbone
  choice changes downstream conclusions (Coscia & Rossi 2019; Yassin et
  al. 2023) on a large, real social bipartite graph.

---

## D. Business value (with evidence) and risks

### Applications

1. **Community recommendation and onboarding.** Reddit's "For You"
   feed mixes joined communities with suggestions for new ones
   (eMarketer, VERIFIED-META). Reddit job ads describe ML teams on
   recommendations for new, low-signal and logged-out users, and an
   embeddings platform for recommendations and content discovery
   (Greenhouse listings; indicative, not documented architecture:
   UNVERIFIED as design). A TWIMLcon 2022 talk covers Reddit's
   recommendation platform (VERIFIED-META). I found no public Reddit
   engineering post on subreddit recommendation specifically. The
   community-aware re-ranker speaks to the cold-start and discovery
   problem.
2. **Advertising and audience targeting.** Reddit Ads offers
   **community targeting** (people active in named subreddits) and
   **interest targeting** (interest groups that bundle subreddits).
   Ads Manager suggests related communities and shows estimated
   audience size (Search Engine Land, Sprout Social, Social Media
   Today; secondary: VERIFIED-META). Bloomberg (2024) reported Reddit
   positioning ads around topics and communities rather than personal
   data (headline seen; paywalled: VERIFIED-META). A validated overlap
   graph is what produces "audiences of X also join Y" suggestions.
3. **Brand and market research.** Audience-overlap maps ("fans also
   join") for positioning and media planning. This is the same
   mechanism as item 2, so no separate citation is needed; it is an
   inference.
4. **Trust and safety.** Bridge subreddits and cross-community overlap
   flag where conflict or brigading could travel (Kumar et al. 2018;
   Russo et al. 2023). Research on community bans shows that what
   happens after an intervention depends on where users go
   (Chandrasekharan et al. 2017, CSCW).
5. **Community growth strategy.** Cunha et al. (2019, WWW): success has
   several forms (growth versus retention), predicted by different
   early behaviours. TeBlunthuis & Hill (2022): overlapping communities
   are often mutualistic, so a "neighbour" subreddit is a partner, not
   only a rival.
6. **Platform health metrics.** Gini and concentration of activity
   (Machado et al. 2025). Role mix (hubs versus connectors) as a
   structural health indicator.
7. **Other platforms.** The same pipeline (member x group bipartite
   graph, then validated projection, communities, recommender) applies
   to Discord servers, Slack Connect or community workspaces,
   marketplaces (buyer x category) and forums. This is an analogy, not
   an evidenced claim: no source checked.

### Risks and constraints (important)

- **Reddit Public Content Policy (May 2024; TechCrunch, VERIFIED).**
  Commercial use of Reddit data requires a contract; research and
  non-commercial access continue. Partners must honour deletions and
  may not use content to identify individuals, including for ad
  targeting.
- **Responsible Builder Policy and Data API (2025-2026; UNVERIFIED,
  secondary sources only, with conflicting dates).** Reported:
  self-service API credentials closed in Nov 2025, and approval is now
  required before any API access. Commercial use needs written approval
  and a contract. Using Reddit data "for purposes like ads targeting or
  to train machine learning or AI models" requires express approval.
  One source reports that research outside **Reddit for Researchers**
  is treated as a violation. Public API closure is reported as both 31
  Oct 2026 and Mar 2027. The official help-centre page returned 403 to
  automated fetch. **The user should read it directly** at
  support.reddithelp.com (Responsible Builder Policy) before
  publishing.
- **Implication for this project.** Present the business value as a
  methods demonstration. Do not ship a commercial product or train a
  model for deployment on Reddit data. Publish aggregate,
  subreddit-level artefacts only. Do not release user-level matrices.
  Hash or drop usernames. Respect deletions (drop "[deleted]"
  authors). State the data source (for example, an Arctic Shift
  community archive), its licence uncertainty, and the non-commercial,
  educational purpose in the README.
- **Privacy.** User-portfolio segmentation can re-identify users via
  rare subreddit combinations. Report only clusters above a minimum
  size (for example, k >= 50 users) and no per-user outputs.
- **Generalisation.** Top-500 results do not describe niche Reddit,
  where much of the value lies (Newell et al. 2016).

---

## E. Draft README "Why it matters"

> **Science.** People rarely belong to one online community. How
> communities share members shapes what spreads between them, from
> information to conflict (Kumar et al., 2018; Russo et al., 2023). It
> also shapes whether neighbouring communities compete or support each
> other (TeBlunthuis & Hill, 2022). The best-known map of Reddit's
> community structure dates from 2013 (Olson & Neal, 2015), and the
> platform has changed since, including the 2023 API and moderator
> protests. This project re-maps the 500 largest subreddits for
> January-June 2024. It uses statistically validated backbones (Neal,
> 2014; Saracco et al., 2017), reports how much the conclusions depend
> on that choice (Coscia & Rossi, 2019), and checks whether the
> structure holds from month to month and predicts which communities
> users join next.
>
> **Business.** Platforms built on communities face the same practical
> questions. Which community should a new member see next? Which
> audiences overlap? Where could problems spill across? Reddit already
> recommends new communities in its feed and sells community- and
> interest-based ad targeting. This project shows, on open data and
> with transparent baselines (Ferrari Dacrema et al., 2019), how a
> validated overlap graph can drive discovery-oriented recommendations
> and audience-overlap analysis. The same pipeline applies to any
> member-by-group platform. It is a non-commercial, educational
> analysis: only aggregate, subreddit-level results are published, in
> line with Reddit's content and data policies.

---

## Sources

| Source | URL / DOI | Status |
|---|---|---|
| Olson & Neal 2015, PeerJ CS 1:e4 | https://peerj.com/articles/cs-4 ; doi:10.7717/peerj-cs.4 | VERIFIED |
| Olson, reddit world map | https://randalolson.com/2014/10/27/the-reddit-world-map | VERIFIED-META |
| Martin 2017, community2vec | https://aclanthology.org/W17-2904/ | VERIFIED |
| Waller & Anderson 2019, WWW | https://www.cs.toronto.edu/~ashton/pubs/actdiv-www2019.pdf ; doi:10.1145/3308558.3313729 | VERIFIED |
| Waller & Anderson 2021, Nature 600:264 | https://doi.org/10.1038/s41586-021-04167-x ; https://github.com/CSSLab/social-dimensions | VERIFIED |
| Partridge et al. 2023, Here Be Livestreams | https://arxiv.org/abs/2309.14259 | VERIFIED (opened) |
| Datta & Adar 2019, ICWSM | https://arxiv.org/abs/1808.04405 ; doi:10.1609/icwsm.v13i01.3217 | VERIFIED |
| Hamilton et al. 2017, Loyalty, ICWSM | https://arxiv.org/abs/1703.03386 | VERIFIED |
| Tan & Lee 2015, All Who Wander, WWW | https://arxiv.org/abs/1503.01180 ; doi:10.1145/2736277.2741661 | VERIFIED |
| Kumar et al. 2018, WWW | https://snap.stanford.edu/conflict ; doi:10.1145/3178876.3186141 | VERIFIED |
| Cunha et al. 2019, WWW | https://arxiv.org/abs/1903.07724 | VERIFIED |
| Zhang et al. 2017, ICWSM | https://arxiv.org/abs/1705.09665 | VERIFIED |
| Hessel, Tan & Lee 2016, ICWSM | https://ojs.aaai.org/index.php/ICWSM/article/view/14739 | VERIFIED |
| TeBlunthuis & Hill 2022, ICWSM | https://ojs.aaai.org/index.php/ICWSM/article/view/19352 | VERIFIED |
| TeBlunthuis et al. 2022, CSCW | https://arxiv.org/abs/2201.04271 | VERIFIED (opened) |
| Newell et al. 2016, ICWSM | doi:10.1609/icwsm.v10i1.14750 | VERIFIED-META |
| Cirulli et al. 2025, BiCM on Reddit | https://arxiv.org/abs/2510.27467 | VERIFIED (opened; BiCM, 498 subs, 2013-17, Louvain/Infomap/SBM) |
| Aleksic et al., WABiCM (Temple) | https://dabi.temple.edu/external/zoran/papers/Aleksic_Pajic_Obradovic_Power_Misic_Obradovic_AAIrevised.pdf | UNVERIFIED |
| Di Ciocco et al. 2026, Moltbook vs Reddit | https://arxiv.org/abs/2608.14893 | VERIFIED (opened); BiCM use not confirmed |
| Saracco et al. 2017, NJP 19:053022 | https://arxiv.org/abs/1607.02481 | VERIFIED |
| Neal 2014, Social Networks 39:84 (SDSM) | doi:10.1016/j.socnet.2014.06.001 | VERIFIED-META |
| Neal, Domagalski & Sagan 2021, Sci. Rep. | https://arxiv.org/abs/2105.13396 | VERIFIED-META |
| Serrano et al. 2009, PNAS (disparity) | https://arxiv.org/abs/0904.2389 ; doi:10.1073/pnas.0808904106 | VERIFIED |
| Coscia & Neffke 2017, ICDE (noise-corrected) | https://arxiv.org/abs/1701.07336 | VERIFIED |
| Coscia & Rossi 2019, projection + backboning | https://arxiv.org/abs/1906.09081 | VERIFIED-META |
| Yassin et al. 2023, Sci. Rep. (netbone) | https://pmc.ncbi.nlm.nih.gov/articles/PMC10562457 | VERIFIED |
| Cimini et al. 2019, Nat. Rev. Phys. 1:58 | doi:10.1038/s42254-018-0002-6 | VERIFIED-META |
| Traag et al. 2019, Leiden | https://arxiv.org/abs/1810.08473 ; doi:10.1038/s41598-019-41695-z | VERIFIED |
| Lancichinetti & Fortunato 2012, consensus | https://www.nature.com/articles/srep00336 | VERIFIED |
| Rosvall & Bergstrom 2008, map equation | https://arxiv.org/abs/0707.0609 ; doi:10.1073/pnas.0706851105 | VERIFIED |
| Peixoto 2023, descriptive vs inferential | https://arxiv.org/abs/2112.00183 | VERIFIED |
| Guimera & Amaral 2005, Nature 433:895 | https://arxiv.org/abs/q-bio/0502035 ; doi:10.1038/nature03288 | VERIFIED |
| Das et al. 2019, subreddit recommender | https://arxiv.org/abs/1905.01263 | VERIFIED-META |
| Cheng et al. 2022, Engagement Corpus, LREC | https://aclanthology.org/2022.lrec-1.200.pdf | VERIFIED-META (PDF did not decode) |
| Janchevski 2019, ICT Innovations | doi:10.1007/978-3-030-33110-8_9 | VERIFIED-META |
| Hu, Koren & Volinsky 2008, ICDM | doi:10.1109/ICDM.2008.22 | VERIFIED |
| Steck 2019, EASE, WWW | https://arxiv.org/abs/1905.03375 | VERIFIED |
| Christoffel et al. 2015, RecSys | doi:10.1145/2792838.2800180 | VERIFIED |
| RP3beta (Paudel et al. ~2016-17) | not located | UNVERIFIED |
| Steck 2018, Calibrated Recommendations | doi:10.1145/3240323.3240372 | VERIFIED-META |
| Ferrari Dacrema et al. 2019, RecSys | https://arxiv.org/abs/1907.06902 | VERIFIED |
| Clauset, Shalizi & Newman 2009 | https://arxiv.org/abs/0706.1062 ; doi:10.1137/070710111 | VERIFIED |
| Machado et al. 2025, Gini on Reddit | https://arxiv.org/abs/2503.02661 | VERIFIED (opened) |
| De Francisci Morales et al. 2021, Sci. Rep. | https://doi.org/10.1038/s41598-021-81531-x | VERIFIED |
| Chandrasekharan et al. 2017, CSCW | doi:10.1145/3134666 | VERIFIED |
| Russo et al. 2023, ICWSM | https://ojs.aaai.org/index.php/ICWSM/article/view/22184 | VERIFIED |
| Digital Sabotage (2023 mod strike), 2025 | https://dl.acm.org/doi/10.1145/3717867.3717873 | VERIFIED-META |
| Waltenberger et al. 2025, Reddit Rehab | https://arxiv.org/abs/2503.19513 | VERIFIED (opened) |
| Schmitz & Samory 2025, SM+S | https://journals.sagepub.com/doi/10.1177/20563051241309497 | VERIFIED-META |
| 2023 Reddit API controversy | https://en.wikipedia.org/wiki/2023_Reddit_API_controversy | VERIFIED-META |
| TechCrunch 2024, Public Content Policy | https://techcrunch.com/2024/05/09/reddit-locks-down-its-public-data-in-new-content-policy-says-use-now-requires-a-contract/ | VERIFIED (opened) |
| Reddit for Researchers / OpenMined | https://openmined.org/blog/reddit-for-researchers-beta-program-is-growing/ | VERIFIED-META |
| Responsible Builder Policy (official) | https://support.reddithelp.com/hc/en-us/articles/42728983564564-Responsible-Builder-Policy | UNVERIFIED (403 to fetch) |
| Secondary coverage of 2025-26 API rules | https://redditwatch.org/issues/reddit-responsible-builder-policy-api-lockdown-2025 ; https://www.cpomagazine.com/digital/reddits-2026-api-changes-what-enterprise-data-and-privacy-teams-need-to-know/ | UNVERIFIED (conflicting dates) |
| Arctic Shift archive | https://github.com/ArthurHeitmann/arctic_shift | VERIFIED-META |
| Reddit Ads community targeting (SEL) | https://searchengineland.com/reddit-ads-manager-improve-community-targeting-432731 | VERIFIED-META (403 to fetch) |
| Reddit interest targeting (Social Media Today) | https://www.socialmediatoday.com/news/reddit-launches-major-expansion-of-interest-targeting-for-reddit-ads/691572/ | VERIFIED-META |
| Bloomberg 2024, community-based ads | https://www.bloomberg.com/news/articles/2024-08-23/reddit-rddt-looks-to-win-ad-dollars-with-community-not-personal-data | VERIFIED-META (paywall) |
| eMarketer, Reddit "For You" feed | https://www.emarketer.com/content/reddit-new-feeds-could-expand-advertisers-reach-beyond-niche-communities | VERIFIED-META |
| TWIMLcon 2022, Reddit rec platform | https://twimlai.com/conf/twimlcon/2022/session/platform-first-scaling-recommendation-and-personalization-at-reddit | VERIFIED-META |
| Reddit job ads (embeddings, recs) | https://job-boards.greenhouse.io/reddit/jobs/6685051 | UNVERIFIED as architecture |
| SNAP subreddit embeddings | https://snap.stanford.edu/data/web-RedditEmbeddings.html | VERIFIED-META |
