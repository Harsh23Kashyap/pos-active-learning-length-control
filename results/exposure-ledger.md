# Exposure ledger

Every look at data before the seal.

| Date | Data | Arms | Seeds | What was seen | Why |
|---|---|---|---|---|---|
| 2026-12-02 | UD_Irish-IDT r2.14 dev split (451 sentences) | al, random, novelty | 0, 1, 2 | F1 per round, added sentence length, added novel-word rate (results/dev/baseline.jsonl) | Baseline fidelity and discriminating-power check |
| 2026-12-02 | UD_Irish-IDT r2.14 train split | none (counts only) | none | 1,154 of 4,005 sentences have at most 15 tokens (11,499 tokens); median length 22 | Check the short arm cannot run out of sentences |

Not seen before the seal: the test split (454 sentences), the short arm on any split, seeds 100 to 104.
The novelty arm's dev result (0.011 below random on corpus weighted F1) was seen, so on test it is a secondary measure, not a confirmatory one.
