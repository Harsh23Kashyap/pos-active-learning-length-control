# Environment

Fresh machine setup, CPU only, no credentials needed.

1. Install uv (0.11.31 was used).
2. `cd environment && uv sync` creates `.venv` with Python 3.12 and the versions in `uv.lock`.
3. Download UD_Irish-IDT r2.14 train, dev and test conllu files from `https://raw.githubusercontent.com/UniversalDependencies/UD_Irish-IDT/r2.14/` into a folder and point `UD_IRISH_DIR` at it (default: `../../cache/datasets/UD_Irish-IDT-r2.14` relative to the package). Check the sha256 values listed in FEASIBILITY.md; `scripts/run_eval.py` refuses to run on a mismatch.
4. Tests: `environment/.venv/bin/python -m pytest -q tests` from the package root.
5. Sealed run (only after the seal exists): `environment/.venv/bin/python scripts/run_eval.py results/eval-1`, then `environment/.venv/bin/python scripts/analyze.py results/eval-1`.

Data license: CC BY-SA 3.0 (UD_Irish-IDT). Python packages: sklearn-crfsuite MIT, python-crfsuite MIT, scikit-learn BSD-3-Clause.
