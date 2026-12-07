# Protocol: does sentence length explain the uncertainty-sampling gain for Irish POS tagging?

## Status at registration

UNRUN; locally frozen on 2026-12-02 by `python3 -m prt seal` (results/freeze.json). The test split has not been read by any model in this package. Dev-split exposure is listed in results/exposure-ledger.md.

## Question

At a budget of about 5,000 labelled tokens, how much of the corpus weighted F1 gain of uncertainty sampling (AL) over random sampling for a CRF POS tagger on UD_Irish-IDT is recovered by randomly sampling short sentences only?

## Hypothesis

The mean-marginal confidence score ranks short sentences as least confident (dev: AL added sentences of 13.4 tokens on average against 25.4 for random). If the AL gain comes mainly from spending the token budget on many short sentences, a random short-sentence arm recovers at least half of the AL minus random gap. The alternative is that uncertainty adds information beyond length, in which case the short arm recovers 0.2 or less of the gap.

## Data

UD_Irish-IDT tag r2.14 (CC BY-SA 3.0). Pool: train split, 4,005 sentences, 95,881 tokens, sha256 d1977d4e06adb87126a8cf8a787cc6bcc309cce8a5efb83ce200570f5a42c54a. Evaluation: test split, 454 sentences, 10,109 tokens, sha256 36cb1f6f3b09cab3141c6db7e924ef85a556bf30939dcdbb4df203f7c16e1ee3. The runner checks both hashes.

## Evaluation cohort

Rule fixed now: the full test split, all 454 sentences, every arm and seed evaluated on the same sentences. The development slice (dev split, 451 sentences, seeds 0 to 2) was used before the seal for the baseline and the discriminating-power check and is not reused for the endpoint. Initial-set seeds 100, 101, 102, 103 and 104 (5 seeds, the smallest number that clears the precision floor; see Analysis plan).

## Methods

src/altag.py, run by scripts/run_eval.py. Per seed: a random initial set of whole sentences reaching at least 1,000 tokens, shared by all arms; 8 rounds that each add whole sentences until at least 500 new tokens are added; the CRF (lbfgs, c1 0.25, c2 0.3, 100 iterations, all possible transitions) is retrained from scratch after each round and evaluated on the test split. Arms:
- al: lowest mean marginal probability of the predicted tag first (the paper's method).
- random: uniformly shuffled unlabelled sentences.
- short: shuffled sentences of at most 15 tokens first, then the rest shuffled (the pool holds 11,499 tokens in short sentences, more than the 4,000 the arm needs).
- novelty: highest share of lowercase word forms unseen in the current training set first (secondary only).

## Control

Random sampling with the same initial set, same token budget and same CRF settings is the paper's control. The al arm is the strongest equally informed comparison for the short arm: it sees the same pool and budget plus the model's marginals.

## Primary endpoint

Share of the gap S = (F1_short minus F1_random) / (F1_al minus F1_random), with F1 the corpus weighted F1 (per-tag F1 weighted by test support, sklearn average="weighted") after round 8 (about 5,000 tokens), each difference first averaged over the 5 paired seeds. Numerical target for "length explains most": S at least 0.5. Bands: S at least 0.5 most; above 0.2 and below 0.5 part; 0.2 or less little; short minus random inside the tie margin none.

## Analysis plan

- Independent unit: the initial-set seed (n = 5). Arms within a seed share the initial set and the test sentences, so differences are paired by seed; test sentences are not treated as independent units.
- Method: paired differences per seed; mean and 95% t interval (t at 4 df = 2.776). scripts/analyze.py implements it.
- Discriminating power (dev, results/dev/discriminating-power.json): AL minus random on dev was 0.030 corpus weighted F1 with paired SD 0.0028 (3 of 3 seeds positive), so the design resolves the paper's ordering. The largest paired SD among dev arm pairs was 0.0041. With n = 5 the 95% half width is 2.776 by 0.0041 / sqrt(5) = 0.0051, under the 0.006 precision floor; n = 4 gives 3.182 by 0.0041 / 2 = 0.0065, over it. Minimum detectable short minus random difference at alpha 0.05 and power 0.8: about 0.0068 F1, about 0.23 of a 0.030 gap. Approximate half width on S: 0.17.
- Discordant-pair floor: at least 4 of 5 seeds must agree in sign with the mean short minus random difference for a directional claim.
- Equivalence margin for a tie: the whole 95% interval of short minus random inside plus or minus 0.006 F1.
- Inconclusive: AL minus random interval includes 0 on test (S undefined), or the short minus random half width exceeds 0.006.
- Seeds fixed above; the random and short arms draw their order from random.Random(seed by 1000 plus 7).

## Secondary measures

- AL minus random on sentence-mean F1 (the quantity in the authors' released results) and on corpus weighted F1, at round 8.
- Novelty minus random (already seen on dev, so descriptive only).
- Token accuracy per arm and F1 at every round (learning curves).

Mechanism check: mean length of added sentences over rounds 0 to 7. The mechanism reading holds only if AL's mean is below random's in 5 of 5 seeds and the short arm's mean is within 3 tokens of AL's. If the short arm's mean is more than 3 tokens away from AL's, S is reported but the length explanation is labelled untested.

## Costs

CPU only, one core in practice. Dev run: 147.3 seconds for 9 trajectories. Estimated sealed run: 20 trajectories, about 5 minutes (unrun). Disk under 5 MB of results. No paid service.

## Rerun tolerance

A clean rerun with the same seeds, inputs and lockfile must give every round-8 F1 within 0.002 of the first run, and the same band for S. lbfgs on fixed inputs is expected to be deterministic; any larger difference is reported as a reproducibility failure.

## Failure handling

The runner refuses to start if the seal is broken or an input hash differs, and refuses to overwrite results (exclusive file creation). A crashed run keeps its partial trajectories.jsonl and progress.jsonl; the retry goes into a new run directory (results/eval-2) with an AMENDMENT-1.md explaining it. Any change to code, arms, seeds or endpoint after the seal is an amendment, not an edit.

## Validation scope

One treebank (Irish, newswire, legal and literary text), one tagger family (first-order CRF), one budget point (about 5,000 tokens) for the endpoint. A length threshold of 15 tokens is fixed from the dev mean of AL's added sentences, not tuned. The result does not speak to the other 111 treebanks, to larger budgets, to neural taggers, or to real annotator cost per sentence.

## Unrun

- The sealed run: `cd <workspace>/toolkit && python3 -m prt heavy -- ./environment/.venv/bin/python ./scripts/run_eval.py ./results/eval-1`, then `scripts/analyze.py results/eval-1`.
- The paper's 112-treebank sweep and Weibull growth-curve fits (brms in R).
- The GPT-4.1-mini in-context comparison (paid API).
- A literature search for prior length-control studies.
