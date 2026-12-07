# Feasibility

Checked 2026-12-02 on this laptop (Apple silicon, macOS, CPU only).

## Tools

- uv 0.11.31; CPython 3.12.13 managed by uv (the system Python is 3.14, which the pins below were not tested on).
- Locked in environment/uv.lock (16 packages): sklearn-crfsuite 0.5.0, python-crfsuite 0.9.12, scikit-learn 1.5.2, numpy 2.1.3, scipy 1.14.1, pytest 8.3.3. sklearn-crfsuite 0.5.2 does not exist on PyPI, so 0.5.0 is pinned.

## Install commands used

```
cd environment
UV_CACHE_DIR=<repo>/cache/uv uv lock
UV_CACHE_DIR=<repo>/cache/uv uv sync
```

## Inputs

UD_Irish-IDT tag r2.14, from raw.githubusercontent.com/UniversalDependencies/UD_Irish-IDT/r2.14/, stored in cache/datasets/UD_Irish-IDT-r2.14/ (shared cache, not in the package):

| File | Sentences | Tokens | sha256 |
|---|---|---|---|
| ga_idt-ud-train.conllu | 4,005 | 95,881 | d1977d4e06adb87126a8cf8a787cc6bcc309cce8a5efb83ce200570f5a42c54a |
| ga_idt-ud-dev.conllu | 451 | 10,000 | 30a6e007a66860d06e44e7a21c3b966da546ebee44ff53c170acf336edd72046 |
| ga_idt-ud-test.conllu | 454 | 10,109 | 36cb1f6f3b09cab3141c6db7e924ef85a556bf30939dcdbb4df203f7c16e1ee3 |
| LICENSE.txt | | | a19ba97bb01a49d8b420f20da4e22caf73c499b4c07cf5db4a65e8a6323ebbc5 |

Train and test counts match the treebank's stats.xml figures recorded in SELECTION.md.

## Preflight

- Unit tests: 7 of 7 passed (environment/.venv/bin/python -m pytest -q tests), actual local execution.
- Dev baseline: 3 seeds by 3 arms by 9 evaluation points, returncode 0, 147.3 seconds wall time through prt heavy (receipt results/dev/baseline.receipt.json.gz). The slowest trajectory (AL) took 26.9 seconds.
- Estimated sealed run: 5 seeds by 4 arms, about 5 by (27 + 10 + 10 + 11) seconds, near 5 minutes; this estimate is unrun.
