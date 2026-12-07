# scripts

- run_eval.py: the sealed test run (5 seeds, 4 arms, 8 rounds). Argument: output folder.
- analyze.py: paired differences, intervals, S and the verdict from a run folder.
- run_dev.py, dev_with_receipt.py: dev-split runs used before the seal; not sealed.
- eval_with_receipt.py: wraps run_eval.py and writes a gzip receipt; not sealed.
