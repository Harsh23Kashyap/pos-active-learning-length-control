"""Compare a clean rerun with the sealed run by the PROTOCOL.md rerun rule.

Rule: every round-8 F1 within 0.002 of the first run, and the same band for S.
Also reports exact equality of every metric field at every round; elapsed_s is excluded.
Imports nothing from src/ or scripts/; S and the band are recomputed by validate_eval.check_run.

Usage: python3 validate/compare_rerun.py <first_run_dir> <rerun_dir> <out_json> <command>
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import validate_eval as v  # noqa: E402

FIELDS = ["tokens", "sentences", "corpus_weighted_f1", "sentence_mean_f1", "accuracy", "added_mean_len", "added_novel_rate"]
TOL_F1 = 0.002


def s_and_band(rows):
    sr = v.paired(rows, "short", "random", "corpus_weighted_f1")
    ar = v.paired(rows, "al", "random", "corpus_weighted_f1")
    s = sr["mean"] / ar["mean"]
    return s, v.band(s), v.verdict(sr, ar)


def main(first, rerun, out_path, command):
    a = v.load_jsonl(os.path.join(first, "trajectories.jsonl"))
    b = v.load_jsonl(os.path.join(rerun, "trajectories.jsonl"))
    key = lambda r: (r["seed"], r["method"], r["round"])
    ka, kb = {key(r): r for r in a}, {key(r): r for r in b}
    diffs = []
    if set(ka) != set(kb):
        diffs.append({"field": "row keys", "missing_in_rerun": len(set(ka) - set(kb)), "extra_in_rerun": len(set(kb) - set(ka))})
    exact_mismatch, max_r8 = 0, 0.0
    for k in sorted(set(ka) & set(kb)):
        for f in FIELDS:
            if ka[k].get(f) != kb[k].get(f):
                exact_mismatch += 1
        if k[2] == v.ROUNDS:
            for f in ("corpus_weighted_f1", "sentence_mean_f1"):
                d = abs(ka[k][f] - kb[k][f])
                max_r8 = max(max_r8, d)
                if d > TOL_F1:
                    diffs.append({"field": f, "key": list(k), "first": ka[k][f], "rerun": kb[k][f], "abs_diff": d})
    sa, sb = s_and_band(a), s_and_band(b)
    if sa[1] != sb[1]:
        diffs.append({"field": "S band", "first": sa[1], "rerun": sb[1]})
    rec = {"label": "clean rerun",
           "environment": "same locked environment (environment/.venv from environment/uv.lock, no rebuild); python -B -s, "
                          "PYTHONDONTWRITEBYTECODE=1, PYTHONNOUSERSITE=1, UV_NO_CACHE=1, PIP_NO_CACHE_DIR=1; new run directory",
           "commands": [command],
           "first_run": os.path.relpath(first, v.PKG), "rerun": os.path.relpath(rerun, v.PKG),
           "rows_compared": f"{len(set(ka) & set(kb))} of {len(ka)}",
           "compared": [f"trajectories.jsonl[*].{f}" for f in FIELDS] + ["S", "S band", "verdict"],
           "excluded_fields": ["elapsed_s", "progress.jsonl t (wall clock)"],
           "tolerances": {"round-8 corpus_weighted_f1 and sentence_mean_f1": TOL_F1, "S band": "exact", "other fields": "reported, not gating"},
           "exact_field_mismatches_all_rounds": exact_mismatch,
           "max_abs_round8_f1_diff": max_r8,
           "S": {"first": sa[0], "rerun": sb[0]}, "band": {"first": sa[1], "rerun": sb[1]},
           "verdict": {"first": sa[2], "rerun": sb[2]},
           "matched": not diffs, "differences": diffs}
    with open(out_path, "x", encoding="utf-8") as f:
        json.dump(rec, f, indent=1)
    print("matched", rec["matched"], "exact mismatches", exact_mismatch, "max r8 diff", max_r8, "S", sa[0], sb[0])
    return 0


if __name__ == "__main__":
    sys.exit(main(os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2]), sys.argv[3], sys.argv[4]))
