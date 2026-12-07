# Gap

## Demonstrated

Liu, Jasbi, Grant, Sagae and Prud'hommeaux (Findings of EMNLP 2025) simulate annotation for POS tagging on 112 UD v2.14 treebanks. Starting from about 1,000 random tokens, a CRF tagger is retrained after each batch of about 500 tokens chosen either by uncertainty sampling (lowest mean marginal probability of the predicted tag) or at random. Evaluation is F1 on each treebank's full test split. For UD_Irish-IDT the released outputs give AL 0.861 vs random 0.825 at about 5,000 tokens, and a Weibull growth rate of 0.000243 for AL vs 0.000115 for random (Section 4.3). Assumptions: annotation cost is counted in tokens, the annotator is simulated by gold labels, and 3 random initial sets are used with one random trajectory each.

## Reproducible here

The CRF part on UD_Irish-IDT runs on one CPU core with pip packages: a fresh reimplementation reproduced the ordering on the dev split (BASELINE_FIDELITY.md). The 112-treebank sweep, the brms growth-curve fits in R and the GPT-4.1-mini in-context part (paid API) are out of scope.

## Weakness

The paper compares strategies at equal token budgets but does not ask what the uncertainty score selects. A mean of per-token marginals favours short sentences: on the dev slice AL added sentences of 13.4 tokens on average against 25.4 for random (3 seeds, 8 rounds each, authored diagnostic). At a fixed token budget, shorter sentences mean more sentences, more sentence starts and ends, and a wider spread of contexts. Part of the reported AL gain could come from sentence length rather than model uncertainty. The paper also reports a sentence-mean F1 in its code while the text describes corpus weighted F1; on dev the AL gain is 0.039 on the first and 0.030 on the second.

## Prior work

The paper does not test a length control; its related work cites the active learning survey by Settles (2009, "Active learning literature survey", University of Wisconsin technical report) for the framework. A literature search was not run at quick depth, so earlier or later work on length effects in sequence-labelling uncertainty sampling may already cover this idea; that is unchecked.

## Outcomes

- Useful: a length-matched random control (random sentences of at most 15 tokens) recovers at least half of the AL minus random gap on the test split at about 5,000 tokens, or a clear tie with random shows length explains none of it. Either result says what the uncertainty score buys.
- Partial: the control recovers between 0.2 and 0.5 of the gap.
- Failure or inconclusive: AL does not beat random on test, or the 95% interval of the control minus random difference is wider than plus or minus 0.006 F1.
