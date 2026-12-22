# Literature scan: Reddit co-membership networks, user segmentation and subreddit recommendation

Scope: a narrative literature review supporting the revision of a 6-month (Jan–Jun 2024) Reddit study. The study builds author×subreddit counts for about 500 subreddits, then runs KMeans segmentation, item-item cosine CF, a co-membership network with a disparity-filter backbone and Louvain communities, heavy-tail analysis, and top-2% "bot" removal.

Verification rule: **VERIFIED** means the bibliographic record (authors, venue, year, and the DOI or stable URL given) was seen in web search or fetch results during this session (22 Dec 2026). Summaries come from the abstracts and the indexed excerpts seen. Full texts were mostly not read, so check page-level claims against the PDF before quoting. **UNVERIFIED** means I could not confirm the record this session. Those items should not be cited until someone checks them.

---

## 1. Reddit community networks, subreddit similarity, and the data source

**1.1 Waller, I., & Anderson, A. (2021). Quantifying social organization and political polarization in online platforms. *Nature*, 600, 264–268.**
DOI: 10.1038/s41586-021-04167-x · code: https://github.com/CSSLab/social-dimensions · VERIFIED
Summary: Trains neural community embeddings from co-commenting behaviour alone (an arXiv version was titled "Community embeddings reveal large-scale cultural organization of online platforms"). Builds interpretable social dimensions (age, gender, partisanship) from seed pairs, then tracks polarization around the 2016 US election. The shift came mostly from new and newly political users.
Adopt for our project: this is the benchmark for subreddit similarity from co-membership. Compare our cosine projection with an embedding-based similarity, or at least reproduce one interpretable axis as an external validity check on the communities.

**1.2 Waller, I., & Anderson, A. (2019). Generalists and specialists: Using community embeddings to quantify activity diversity in online platforms. *WWW '19*.**
DOI: 10.1145/3308558.3313729 · PDF: https://www.cs.toronto.edu/~ashton/pubs/actdiv-www2019.pdf · VERIFIED
Summary: Defines the GS-score, which measures how far a user's activity spreads across the embedding space and not only how many communities they post in. Specialists are more loyal to their communities, generalists to the platform.
Adopt for our project: our entropy feature treats r/nba and r/basketball as being as different as r/nba and r/knitting. Add a similarity-aware diversity measure (GS-score style) and cite this paper to justify it.

**1.3 Martin, T. (2017). community2vec: Vector representations of online communities encode semantic relationships. *Proc. 2nd Workshop on NLP and Computational Social Science*, 27–31.**
URL: https://aclanthology.org/W17-2904/ · VERIFIED
Summary: Learns GloVe-style subreddit vectors from user co-occurrence across about 61k subreddits and shows "subreddit algebra" analogies (e.g. r/nba + r/minnesota ≈ r/timberwolves). The paper suggests community recommendation as an application.
Adopt for our project: cite as precedent that co-membership carries semantic structure. Use an analogy or nearest-neighbour sanity test as a qualitative check on our similarity matrix.

**1.4 Olson, R. S., & Neal, Z. P. (2015). Navigating the massive world of reddit: Using backbone networks to map user interests in social media. *PeerJ Computer Science*, 1:e4.**
URL: https://peerj.com/articles/cs-4 (arXiv:1312.3387) · VERIFIED
Summary: Projects user–subreddit data into a subreddit network, extracts a statistical backbone, and runs community detection. Finds 59 "interest meta-communities" and reports a small-world, modular structure. A public review notes that backboning drops weak-tie information.
Adopt for our project: this is the closest prior work to our pipeline (projection, backbone, communities) and must be cited and compared with. Like this paper, use a bipartite-aware backbone (Neal's SDSM) rather than only a disparity filter on cosine weights, and state openly what backboning discards.

**1.5 Kumar, S., Hamilton, W. L., Leskovec, J., & Jurafsky, D. (2018). Community interaction and conflict on the web. *WWW 2018*, 933–943.**
URL: https://arxiv.org/abs/1803.03697 · project: https://snap.stanford.edu/conflict · VERIFIED
Summary: Studies cross-subreddit "mobilisations" across about 36k communities. Less than 1% of communities start 74% of conflicts, and an LSTM with graph embeddings predicts conflicts.
Adopt for our project: shows that links between subreddits can be antagonistic. Co-membership similarity does not mean affinity, and the write-up should say so when it interprets edges or bridges with high betweenness.

**1.6 Datta, S., & Adar, E. (2019). Extracting inter-community conflicts in Reddit. *ICWSM 2019*, 146–157.**
URL: https://arxiv.org/abs/1808.04405 · PDF: https://cdn.aaai.org/ojs/3217/3217-28-6266-1-10-20190531.pdf · VERIFIED
Summary: Builds a signed subreddit-to-subreddit conflict network from how users are sanctioned and rewarded across communities, and releases the network data.
Adopt for our project: same caveat as 1.5. Optionally, overlay a signed or conflict layer to see whether our "bridge" subreddits are bridges or battlegrounds.
*Note:* the brief mentioned "Datta et al. multi-community engagement" and a Datta, Phelan & Adar (2017) paper. I could not verify that 2017 paper this session (UNVERIFIED, omitted). Tan & Lee (1.7) is the verified multi-community engagement reference.

**1.7 Tan, C., & Lee, L. (2015). All who wander: On the prevalence and characteristics of multi-community engagement. *WWW 2015*, 1056–1066.**
DOI: 10.1145/2736277.2741661 · arXiv:1503.01180 · VERIFIED
Summary: On Reddit and DBLP, users keep spreading across more communities over time ("wandering"). Multi-community features improve prediction of future activity.
Adopt for our project: the theoretical anchor for the "number of subreddits" and entropy features. Note that a 6-month window gives a snapshot of a drifting quantity, so report activity diversity per month as well as pooled.

**1.8 Hamilton, W. L., Zhang, J., Danescu-Niculescu-Mizil, C., Jurafsky, D., & Leskovec, J. (2017). Loyalty in online communities. *ICWSM 2017*, 540–543.**
URL: https://arxiv.org/abs/1703.03386 · PMC: https://pmc.ncbi.nlm.nih.gov/articles/PMC5774975 · VERIFIED (cite the ICWSM version, as the authors ask)
Summary: Defines loyalty as a user consistently preferring one community over others over time. Loyal communities have denser interaction networks, and loyalty can be predicted early.
Adopt for our project: gives a principled, time-based segment definition (loyal versus wandering). Use it to make the KMeans segments theory-informed, or as an external label for validating them.

**1.9 Zhang, J., Hamilton, W. L., Danescu-Niculescu-Mizil, C., Jurafsky, D., & Leskovec, J. (2017). Community identity and user engagement in a multi-community landscape. *ICWSM 2017*.**
arXiv:1705.09665 · PMC: https://pmc.ncbi.nlm.nih.gov/articles/PMC5774974 · VERIFIED
Summary: A language-based typology of about 300 subreddits on two axes, distinctiveness and dynamicity. Engagement and retention vary systematically with community type.
Adopt for our project: describe the detected network communities with interpretable covariates (e.g. distinctiveness) rather than labelling them by eye.

**1.10 Cunha, T., Jurgens, D., Tan, C., & Romero, D. (2019). Are all successful communities alike? Characterizing and predicting the success of online communities. *WWW 2019*.**
arXiv:1903.07724 · VERIFIED
Summary: Defines several success measures (growth, retention, and others) for subreddits created in 2014 and shows that they are predicted by different early behaviours. *Correction to the brief:* this is a community-success paper, not a migration study.
Adopt for our project: if we label communities "popular" or "core", say which success or popularity measure we mean. Popularity-by-count is only one of several.

**1.11 Newell, E., Jurgens, D., Saleem, H. M., Vala, H., Sassine, J., Armstrong, C., & Ruths, D. (2016). User migration in online social networks: A case study on Reddit during a period of community unrest. *ICWSM 2016*, 279–288.**
DOI: 10.1609/icwsm.v10i1.14750 · PDF: https://cdn.aaai.org/ojs/14750/14750-28-18268-1-2-20201228.pdf · VERIFIED
Summary: Uses comments, surveys, and cross-platform accounts to study migration away from Reddit during the 2015 unrest. Reddit's long tail of niche content kept users on the platform.
Adopt for our project: restricting the study to the top ~500 subreddits throws away the long tail this paper shows matters. That is a selection bias the report has to state, and ideally test with a sensitivity analysis (e.g. top 1,000 or 2,000).

**1.12 Van Koevering, K., Ye, M., & Kleinberg, J. (2024). What's in a niche? Migration patterns in online communities. arXiv:2407.11794 (preprint).**
URL: https://arxiv.org/abs/2407.11794 · VERIFIED (preprint, not peer reviewed)
Summary: Within a topic, users move in a consistent direction toward smaller, less toxic, more linguistically distinctive communities, which suggests specialisation.
Adopt for our project: supports the idea that the head-only sample (top 500) misses the direction users actually move in. Cite it as a preprint.

**1.13 Baumgartner, J., Zannettou, S., Keegan, B., Squire, M., & Blackburn, J. (2020). The Pushshift Reddit dataset. *ICWSM 2020*, 830–839.**
DOI: 10.1609/icwsm.v14i1.7347 · arXiv:2001.08435 · VERIFIED
Summary: Describes Pushshift's collection, the monthly dumps (651M submissions and 5.6B comments up to 2019), and the API.
Adopt for our project: the mandatory data-source citation. Report how Pushshift-style ingestion works, because collection lag affects which deleted or removed content is present.

**1.14 Arctic Shift (Heitmann, A.). Reddit data dumps and API (software/data project).**
URL: https://github.com/ArthurHeitmann/arctic_shift · VERIFIED (project exists; there is no peer-reviewed paper)
Summary: The community-maintained successor to the Pushshift dumps. It publishes monthly dumps via Academic Torrents plus an API, with no uptime guarantees. Secondary sources say it is not a complete mirror, especially for removed content.
Adopt for our project: cite it as software/data with the exact dump file names, month, and checksums (SHA-256). Record the download date, and spot-check completeness against a known subreddit.

**1.15 Medvedev, A. N., Lambiotte, R., & Delvenne, J.-C. (2019). The anatomy of Reddit: An overview of academic research. In *Dynamics On and Of Complex Networks III* (Springer Proc. Complexity), 183–204.**
DOI: 10.1007/978-3-030-14683-2_9 · arXiv:1810.10881 · VERIFIED
Summary: A survey of Reddit research, organised by post-centred and user-centred studies and by the methods used to extract structure and dynamics.
Adopt for our project: a good related-work scaffold and a way to place our study among existing Reddit network studies.

---

## 2. Bipartite projection and backbone extraction

**2.1 Serrano, M. Á., Boguñá, M., & Vespignani, A. (2009). Extracting the multiscale backbone of complex weighted networks. *PNAS*, 106(16), 6483–6488.**
DOI: 10.1073/pnas.0808904106 · arXiv:0904.2389 · VERIFIED
Summary: The disparity filter keeps an edge when its weight is a significant deviation from a local null in which each node's strength is spread uniformly over its edges. It keeps structure across scales better than a global threshold does.
Adopt for our project: keep it, but (a) report α and the multiple-testing logic, (b) note that the filter was designed for weighted unipartite networks and does not model the bipartite degree sequences, and (c) apply it to co-occurrence counts rather than to cosine scores already bounded in [0,1], or justify doing otherwise.

**2.2 Neal, Z. P. (2014). The backbone of bipartite projections: Inferring relationships from co-authorship, co-sponsorship, co-attendance and other co-behaviors. *Social Networks*, 39, 84–97.**
VERIFIED (title, journal, volume and pages seen in a Wikipedia reference and in citing papers). DOI not confirmed in this session; look it up on ScienceDirect before citing.
Summary: Introduces the stochastic degree sequence model (SDSM), which tests each projected edge against a null that conditions on the degrees of both node sets.
Adopt for our project: **the preferred backbone for our data**. Subreddit co-membership is a bipartite projection, and big subreddits overlap with everything by chance. SDSM controls for that, and a disparity filter applied after projection does not.

**2.3 Neal, Z. P. (2022). backbone: An R package to extract network backbones. *PLOS ONE*, 17(5), e0269137.**
DOI: 10.1371/journal.pone.0269137 · CRAN: backbone · VERIFIED
Summary: Software implementing SDSM, FDSM, the disparity filter and other backbones for weighted, bipartite and unweighted networks.
Adopt for our project: run SDSM (and FDSM if feasible) through this package, or a validated Python equivalent, and cite it.

**2.4 Neal, Z. P., Domagalski, R., & Sagan, B. (2021). Comparing alternatives to the fixed degree sequence model for extracting the backbone of bipartite projections. *Scientific Reports*, 11.**
URL: https://www.nature.com/articles/s41598-021-03238-3 (arXiv:2105.13396) · VERIFIED
Summary: Compares FFM, FRM, FCM, FDSM and SDSM null models and recommends SDSM when FDSM is impractical.
Adopt for our project: justifies choosing SDSM in the methods section.

**2.5 Saracco, F., Straka, M. J., Di Clemente, R., Gabrielli, A., Caldarelli, G., & Squartini, T. (2017). Inferring monopartite projections of bipartite networks: An entropy-based approach. *New Journal of Physics*, 19, 053022.**
DOI: 10.1088/1367-2630/aa6b38 · arXiv:1607.02481 · VERIFIED
Summary: Uses the Bipartite Configuration Model (BiCM, maximum entropy) to compute p-values for each projected link, then applies multiple-testing correction (FDR) to get a validated projection.
Adopt for our project: a principled alternative or robustness check to SDSM (the Python `bicm` package exists). Use FDR control rather than a fixed α.

**2.6 Tumminello, M., Miccichè, S., Lillo, F., Piilo, J., & Mantegna, R. N. (2011). Statistically validated networks in bipartite complex systems. *PLoS ONE*, 6(3), e17994.**
DOI: 10.1371/journal.pone.0017994 · VERIFIED
Summary: Validates each projected link with a hypergeometric test that accounts for node heterogeneity, plus Bonferroni or FDR correction.
Adopt for our project: the simplest statistically grounded projection for co-membership counts. It is cheap to compute for 500 subreddits (about 125k pairs) and easy to explain.

**2.7 Coscia, M., & Neffke, F. M. H. (2017). Network backboning with noisy data. *IEEE ICDE 2017*, 425–436.**
arXiv:1701.07336 · VERIFIED
Summary: The noise-corrected (NC) backbone treats edge weights as counts with a binomial-style noise model and keeps edges that exceed expectation. It often beats the disparity filter in recovering signal.
Adopt for our project: include NC as an alternative to the disparity filter in a backbone robustness table.

**2.8 Coscia, M., & Rossi, L. (2019). The impact of projection and backboning on network topologies. *ASONAM 2019*.**
arXiv:1906.09081 · VERIFIED
Summary: Crosses projection methods with backbone methods on real bipartite data. The combinations produce very different topologies (clustering, degree correlation, centralization).
Adopt for our project: **key methodological warning.** Our conclusions about modularity and betweenness may be artefacts of the projection-backbone choice. Report results across at least 2×2 combinations (e.g. cosine or raw counts × disparity filter or SDSM).

**2.9 Yassin, A., Haidar, A., Cherifi, H., Seba, H., & Togni, O. (2023). An evaluation tool for backbone extraction techniques in weighted complex networks. *Scientific Reports*.**
DOI: 10.1038/s41598-023-42076-3 · VERIFIED
Summary: Introduces `netbone`, a Python package that implements many backbone methods with evaluation metrics (edge or node fraction kept, weight preserved, component structure).
Adopt for our project: use `netbone` to run and compare backbones in Python, and report its evaluation metrics.
Related: Yassin, Cherifi, Seba & Togni (2025), "Exploring weighted network backbone extraction: A comparative analysis of structural techniques", *PLOS ONE*, https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12091788/ (VERIFIED). This is the comparative study the brief probably meant.

**2.10 Newman, M. E. J. (2001). Scientific collaboration networks. II. Shortest paths, weighted networks, and centrality. *Physical Review E*, 64, 016132.**
DOI: 10.1103/PhysRevE.64.016132 · VERIFIED
Summary: Proposes weighting projected ties by Σ 1/(n_p − 1), so that a co-membership in a crowded "event" counts for less. Also covers betweenness on collaboration networks. A later comment flags an error in the betweenness algorithm (arXiv:physics/0511084).
Adopt for our project: in our data the "event" is a user. A user active in 200 subreddits should add less to each pair than a user active in 2. Consider Newman-weighted projection as an alternative to plain cosine.

**2.11 Zhou, T., Ren, J., Medo, M., & Zhang, Y.-C. (2007). Bipartite network projection and personal recommendation. *Physical Review E*, 76, 046115.**
DOI: 10.1103/PhysRevE.76.046115 · VERIFIED
Summary: Resource-allocation (mass-diffusion, "ProbS") weighting of the one-mode projection, which is asymmetric and degree-aware. It beats standard CF on recommendation in the authors' experiments.
Adopt for our project: links the network and recommender halves of the project. Use ProbS/HeatS as a network-based recommender baseline alongside item-kNN.

**2.12 Opsahl, T., Agneessens, F., & Skvoretz, J. (2010). Node centrality in weighted networks: Generalizing degree and shortest paths. *Social Networks*, 32(3), 245–251.**
DOI: 10.1016/j.socnet.2010.03.006 · VERIFIED
Summary: Generalises degree, closeness and betweenness to weighted networks, including the rule that path length should use inverse weights.
Adopt for our project: **likely bug check.** If betweenness runs on similarity weights directly, then strong ties count as long paths. Convert to distance = 1/w (or −log w) and cite this paper.

**2.13 Brandes, U. (2001). A faster algorithm for betweenness centrality. *Journal of Mathematical Sociology*, 25(2), 163–177.**
DOI: 10.1080/0022250X.2001.9990249 · VERIFIED
Summary: The standard O(nm) algorithm (O(nm + n² log n) when weighted), as implemented in NetworkX.
Adopt for our project: cite it for the betweenness computation, and state whether betweenness is normalised and whether it was approximated by sampling k nodes.

---

## 3. Community detection rigour

**3.1 Fortunato, S. (2010). Community detection in graphs. *Physics Reports*, 486(3–5), 75–174.**
DOI: 10.1016/j.physrep.2009.11.002 · VERIFIED
Summary: The canonical review of methods, quality functions, benchmarks and pitfalls.
Adopt for our project: background citation for the methods choice.

**3.2 Fortunato, S., & Hric, D. (2016). Community detection in networks: A user guide. *Physics Reports*, 659, 1–44.**
DOI: 10.1016/j.physrep.2016.09.002 · VERIFIED
Summary: A practical guide covering what communities mean, how to validate them, significance testing, and the limits of modularity.
Adopt for our project: follow its validation checklist (null-model significance, stability, comparison of several methods).

**3.3 Traag, V. A., Waltman, L., & van Eck, N. J. (2019). From Louvain to Leiden: Guaranteeing well-connected communities. *Scientific Reports*, 9, 5233.**
DOI: 10.1038/s41598-019-41695-z · VERIFIED
Summary: Shows that Louvain can return badly connected or even disconnected communities. The Leiden algorithm guarantees connected communities and is faster.
Adopt for our project: **replace Louvain with Leiden** (`leidenalg` / igraph), or at least check every Louvain community for internal connectivity and report what you find.

**3.4 Fortunato, S., & Barthélemy, M. (2007). Resolution limit in community detection. *PNAS*, 104(1), 36–41.**
DOI: 10.1073/pnas.0605965104 · VERIFIED
Summary: Modularity cannot resolve communities smaller than a scale set by the total network size, so small communities get merged.
Adopt for our project: sweep the resolution parameter γ and report how the number and size of communities change. Do not report a single γ = 1 partition as "the" structure.

**3.5 Good, B. H., de Montjoye, Y.-A., & Clauset, A. (2010). Performance of modularity maximization in practical contexts. *Physical Review E*, 81, 046106.**
DOI: 10.1103/PhysRevE.81.046106 · VERIFIED
Summary: The modularity landscape is degenerate: there are exponentially many high-scoring partitions that disagree with one another and usually no clear global maximum.
Adopt for our project: run many seeds and report the spread of Q and the agreement between partitions (NMI/ARI across runs). Treat a high Q value by itself as weak evidence.

**3.6 Lancichinetti, A., & Fortunato, S. (2012). Consensus clustering in complex networks. *Scientific Reports*, 2, 336.**
DOI: 10.1038/srep00336 · VERIFIED
Summary: Combines many stochastic runs through a co-assignment (consensus) matrix and iterates until the partition is stable. This improves both stability and accuracy.
Adopt for our project: report a consensus partition over 100 or more Leiden runs, plus per-node co-assignment confidence.

**3.7 Peixoto, T. P. (2023). *Descriptive vs. inferential community detection in networks: Pitfalls, myths and half-truths*. Cambridge Elements in the Structure and Dynamics of Complex Networks. Cambridge University Press.**
DOI: 10.1017/9781009118897 · arXiv:2112.00183 · VERIFIED
Summary: Separates descriptive methods (modularity) from inferential ones (SBM). Modularity can find "communities" in random graphs, and inferential claims need a generative model.
Adopt for our project: either present the communities as descriptive only, or add a degree-corrected nested SBM (graph-tool) as an inferential comparison. Also run a modularity null test against configuration-model randomisations.

---

## 4. Heavy-tail fitting

**4.1 Clauset, A., Shalizi, C. R., & Newman, M. E. J. (2009). Power-law distributions in empirical data. *SIAM Review*, 51(4), 661–703.**
DOI: 10.1137/070710111 · VERIFIED
Summary: Fits by maximum likelihood with x_min chosen by KS minimisation, tests goodness of fit with a semi-parametric bootstrap, and compares alternatives with likelihood-ratio (Vuong) tests. It argues against log-log regression.
Adopt for our project: report x_min, α with bootstrap SE, the goodness-of-fit p-value, and likelihood-ratio R and p against lognormal, exponential and truncated power law. Use discrete fits, because activity counts are integers.

**4.2 Alstott, J., Bullmore, E., & Plenz, D. (2014). powerlaw: A Python package for analysis of heavy-tailed distributions. *PLoS ONE*, 9(1), e85777.**
DOI: 10.1371/journal.pone.0085777 · VERIFIED (a correction to Fig. 1 exists, PMC4000211)
Summary: Implements the Clauset et al. pipeline in Python. Its `distribution_compare` returns normalised log-likelihood ratios and p-values.
Adopt for our project: cite with version number. Set `discrete=True` and report `normalized_ratio=True` results. A p-value above 0.1 means "cannot distinguish", not "lognormal wins".

**4.3 Broido, A. D., & Clauset, A. (2019). Scale-free networks are rare. *Nature Communications*, 10, 1017.**
DOI: 10.1038/s41467-019-08746-5 · VERIFIED
Summary: Across about 1,000 networks, strong scale-free structure is rare. Social networks are at best weakly scale free, and lognormals often fit as well or better.
Adopt for our project: avoid calling the network "scale-free". Use graded language ("heavy-tailed, consistent with lognormal").

**4.4 Voitalov, I., van der Hoorn, P., van der Hofstad, R., & Krioukov, D. (2019). Scale-free networks well done. *Physical Review Research*, 1, 033034.**
DOI: 10.1103/PhysRevResearch.1.033034 · VERIFIED
Summary: Defines power-law tails as regularly varying and uses consistent extreme-value-theory estimators (Hill, moments, kernel). Concludes scale-free networks are not rare.
Adopt for our project: cite it with 4.3 to show the debate is open. Optionally add a Hill-estimator robustness check on the tail exponent.

**4.5 Jiang, B. (2013). Head/tail breaks: A new classification scheme for data with a heavy-tailed distribution. *The Professional Geographer*, 65(3), 482–494.**
DOI: 10.1080/00330124.2012.700499 · arXiv:1209.2801 · VERIFIED
Summary: Splits the data at the mean again and again, recursing on the head while the head stays a minority (e.g. under 40%). The resulting ht-index measures hierarchy.
Adopt for our project: a useful descriptive way to define "heavy users" without arbitrary cut-offs. It is a classification heuristic, not a statistical test, so present it as descriptive and report the stopping rule.

---

## 5. Bot detection and data cleaning on Reddit

**5.1 Gaffney, D., & Matias, J. N. (2018). Caveat emptor, computational social science: Large-scale missing data in a widely-published Reddit corpus. *PLOS ONE*, 13(7), e0200162.**
DOI: 10.1371/journal.pone.0200162 · VERIFIED
Summary: Finds large ID gaps in the Baumgartner/Pushshift corpus that are not explained by deletion. Rates the risk as strong for user-history and network studies, moderate for participation counts, and lesser for ML that makes no representativeness claims.
Adopt for our project: **our study is in the highest-risk category** (user histories plus a network). Do an ID-gap or coverage audit on the 2024 dumps, report the share of `[deleted]` authors, and state how they are handled.
Related: J. Hessel's Reddit gaps page, https://www.cs.cornell.edu/~jhessel/reddit/gaps.html (seen in search results; it reports that only about 10% of gaps could be filled).

**5.2 Ng, L. H. X., & Carley, K. M. (2023). BotBuster: Multi-platform bot detection using a mixture of experts. *ICWSM 2023*, 17(1), 686–697.**
URL: https://ojs.aaai.org/index.php/ICWSM/article/view/22179 (arXiv:2207.13658) · VERIFIED
Summary: Mixture-of-experts detector (username, profile, posts). F1 is 73.5 on Twitter but only about 60 on a Reddit dataset, and a stable classification needs about 36 posts.
Adopt for our project: shows that Reddit bot detection is hard and imperfect. Removing the top 2% most active users is not bot detection. Use known-bot lists, name heuristics (AutoModerator, `*bot`), and behavioural checks (templated text, near-zero inter-post variance). Report sensitivity of results with and without removal.

**5.3 Hurtado, S., Ray, P., & Marculescu, R. (2019). Bot detection in Reddit political discussion. *Proc. SocialSense '19* (CPS-IoT Week), 30–35.**
DOI: 10.1145/3313294.3313386 · VERIFIED (abstract and citations only)
Summary: Graph-based detection of coordinated bot-like accounts in Reddit political subreddits, described by later papers as one of the first Reddit-specific bot studies.
Adopt for our project: precedent for network-based (co-activity) bot signals, which our bipartite data could support.

**5.4 Ferrara, E., Varol, O., Davis, C., Menczer, F., & Flammini, A. (2016). The rise of social bots. *Communications of the ACM*, 59(7), 96–104.**
DOI: 10.1145/2818717 · VERIFIED
Summary: The standard overview of what social bots are, the harms they cause, and families of detection methods.
Adopt for our project: background citation for defining "bot" in the methods. It separates benign utility bots (AutoModerator, RemindMeBot) from deceptive ones. Reddit has many of the benign kind, and they should be excluded explicitly by name.

**5.5 Moderation-bot identification by account list (practice in the moderation literature).**
Example: "All that's happening behind the scenes: Putting the spotlight on volunteer moderator labor in Reddit", arXiv:2205.14529 (VERIFIED as found). It flags names containing "bot" or "auto" plus AutoModerator, then checks very active accounts by hand (39 bots out of 967 moderator accounts).
Adopt for our project: copy this transparent, auditable procedure (name rules, a manual check of a sample, and published lists of excluded accounts) instead of a percentile cut. (No authoritative public Reddit bot list was found this session.)

---

## 6. Recommender evaluation rigour

**6.1 Ferrari Dacrema, M., Cremonesi, P., & Jannach, D. (2019). Are we really making much progress? A worrying analysis of recent neural recommendation approaches. *RecSys '19*.**
DOI: 10.1145/3298689.3347058 · code: https://github.com/MaurizioFD/RecSys2019_DeepLearning_Evaluation · VERIFIED
Summary: Only 7 of 18 neural methods could be reproduced, and 6 of those 7 lost to tuned kNN or graph heuristics.
Adopt for our project: tuned simple baselines are the standard. Tune item-kNN's neighbourhood size and shrinkage, and compare against several strong baselines, not only popularity.

**6.2 Rendle, S., Zhang, L., & Koren, Y. (2019). On the difficulty of evaluating baselines: A study on recommender systems. arXiv:1905.01395.**
URL: https://arxiv.org/abs/1905.01395 · VERIFIED
Summary: A properly tuned matrix factorisation beats many reported "state-of-the-art" results on MovieLens 10M. Baselines in papers are often under-tuned.
Adopt for our project: tune every baseline with the same budget on a validation split and report the hyperparameter grids.

**6.3 Krichene, W., & Rendle, S. (2020). On sampled metrics for item recommendation. *KDD 2020*, 1748–1757.**
DOI: 10.1145/3394486.3403226 · VERIFIED
Summary: Metrics computed against a sample of negatives can disagree with full-ranking metrics and even flip which model wins.
Adopt for our project: with only about 500 items, rank all items (no negative sampling) when computing P@10, R@10 and NDCG@10.

**6.4 Steck, H. (2019). Embarrassingly shallow autoencoders for sparse data. *WWW 2019*, 3251–3257.**
DOI: 10.1145/3308558.3313710 · VERIFIED
Summary: EASE^R is a closed-form linear item-item model with a zero-diagonal constraint. It matches or beats deep CF on several benchmarks.
Adopt for our project: with about 500 items, EASE is trivial to compute (a 500×500 inversion) and is a strong learned item-item baseline next to cosine kNN.

**6.5 Hu, Y., Koren, Y., & Volinsky, C. (2008). Collaborative filtering for implicit feedback datasets. *ICDM 2008*, 263–272.**
DOI: 10.1109/ICDM.2008.22 · VERIFIED
Summary: Weighted ALS for implicit data, with confidence c = 1 + α·r. Interaction counts become confidence weights, not ratings.
Adopt for our project: our counts are implicit feedback. Add implicit ALS (the `implicit` library) as a baseline and apply log or confidence scaling to counts.

**6.6 Sarwar, B., Karypis, G., Konstan, J., & Riedl, J. (2001). Item-based collaborative filtering recommendation algorithms. *WWW 2001*, 285–295.**
DOI: 10.1145/371920.372071 · VERIFIED
Summary: The original item-based CF paper, covering cosine and adjusted-cosine similarity and their speed and quality advantages over user-based CF.
Adopt for our project: the correct primary citation for our item-item cosine method.

**6.7 Meng, Z., McCreadie, R., Macdonald, C., & Ounis, I. (2020). Exploring data splitting strategies for the evaluation of recommendation models. arXiv:2007.13237 (RecSys 2020 short paper; venue not confirmed this session).**
URL: https://arxiv.org/abs/2007.13237 · VERIFIED (preprint record); venue UNVERIFIED
Summary: Random, leave-one-out and temporal splits change how systems rank against one another on the same data and metrics.
Adopt for our project: use a global temporal split (e.g. Jan–Apr train, May validation, Jun test) and evaluate only on new user–subreddit pairs first seen in the test period.

**6.8 Ji, Y., Sun, A., Zhang, J., & Li, C. (2023). A critical study on data leakage in recommender system offline evaluation. *ACM Transactions on Information Systems*, 41(3), 75:1–75:27.**
URL: https://dblp.org/rec/journals/tois/JiS0L23 (arXiv:2010.11060) · VERIFIED
Summary: Ignoring the global timeline lets models train on "future" data. This changes the measured accuracy and makes model rankings unpredictable.
Adopt for our project: the popularity baseline and the similarity matrix must be computed from the training period only. Document this explicitly.

**6.9 Kaminskas, M., & Bridge, D. (2016/2017). Diversity, serendipity, novelty, and coverage: A survey and empirical analysis of beyond-accuracy objectives in recommender systems. *ACM Transactions on Interactive Intelligent Systems*, 7(1).**
DOI: 10.1145/2926720 · VERIFIED
Summary: Defines and compares beyond-accuracy metrics and finds that novelty raises coverage.
Adopt for our project: report catalogue coverage, mean popularity rank or novelty, and intra-list diversity, so the reader can see whether the CF recommender does more than recommend r/AskReddit.

**6.10 Subreddit-recommendation precedents.**
- Das, A. K., Bhat, N., Guha, S., & Palan, J. (2019). A personalized subreddit recommendation engine. arXiv:1905.01263. VERIFIED (student preprint, not peer reviewed). A hybrid of CF and content features built from comment data.
- Cheng, D., Yan, K., Keung, P., & Smith, N. A. (2022). The Engage corpus: A social media dataset for text-based recommender systems. *LREC 2022*, 1885–1889. https://aclanthology.org/2022.lrec-1.200/ VERIFIED. Predicts future subreddit engagement from history and includes NCF baselines.
Adopt for our project: Engage frames the task the way we should: predict new engagement in a future window. Cite it as the closest peer-reviewed task definition.

---

## 7. Clustering validity for user segmentation

**7.1 Rousseeuw, P. J. (1987). Silhouettes: A graphical aid to the interpretation and validation of cluster analysis. *Journal of Computational and Applied Mathematics*, 20, 53–65.**
DOI: 10.1016/0377-0427(87)90125-7 · VERIFIED
**7.2 Caliński, T., & Harabasz, J. (1974). A dendrite method for cluster analysis. *Communications in Statistics*, 3(1), 1–27.**
DOI: 10.1080/03610927408827101 · VERIFIED (DOI seen via a Wikipedia reference; check with the publisher)
**7.3 Davies, D. L., & Bouldin, D. W. (1979). A cluster separation measure. *IEEE TPAMI*, PAMI-1(2), 224–227.**
DOI: 10.1109/TPAMI.1979.4766909 · VERIFIED
Summary (7.1–7.3): the three standard internal validity indices.
Adopt for our project: report all three across k = 2…10, computed on a fixed random subsample for silhouette (O(n²)). Note that they favour convex, KMeans-shaped clusters, so agreement among them is not proof that real clusters exist.

**7.4 Tibshirani, R., Walther, G., & Hastie, T. (2001). Estimating the number of clusters in a data set via the gap statistic. *JRSS B*, 63(2), 411–423.**
DOI: 10.1111/1467-9868.00293 · VERIFIED
Summary: Compares log W_k with its expectation under a uniform reference and picks the smallest k within one SE of the maximum gap. Unlike the indices above, it can support k = 1 ("no clusters").
Adopt for our project: **essential**. Three heavy-tailed, correlated features may form a continuum rather than clusters, and the gap statistic tests k = 1 explicitly.

**7.5 von Luxburg, U. (2010). Clustering stability: An overview. *Foundations and Trends in Machine Learning*, 2(3), 235–274.**
DOI: 10.1561/2200000008 · VERIFIED
Summary: Reviews resampling-stability protocols for model selection. It warns that stability does not always pick the right k (e.g. KMeans is stable for some wrong k with symmetric data).
Adopt for our project: report bootstrap stability (ARI between runs on resamples), with this paper's caveat.

**7.6 Hennig, C. (2007). Cluster-wise assessment of cluster stability. *Computational Statistics & Data Analysis*, 52(1), 258–271.**
URL: https://ideas.repec.org/a/eee/csdana/v52y2007i1p258-271.html · VERIFIED
Summary: Measures each cluster's stability by its bootstrap Jaccard with the closest matching cluster. Common rules of thumb: ≥ 0.75 stable, ≤ 0.5 dissolved. Implemented in R `fpc::clusterboot`.
Adopt for our project: report per-segment Jaccard stability. Segments below 0.6 should not be interpreted as user "types".

**7.7 Hennig, C., & Liao, T. F. (2013). How to find an appropriate clustering for mixed-type variables with application to socio-economic stratification. *JRSS C*, 62(3), 309–369 (with discussion).**
URL: https://econpapers.repec.org/RePEc:bla:jorssc:v:62:y:2013:i:3:p:309-369 · VERIFIED
Summary: Argues that the choice of clustering method and k should follow the research aim. Compares mixture models with dissimilarity methods and tests clusterings against a null model.
Adopt for our project: say what the segments are for (description, targeting, or a recommender stratum) and pick the method on that basis. Test the clustering against a null model.

**7.8 Campello, R. J. G. B., Moulavi, D., & Sander, J. (2013). Density-based clustering based on hierarchical density estimates. *PAKDD 2013*, LNCS 7819, 160–172.**
DOI: 10.1007/978-3-642-37456-2_14 · VERIFIED (journal extension: Campello, Moulavi, Zimek & Sander, 2015, *ACM TKDD* 10(1), DOI 10.1145/2733381)
Summary: HDBSCAN finds clusters of varying density and labels noise points.
Adopt for our project: an alternative to KMeans for skewed features. Fit a Gaussian mixture with BIC as a third option and report how much the methods agree (ARI).

**7.9 Participation inequality and user typologies.**
- Nielsen, J. (2006). Participation inequality: The 90-9-1 rule for social features. Nielsen Norman Group. https://www.nngroup.com/articles/participation-inequality/ VERIFIED (practitioner essay, not peer reviewed).
- van Mierlo, T. (2014). The 1% rule in four digital health social networks: An observational study. *Journal of Medical Internet Research*, 16(2), e33. https://pubmed.ncbi.nlm.nih.gov/24496109/ VERIFIED. Empirically confirms the lurker, contributor and superuser split (1.3%, 24.0% and 74.7% of content).
Adopt for our project: use the peer-reviewed van Mierlo paper as the anchor, and Nielsen only as the origin of the term. Note that our data cannot see lurkers: everyone in the sample has at least one interaction. Segment labels must therefore not say "lurker", and the Gini and head/tail findings describe contributors only.

---

## 8. Ethics, terms of use and pseudonymisation

**8.1 Proferes, N., Jones, N., Gilbert, S., Fiesler, C., & Zimmer, M. (2021). Studying Reddit: A systematic overview of disciplines, approaches, methods, and ethics. *Social Media + Society*, 7(2).**
DOI: 10.1177/20563051211019004 · VERIFIED
Summary: A review of 727 Reddit papers from 2010 to 2020. Pushshift and the Reddit API dominate, about 30% describe their data collection incompletely, and few discuss ethics.
Adopt for our project: avoid both failings. Write a complete data-provenance section and an ethics statement.

**8.2 Fiesler, C., Zimmer, M., Proferes, N., Gilbert, S., & Jones, N. (2024). Remember the human: A systematic review of ethical considerations in Reddit research. *Proc. ACM on Human-Computer Interaction*, 8(GROUP), 1–33.**
DOI: 10.1145/3633070 · VERIFIED (DOI seen in a repository record; confirm on doi.org)
Summary: Analyses how 134 Reddit papers handle ethics (consent, anonymisation, quoting, IRB review).
Adopt for our project: use it as the checklist for the ethics section.

**8.3 Fiesler, C., & Proferes, N. (2018). "Participant" perceptions of Twitter research ethics. *Social Media + Society*, 4(1).**
DOI: 10.1177/2056305118763366 · VERIFIED
Summary: A survey of 268 users. Most did not know their public posts could be used in research, and comfort depended on context.
Adopt for our project: "public" does not mean consented. Justify the aggregate-only analysis on this basis, and never publish usernames or verbatim quotes.

**8.4 franzke, a. s., Bechmann, A., Zimmer, M., Ess, C., & AoIR (2020). *Internet Research: Ethical Guidelines 3.0*. Association of Internet Researchers.**
URL: https://aoir.org/reports/ethics3.pdf · landing page: https://aoir.org/ire30/ · VERIFIED (approved October 2019, often cited as 2020)
Summary: A process-based, context-sensitive ethics framework covering big data and ML.
Adopt for our project: cite it as the ethics framework and follow its risk and benefit reasoning in the ethics statement.

**8.5 Reddit Data API Terms, Developer Terms and Public Content Policy (2023–2024).**
VERIFIED only via secondary reporting: TechCrunch (9 May 2024), https://techcrunch.com/2024/05/09/reddit-locks-down-its-public-data-in-new-content-policy-says-use-now-requires-a-contract. The primary redditinc.com text was not retrieved this session, so treat the primary terms as UNVERIFIED until someone reads them.
Summary: Reddit restricted API access in 2023 and in 2024 began requiring contracts for commercial use. Non-commercial research access is described as permitted with guardrails.
Adopt for our project: read the current primary terms and quote the clause that covers academic, non-commercial use. Say the work uses third-party archival dumps (Arctic Shift), which are not Reddit-licensed, and discuss what that means. Do not redistribute raw data. Publish code plus derived, aggregated matrices only.

**8.6 Pseudonymisation practice (synthesised from 8.1–8.4).** Hash usernames with a secret salt (HMAC-SHA256) that is never committed. Drop usernames from all outputs. Enforce a minimum cell size (e.g. k ≥ 10 users) for any reported subreddit-pair statistic. Exclude sensitive subreddits (health, sexuality, recovery) from named figures, or add a note. Remove deleted-account rows rather than recover them.

---

## Top 15 must-cite (ranked)

1. Olson & Neal (2015), PeerJ CS. The closest prior Reddit backbone and community map.
2. Baumgartner et al. (2020), ICWSM. The data source.
3. Gaffney & Matias (2018), PLOS ONE. Missing-data risk for network and user-history studies.
4. Serrano, Boguñá & Vespignani (2009), PNAS. The method currently used.
5. Neal (2014), Social Networks (SDSM), with Neal (2022) PLOS ONE for the software. The correct null for bipartite projections.
6. Coscia & Rossi (2019), ASONAM. Projection and backbone choices change topology.
7. Traag, Waltman & van Eck (2019), Sci. Rep. Leiden over Louvain.
8. Fortunato & Hric (2016), Phys. Rep. The validation checklist.
9. Good, de Montjoye & Clauset (2010), PRE, with Fortunato & Barthélemy (2007), PNAS. Modularity degeneracy and resolution limit.
10. Clauset, Shalizi & Newman (2009), SIAM Rev., with Alstott et al. (2014). Heavy-tail fitting.
11. Broido & Clauset (2019), Nat. Commun. Language about "scale-free".
12. Waller & Anderson (2021), Nature. State-of-the-art subreddit similarity.
13. Ji et al. (2023), TOIS, with Meng et al. (2020). Temporal split and leakage.
14. Ferrari Dacrema et al. (2019), RecSys. Tuned baselines.
15. Proferes et al. (2021), Social Media + Society, with AoIR (2020). Data provenance and ethics.

Close runners-up: Tibshirani et al. (2001) gap statistic; Hennig (2007); Tan & Lee (2015); Peixoto (2023); Opsahl et al. (2010); Krichene & Rendle (2020); Steck (2019); Hu et al. (2008); Sarwar et al. (2001); Kaminskas & Bridge (2016).

---

## Methods we should adopt (summary)

**Data and cleaning**
- Record dump provenance: file names, SHA-256, download date, Arctic Shift version. Audit coverage (ID gaps, `[deleted]` share) per month, following Gaffney & Matias.
- Replace "top 2% = bots" with a documented bot procedure: AutoModerator and named utility bots, name heuristics, behavioural flags, and a manual check of a sample. Publish the exclusion list. Run results with and without the excluded accounts.
- Run a sensitivity analysis on the subreddit universe (top 500 against top 1,000 or 2,000), because the long tail matters (Newell et al. 2016).

**Network**
- Build the projection as a bipartite-aware significance test: SDSM (backbone package) or BiCM/hypergeometric with FDR. Keep the disparity filter as a comparison. Report a 2×2 or larger grid of projection × backbone choices, following Coscia & Rossi.
- Consider Newman (2001) weighting that discounts hyperactive users.
- Use Leiden with a resolution sweep and 100+ seeds, form a consensus partition, and report NMI/ARI between runs. Compare against degree-corrected configuration-model nulls. Optionally add an SBM (Peixoto) for inference.
- Compute betweenness on distance = 1/w (Opsahl et al.) with the Brandes algorithm, and state normalisation and sampling.

**Heavy tails**
- Use the Clauset–Shalizi–Newman pipeline with discrete fits: x_min, α ± SE, bootstrap goodness-of-fit p, and LR tests against lognormal, truncated power law and exponential. Use graded wording. Add a Hill-estimator check. Gini with bootstrap CIs. Head/tail breaks as description only.

**Segmentation**
- State the purpose. Test k = 1 with the gap statistic. Report silhouette, CH and DB across k. Report bootstrap stability overall and per cluster (Hennig Jaccard). Compare KMeans with GMM (BIC) and HDBSCAN. Add a similarity-aware diversity feature (GS-score style). Avoid "lurker" labels.

**Recommender**
- Use a global temporal split (train Jan–Apr, validate May, test Jun), with popularity and similarity built from the training period only. Rank the full catalogue (no sampled metrics).
- Baselines: popularity, tuned item-kNN (Sarwar), EASE (Steck), implicit ALS (Hu et al.), and ProbS (Zhou et al.).
- Metrics: P/R/NDCG/MAP@10 with bootstrap CIs and a paired significance test, plus coverage, novelty and diversity (Kaminskas & Bridge). Report results by user segment (cold or light versus heavy users).

**Ethics and reporting**
- Write an ethics statement citing AoIR 3.0, Fiesler & Proferes, and Proferes et al. Use salted-hash pseudonymisation and minimum cell sizes, publish no usernames or quotes, check Reddit's current terms, and release only code and aggregates.
