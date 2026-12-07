# validate

Written separately from src/ and scripts/, and imports neither.

- validate_eval.py: recomputes every reported value from the raw run files and rejects corrupted copies. Usage: `python3 validate/validate_eval.py [run_dir] [out_json]`.
- compare_rerun.py: compares a clean rerun with the first run. Usage: `python3 validate/compare_rerun.py <first_run_dir> <rerun_dir> <out_json> <command>`.
