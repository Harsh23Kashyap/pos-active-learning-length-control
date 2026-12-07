# Claims

Each claim below appears in claims.json with its evidence pointers and display values. Labels use the package evidence labels.

| ID | Claim | Label | Evidence |
|---|---|---|---|
| C1 | Inconclusive: random sampling of short sentences beat plain random sampling by 0.0039 corpus weighted F1 (95% CI -0.0030 to 0.0108, 5 paired seeds, 4 of 5 positive), with a half width of 0.0069 against a precision floor of 0.006. | actual local execution | results/eval-1/analysis.json, PROTOCOL.md |
| C2 | The point estimate of the share of the AL gap recovered by short sentences is S = 0.147; at this precision it is not a claim, and the target of 0.5 was not reached. | actual local execution | results/eval-1-validation.json, PROTOCOL.md |
| C3 | Uncertainty sampling beat random sampling by 0.0266 corpus weighted F1 (95% CI 0.0203 to 0.0328), ahead in 5 of 5 seeds, at about 5,000 labelled tokens on all 454 test sentences. | actual local execution | results/eval-1/analysis.json |
| C4 | Mean round-8 corpus weighted F1 over 5 seeds: AL 0.8608, random 0.8343, short 0.8382. | actual local execution | results/eval-1-validation.json |
| C5 | On sentence-mean F1, the quantity in the authors' released results, AL minus random was 0.0349 (95% CI 0.0221 to 0.0477); the released Irish gap at about 5,000 tokens is 0.036. | actual local execution (released value: released-output replay) | results/eval-1/analysis.json, BASELINE_FIDELITY.md |
| C6 | AL added shorter sentences than random in 5 of 5 seeds (13.7 against 23.4 tokens), but the short arm added 9.9-token sentences, 3.8 tokens from AL against a 3-token limit, so the length explanation is untested. | actual local execution | results/eval-1/analysis.json |
| C7 | The novelty arm did worse than random by 0.0107 (95% CI -0.0227 to 0.0014); it was seen on dev before the seal, so it is descriptive only. | actual local execution | results/eval-1/analysis.json |
| C8 | An independent validator passed 23 of 23 checks and rejected 5 of 5 corrupted copies of the results. | separately implemented local validation | results/eval-1-validation.json |
| C9 | A clean rerun matched 180 of 180 result rows with 0 field mismatches and a maximum round-8 F1 difference of 0.0. | clean rerun | results/rerun.json |
| C10 | Scope: one treebank (Irish), one first-order CRF tagger, one budget point, 5 seeds; the paper's other 111 treebanks, the growth-curve fits and the GPT-4.1-mini comparison are unrun. | unrun | PROTOCOL.md |
