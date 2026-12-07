# Paper selection

Speed-first shortlist: 2 candidates, taken in order; the first that passed the feasibility gate was chosen. Checked 2026-12-02 from the lab publication list (https://ufdatastudio.com/publications/).

## Candidate 1: What data should I include in my POS tagging training set?

- Venue and year: Findings of the Association for Computational Linguistics: EMNLP 2025, pages 8439 to 8455
- Authors: Zoey Liu (University of Florida), Masoud Jasbi (UC Davis), Christan Grant (University of Florida), Kenji Sagae (UC Davis), Emily Prud'hommeaux (Boston College). Grant is third of 5 authors, with the University of Florida affiliation printed on the paper.
- Open access: https://aclanthology.org/2025.findings-emnlp.448.pdf (DOI 10.18653/v1/2025.findings-emnlp.448)
- Code: https://github.com/ufcompling/unlabeled_pos at commit 325bd0af8475c2e6ead27e836153132c9b480e9d. No LICENSE file (raw LICENSE returns 404; README holds only the title). The code is read in private/ only; the mechanism will be reimplemented.
- Released outputs: results/finalized_1000_pos_results_new.txt in the same repository (per-iteration F1 for every treebank), no license.
- Data: Universal Dependencies UD_Irish-IDT, tag r2.14, License: CC BY-SA 3.0 (from the treebank README.txt). Train 4,005 sentences and 95,881 tokens; test 454 sentences and 10,109 tokens (stats.xml).
- Software: sklearn-crfsuite and python-crfsuite from pip, scikit-learn.

Feasibility gate:
- Authorship: pass (Grant is a co-author with a Florida affiliation).
- Access: pass (open-access PDF).
- Artifact: pass with a condition (unlicensed code, so private reading and a fresh reimplementation).
- Data: pass (public, CC BY-SA 3.0, text corpus with no personal data).
- Compute fit: pass by estimate, unrun. CRF training on 1,000 to 10,000 tokens plus marginals over a pool of about 95,000 tokens per round; the paper reports a single CPU core and 8 GB of RAM. Estimated under 15 minutes per run for 19 rounds of AL and 19 of random sampling on one treebank; this estimate is unrun.
- Scale: pass. The effect is visible at small budgets in the released outputs for Irish: AL F1 0.801 vs random 0.763 at about 2,000 tokens, 0.861 vs 0.825 at about 5,000, 0.891 vs 0.864 at about 10,000 (released-output replay of the repository file, not a run).

Substance scores:
- Scientific value 22 of 30: a statistical comparison of uncertainty sampling against random sampling over 112 treebanks, useful for language documentation.
- Centrality 17 of 25: Grant is a middle author; the lead is a UF linguistics colleague.
- Headroom 15 of 20: the "F1" the code writes is a mean of per-sentence weighted F1, while the paper describes a corpus-level weighted F1; only 1 initial training set is visible per treebank in the released file; the random baseline uses one seed.
- Scale invariance 13 of 15: the AL advantage shows within the first 10,000 tokens.
- Application and fit 8 of 10: CPU-only, pip, public data; matches the data science and IR focus of the package.
- Total: 75 of 100.

Ethics check: UD_Irish-IDT is released, licensed newswire, legal and literary text annotated with POS tags; no people data, no de-identification issue. The paper's own concern (community consent for endangered-language data) does not apply to this published treebank.

## Candidate 2: Let The Jury Decide: Fair Demonstration Selection for In-Context Learning through Incremental Greedy Evaluation

- Venue and year: Findings of ACL 2025 (https://aclanthology.org/2025.findings-acl.968/)
- Authors: Sadaf MD Halim, Chen Zhao, Xintao Wu, Latifur Khan, Christan Grant, Fariha Ishrat Rahman, Feng Chen
- Not gated: Candidate 1 passed first. It also depends on LLM in-context generation, which the speed rule rules out.

## Chosen paper

Chosen paper: Candidate 1, "What data should I include in my POS tagging training set?" (Liu, Jasbi, Grant, Sagae, Prud'hommeaux, Findings of EMNLP 2025).

Why it won: it was the first to pass the gate; the primary experiment (uncertainty sampling versus random sampling for a CRF tagger on UD_Irish-IDT, weighted F1 on the full test set) runs on a CPU with pip packages and a CC BY-SA treebank. The GPT-4.1-mini in-context part is out of scope (paid API) and stays unrun.
