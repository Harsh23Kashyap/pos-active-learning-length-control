# Findings

Paper: Liu, Jasbi, Grant, Sagae and Prud'hommeaux, "What data should I include in my POS tagging training set?", Findings of EMNLP 2025. Question tested here: on UD_Irish-IDT r2.14 with a CRF tagger, how much of the uncertainty-sampling (AL) gain over random sampling comes back if random sampling is limited to short sentences?

## Primary result

Inconclusive. The precision floor was not met. Short-sentence random sampling minus random sampling was 0.0039 corpus weighted F1 (95% CI -0.0030 to 0.0108, n = 5 paired seeds, 4 of 5 seeds positive), measured after round 8, at about 5,000 labelled tokens, on all 454 test sentences (10,109 tokens). The interval's half width was 0.0069, above the 0.006 floor fixed in the sealed protocol, so the protocol's verdict is inconclusive. The share of the AL gap that this recovers, S, has a point estimate of 0.147. That value would sit in the "little" band (0.2 or less), but at this precision it is not a claim. The target of S at least 0.5 was not reached.

Label: actual local execution, separately implemented local validation, clean rerun.

## Control beside it

The paper's comparison held up. AL minus random was 0.0266 corpus weighted F1 (95% CI 0.0203 to 0.0328), with AL ahead in 5 of 5 seeds. Mean round-8 corpus weighted F1 over the 5 seeds: AL 0.8608, random 0.8343, short 0.8382. On sentence-mean F1, the quantity in the authors' released results file, AL minus random was 0.0349 (95% CI 0.0221 to 0.0477). The released Irish gap at about 5,000 tokens is 0.036 (released-output replay, not a run).

## What failed

- The length explanation could not be tested as designed. AL added shorter sentences than random in 5 of 5 seeds (mean 13.7 tokens against 23.4), but the short arm added sentences of 9.9 tokens on average, 3.8 tokens from AL's mean. The protocol allowed at most 3, so the mechanism reading is labelled untested.
- The secondary novelty arm (unseen lowercase word forms first) did worse than random by 0.0107 (95% CI -0.0227 to 0.0014). It was already seen on dev before the seal, so it is descriptive only.

## Checks on the run

- An independent validator that imports none of the run code passed 23 of 23 checks. It recomputed S = 0.147 and the same verdict, and rejected 5 of 5 deliberately corrupted copies of the results.
- A clean rerun in the same locked environment matched 180 of 180 result rows, with 0 field mismatches and a maximum round-8 F1 difference of 0.0.

## Limits

One treebank (Irish), one tagger family (first-order CRF), one budget point (about 5,000 tokens), 5 seeds. The 15-token threshold came from the dev mean of AL's added sentences and was not tuned. The result says nothing about the paper's other 111 treebanks, larger budgets, neural taggers or real annotation cost per sentence. Novelty against prior length-control studies was not searched.

## Unrun

- More seeds, or a short arm matched in sentence length to AL, which would be needed to meet the floor and test the mechanism. Not specified or sealed.
- The paper's 112-treebank sweep and its Weibull growth-curve fits (brms in R).
- The GPT-4.1-mini in-context comparison (paid API).
- A literature search for prior length-control studies.
