# Baseline fidelity

Written 2026-12-02 before the baseline ran. The Verdict section is filled after the run.

## Reported

- Paper, Section 4.3 and Figure 1 (UD_Irish-IDT, UD v2.14, CRF tagger, full test set of 454 sentences): uncertainty sampling (AL) rises faster than random sampling; AL F1 is about 0.71 at 1,000 tokens and about 0.85 at 4,500 tokens.
- Released outputs in the authors' repository (results file, rows for UD_Irish-IDT, Seed "average"), released-output replay, not a run: AL 0.8007 at 2,020 tokens vs random 0.7633 at 2,008; AL 0.8610 at 5,061 vs random 0.8246 at 4,993. Gap at about 5,000 tokens: 0.036.
- The released F1 is the mean over test sentences of per-sentence weighted F1 (read in the authors' script), not the corpus weighted F1 the paper text describes.

## Ours

- Fresh reimplementation in src/altag.py of the described loop: about 1,000 random initial tokens, then about 500 tokens per round, whole sentences, AL ranks by the mean marginal of the predicted tag (lowest first). Same CRF settings (lbfgs, c1 0.25, c2 0.3, 100 iterations, all transitions). Features follow the paper's described family (word, lowercase, length, prefixes and suffixes of 2 to 4 characters, digit, punctuation and title flags, neighbours at offsets -2 to +2, BOS and EOS); they are not a copy of the authors' code, so small F1 differences are expected.
- Development slice only: the evaluation set is the UD dev split (451 sentences, 10,000 tokens), not the test split, which stays unseen until the sealed run. The paper reports test numbers, so dev and test levels can differ.
- Budget: 8 rounds, about 1,000 to about 5,000 tokens. Seeds: 3 initial sets (seeds 0, 1, 2); the paper used 3 initial sets and one random trajectory each.
- Both metrics are recorded: sentence-mean F1 (the released quantity) and corpus weighted F1 (the text's quantity), plus token accuracy.

## Tolerance

Stated before running:
1. Ordering: mean over 3 seeds of AL minus random sentence-mean F1 at the last round (about 5,000 tokens) is above 0, and AL is above random in at least 2 of 3 seeds.
2. Level: mean AL sentence-mean F1 at about 5,000 tokens on dev is within 0.04 of the released test value 0.861 (0.821 to 0.901). Wider than a same-split tolerance because dev is not test.
3. Gap size: mean AL minus random gap at about 5,000 tokens is between 0.010 and 0.070 (released gap 0.036).
Meeting 1 and 2 counts as a faithful baseline; 3 is reported but does not decide.

## Verdict

Run 2026-12-02, actual local execution on the dev split (results/dev/baseline.jsonl, receipt results/dev/baseline.receipt.json.gz, 147.3 seconds).

| Round (about tokens) | AL sentence-mean F1, seeds 0 / 1 / 2 | Random sentence-mean F1 | AL corpus weighted F1 | Random corpus weighted F1 |
|---|---|---|---|---|
| 0 (1,015 to 1,025) | 0.715 / 0.728 / 0.726 | same initial set | 0.730 / 0.742 / 0.736 | same |
| 2 (2,024 to 2,059) | 0.812 / 0.811 / 0.822 | 0.769 / 0.770 / 0.778 | 0.813 / 0.815 / 0.826 | 0.784 / 0.790 / 0.792 |
| 8 (5,086 to 5,177) | 0.872 / 0.870 / 0.872 | 0.833 / 0.833 / 0.830 | 0.874 / 0.872 / 0.874 | 0.844 / 0.844 / 0.842 |

1. Ordering: met. AL minus random sentence-mean F1 at round 8 is 0.038, 0.037 and 0.043 (mean 0.039); AL is above random in 3 of 3 seeds.
2. Level: met. Mean AL sentence-mean F1 at about 5,100 tokens is 0.871, within 0.04 of the released 0.861 (difference 0.010, dev split against released test).
3. Gap size: 0.039 against the released 0.036, inside 0.010 to 0.070.

Verdict: within tolerance; the reimplementation is a faithful baseline for the ordering on the dev split. On corpus weighted F1 the gap is smaller, 0.030 (3 of 3 seeds positive). The round 0 value (0.715 to 0.728) is close to the paper's 0.71 at 1,000 tokens. The novelty arm in the same run is reported in the exposure ledger.
