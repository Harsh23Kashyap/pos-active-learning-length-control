"""Sealed evaluation run on the UD test split. Refuses to start if the seal is broken or results already exist."""
import json
import os
import sys
import time

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(PKG, "..", "..", "toolkit"))
import altag  # noqa: E402
from prt import integrity  # noqa: E402

DATA = os.environ.get("UD_IRISH_DIR", os.path.join(PKG, "..", "..", "cache", "datasets", "UD_Irish-IDT-r2.14"))
SHA256 = {
    "ga_idt-ud-train.conllu": "d1977d4e06adb87126a8cf8a787cc6bcc309cce8a5efb83ce200570f5a42c54a",
    "ga_idt-ud-test.conllu": "36cb1f6f3b09cab3141c6db7e924ef85a556bf30939dcdbb4df203f7c16e1ee3",
}
METHODS = ["al", "random", "short", "novelty"]
SEEDS = [100, 101, 102, 103, 104]
ROUNDS = 8


def preflight(pkg=PKG, data=DATA):
    problems = integrity.check_seal(pkg) if os.path.exists(os.path.join(pkg, "results", "freeze.json")) else ["no seal"]
    for name, digest in SHA256.items():
        path = os.path.join(data, name)
        if not os.path.exists(path) or integrity.sha256_file(path) != digest:
            problems.append(f"input mismatch: {name}")
    return problems


def main(run_dir):
    problems = preflight()
    if problems:
        sys.exit("refusing to run: " + "; ".join(problems))
    pool = altag.read_conllu(os.path.join(DATA, "ga_idt-ud-train.conllu"))
    test = altag.read_conllu(os.path.join(DATA, "ga_idt-ud-test.conllu"))
    out_path = os.path.join(run_dir, "trajectories.jsonl")
    with integrity.open_new(out_path) as out:
        for seed in SEEDS:
            for method in METHODS:
                t0 = time.time()
                for rec in altag.trajectory(method, pool, test, seed, ROUNDS):
                    rec["elapsed_s"] = round(time.time() - t0, 2)
                    out.write(json.dumps(rec) + "\n")
                    out.flush()
                    integrity.append_progress(os.path.join(run_dir, "progress.jsonl"),
                                              {"seed": seed, "method": method, "round": rec["round"], "t": time.time()})


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(PKG, "results", "eval-1"))
