# Short sentences as a control for POS active learning on Irish

A reproduction and one extension of Liu, Jasbi, Grant, Sagae and Prud'hommeaux, "What data should I include in my POS tagging training set?", Findings of EMNLP 2025, on one treebank: UD_Irish-IDT r2.14.

- [Live study and interactive explorer](https://harsh23kashyap.github.io/pos-active-learning-length-control/)
- [GitHub repository](https://github.com/Harsh23Kashyap/pos-active-learning-length-control)

## Question

The paper finds that uncertainty sampling (active learning, AL) picks better training sentences for a part-of-speech tagger than random sampling. On Irish, AL also tends to pick shorter sentences than random does. If random sampling is limited to sentences of at most 15 tokens, how much of AL's gain does it recover?

## Finding

Inconclusive. After 8 rounds (about 5,000 labelled tokens), short-sentence random sampling beat plain random sampling by 0.0039 corpus weighted F1 (95% CI -0.0030 to 0.0108, n = 5 paired seeds, 4 of 5 positive) on all 454 test sentences (10,109 tokens). The interval half width, 0.0069, is over the 0.006 floor fixed before the run, so the sealed rule gives no verdict. The share of the AL gap recovered has a point estimate of S = 0.147; the target of at least 0.5 was not reached.

Control: AL beat random by 0.0266 corpus weighted F1 (95% CI 0.0203 to 0.0328), ahead in 5 of 5 seeds, which agrees with the paper.

## What was reproduced, extended and built

- Reproduced (actual local execution): AL against random with a first-order CRF tagger, rounds of about 500 tokens from a shared start of about 1,000 tokens. On sentence-mean F1, the quantity in the authors' released results, AL minus random was 0.0349 against a released Irish value of 0.036 (released-output replay).
- Extended and measured (actual local execution): a short-sentence random arm and a secondary novelty arm, 5 seeds each, under a protocol sealed before the test run (PROTOCOL.md).
- Application: a static site in website/ that shows each seed's learning curves for any two strategies, a round-8 table, and a JSON export that website/tools/check_export.py recomputes.

## Install and run

From this folder, CPU only, no credentials:

```
cd environment && uv sync && cd ..
environment/.venv/bin/python -m pytest -q tests
environment/.venv/bin/python scripts/run_eval.py results/eval-new
environment/.venv/bin/python scripts/analyze.py results/eval-new
python3 validate/validate_eval.py results/eval-1 "$(mktemp -d)/validation.json"
```

The data files (UD_Irish-IDT r2.14 train, dev and test conllu) are not included. environment/README.md gives the download source and FEASIBILITY.md the sha256 values; set UD_IRISH_DIR to their folder. The full run took 293.7 s on one laptop.

Site:

```
cd website && npm ci && npm run build && npm run check
npm run preview
```

## Evidence labels

Every claim in CLAIMS.md and claims.json carries one label: actual local execution, separately implemented local validation, clean rerun, released-output replay or unrun. An independent validator passed 23 of 23 checks and rejected 5 of 5 corrupted copies; a clean rerun matched 180 of 180 rows.

## Limits

One treebank, one tagger family, one budget point, 5 seeds. The short arm's sentences averaged 9.9 tokens against 13.7 for AL, 3.8 tokens apart against a 3-token limit, so the length explanation is untested. The paper's other 111 treebanks, its growth-curve fits and its GPT-4.1-mini comparison were not run.

## Licenses and credits

Our code is MIT (LICENSE). Data: UD_Irish-IDT, CC BY-SA 3.0. See DATA_AND_LICENSES.md and THIRD_PARTY_NOTICES.md. The authors' repository has no license, so none of its code is included; the method was reimplemented from the paper.

This independent study has no affiliation with or endorsement from the paper’s authors or their institutions.

## Running the scripts from this repository

The scripts import one helper module, prt.integrity (file hashes and run receipts), which is included in vendor/prt/. Run them from the repository root with PYTHONPATH=vendor, for example `PYTHONPATH=vendor python3 -B scripts/<script>.py`. Where a command above sets PYTHONPATH=../../toolkit, use PYTHONPATH=vendor instead.
