# Ideas

## Candidates

1. Length control: random sampling restricted to short sentences (at most 15 tokens), compared with AL and random at equal token budgets. Tests whether the AL gain is a sentence-length effect. Cost: one extra arm, CPU minutes.
2. Vocabulary novelty sampling: pick sentences with the largest share of word types unseen in the current training set, with no model. Tests whether uncertainty is a proxy for unseen words. Already run on the dev slice (exposure ledger): it fell below random by 0.011 corpus weighted F1, so it stays a secondary arm only.
3. Metric sensitivity: report the AL gain under corpus weighted F1 and under the code's sentence-mean F1. Cheap, no new runs; kept as a secondary measure.
4. More initial sets: 5 seeds instead of 3, with a random trajectory per seed, to put an interval on the gap. Folded into the design as the independent unit.

## Novelty check

Not searched (quick depth). Closest paper met in the reading: Settles (2009), "Active learning literature survey", University of Wisconsin technical report, cited by the reproduced paper for the active learning framework. Whether it or later work already tests a length-only control for token-budgeted POS tagging was not checked.

## Chosen hypothesis

Candidate 1. Mechanism: the mean-marginal score ranks short sentences as least confident, so AL spends its token budget on many short sentences; if sentence count and context spread, not uncertainty, drive the gain, then random short sentences should recover much of it.
Outcomes that can be told apart on the test split at about 5,000 tokens, with 5 paired initial-set seeds: share of the AL minus random gap recovered by the short arm at least 0.5 (length explains most), between 0.2 and 0.5 (part), at most 0.2 (little), or a tie with random within plus or minus 0.006 F1 (none). Mechanism check: AL's added sentences are shorter on average than random's, and the short arm's are within 3 tokens of AL's.
