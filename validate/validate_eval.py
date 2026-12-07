"""Independent validator for the sealed run in results/eval-1.

Written from PROTOCOL.md and the raw run outputs only; it imports nothing from src/ or scripts/.
Recomputes the primary endpoint S, every reported paired difference and interval, the
verdict, the mechanism lengths and the data counts, then plants four corruptions and
checks that each one is rejected.

Usage: python3 validate/validate_eval.py [run_dir] [out_json]
"""
import copy
import gzip
import hashlib
import json
import math
import os
import random
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(PKG, "..", "..", "cache", "datasets", "UD_Irish-IDT-r2.14")
# From PROTOCOL.md, Data, Evaluation cohort and Analysis plan.
SHA = {"ga_idt-ud-train.conllu": "d1977d4e06adb87126a8cf8a787cc6bcc309cce8a5efb83ce200570f5a42c54a",
       "ga_idt-ud-test.conllu": "36cb1f6f3b09cab3141c6db7e924ef85a556bf30939dcdbb4df203f7c16e1ee3"}
COUNTS = {"train_sentences": 4005, "train_tokens": 95881, "test_sentences": 454, "test_tokens": 10109,
          "short_pool_tokens": 11499}
METHODS = ["al", "random", "short", "novelty"]
SEEDS = [100, 101, 102, 103, 104]
ROUNDS = 8
T4 = 2.776
FLOOR = 0.006
TOL = 1e-9


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def conllu_lengths(path):
    lengths, n = [], 0
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.rstrip("\n")
            if not line:
                if n:
                    lengths.append(n)
                n = 0
            elif not line.startswith("#"):
                tid = line.split("\t", 1)[0]
                if "-" not in tid and "." not in tid:
                    n += 1
    if n:
        lengths.append(n)
    return lengths


def paired(rows, a, b, field):
    by = {(r["method"], r["seed"]): r for r in rows if r["round"] == ROUNDS}
    diffs = [by[(a, s)][field] - by[(b, s)][field] for s in SEEDS]
    n = len(diffs)
    mean = sum(diffs) / n
    sd = math.sqrt(sum((d - mean) ** 2 for d in diffs) / (n - 1))
    hw = T4 * sd / math.sqrt(n)
    return {"n": n, "diffs": diffs, "mean": mean, "ci95": [mean - hw, mean + hw], "half_width": hw}


def band(s):
    if s >= 0.5:
        return "most"
    if s > 0.2:
        return "part"
    return "little"


def verdict(short_rand, al_rand):
    if al_rand["ci95"][0] <= 0 <= al_rand["ci95"][1]:
        return "inconclusive: AL minus random interval includes 0"
    if short_rand["half_width"] > FLOOR:
        return "inconclusive: precision floor not met"
    if -FLOOR <= short_rand["ci95"][0] and short_rand["ci95"][1] <= FLOOR:
        return "none"
    return band(short_rand["mean"] / al_rand["mean"])


def close(a, b):
    if isinstance(a, list):
        return isinstance(b, list) and len(a) == len(b) and all(close(x, y) for x, y in zip(a, b))
    return abs(a - b) <= TOL


def check_run(rows, progress, analysis):
    """Return (checks, recomputed). Every check is a dict with name, ok, detail."""
    checks = []

    def add(name, ok, detail=""):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    expected_keys = [(s, m, r) for s in SEEDS for m in METHODS for r in range(ROUNDS + 1)]
    keys = [(r.get("seed"), r.get("method"), r.get("round")) for r in rows]
    add("row count 5 seeds x 4 arms x 9 rounds = 180", len(rows) == 180, f"{len(rows)} rows")
    add("rows cover each (seed, arm, round) exactly once", sorted(keys, key=str) == sorted(expected_keys, key=str),
        f"{len(set(keys))} distinct keys")
    add("row order matches the runner loop (seed, then arm, then round)", keys == expected_keys)
    pkeys = [(p.get("seed"), p.get("method"), p.get("round")) for p in progress]
    add("progress.jsonl rows match trajectory rows one to one", pkeys == keys, f"{len(progress)} progress rows")

    ok_range = all(0 <= r[f] <= 1 for r in rows for f in ("corpus_weighted_f1", "sentence_mean_f1", "accuracy"))
    add("F1 and accuracy values inside [0, 1]", ok_range)

    by = {(r["seed"], r["method"], r["round"]): r for r in rows}
    shared, budget, growth = True, True, True
    for s in SEEDS:
        r0 = [(by[(s, m, 0)]["tokens"], by[(s, m, 0)]["sentences"]) for m in METHODS if (s, m, 0) in by]
        shared &= len(set(r0)) == 1
        for m in METHODS:
            if (s, m, 0) not in by:
                budget = False
                continue
            budget &= by[(s, m, 0)]["tokens"] >= 1000
            for k in range(1, ROUNDS + 1):
                prev, cur = by.get((s, m, k - 1)), by.get((s, m, k))
                if not prev or not cur:
                    growth = False
                    continue
                growth &= cur["tokens"] - prev["tokens"] >= 500 and cur["sentences"] > prev["sentences"]
    add("round 0 initial set identical across the 4 arms within each seed", shared)
    add("initial set at least 1,000 tokens", budget)
    add("each round adds at least 500 tokens and at least one sentence", growth)

    rec = {"primary_short_vs_random": paired(rows, "short", "random", "corpus_weighted_f1"),
           "al_vs_random": paired(rows, "al", "random", "corpus_weighted_f1"),
           "secondary_sentence_mean_al_vs_random": paired(rows, "al", "random", "sentence_mean_f1"),
           "secondary_novelty_vs_random": paired(rows, "novelty", "random", "corpus_weighted_f1")}
    for name, val in rec.items():
        rep = analysis.get(name, {})
        ok = all(close(val[k], rep.get(k, float("nan"))) for k in ("diffs", "mean", "ci95", "half_width"))
        add(f"{name} matches analysis.json", ok and rep.get("n") == val["n"], f"mean {val['mean']:.6f}")

    by_seed = {}
    for m in METHODS:
        for s in SEEDS:
            lens = [by[(s, m, k)]["added_mean_len"] for k in range(ROUNDS)]
            by_seed[f"{m}:{s}"] = sum(lens) / len(lens)
    mech = {m: sum(by_seed[f"{m}:{s}"] for s in SEEDS) / len(SEEDS) for m in METHODS}
    rep_seed = analysis.get("mechanism_added_mean_len_by_seed", {})
    add("mechanism lengths by seed match analysis.json (mean of rounds 0 to 7)",
        all(k in rep_seed and close(v, rep_seed[k]) for k, v in by_seed.items()))
    add("mechanism lengths by arm match analysis.json",
        all(close(v, analysis.get("mechanism_added_mean_len", {}).get(m, float("nan"))) for m, v in mech.items()))
    al_below = sum(by_seed[f"al:{s}"] < by_seed[f"random:{s}"] for s in SEEDS)
    gap_short_al = abs(mech["short"] - mech["al"])

    pr = rec["primary_short_vs_random"]
    s_val = pr["mean"] / rec["al_vs_random"]["mean"]
    v = verdict(pr, rec["al_vs_random"])
    add("verdict recomputed from the sealed rule matches analysis.json", v == analysis.get("verdict"), v)
    sign = sum((d > 0) == (pr["mean"] > 0) for d in pr["diffs"])

    recomputed = {"primary_endpoint": s_val, "primary_endpoint_name": "S = mean(short - random) / mean(al - random), corpus weighted F1, round 8",
                  "short_minus_random_mean": pr["mean"], "short_minus_random_ci95": pr["ci95"],
                  "short_minus_random_half_width": pr["half_width"], "al_minus_random_mean": rec["al_vs_random"]["mean"],
                  "al_minus_random_ci95": rec["al_vs_random"]["ci95"], "seeds_agreeing_with_mean_sign": f"{sign} of 5",
                  "verdict": v, "mechanism_al_below_random_seeds": f"{al_below} of 5",
                  "mechanism_short_minus_al_tokens": gap_short_al,
                  "mechanism_reading": "holds" if al_below == 5 and gap_short_al <= 3 else "untested",
                  "round8_mean_corpus_weighted_f1": {m: sum(by[(s, m, ROUNDS)]["corpus_weighted_f1"] for s in SEEDS) / 5 for m in METHODS}}
    return checks, recomputed


def load_jsonl(path):
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def main(run_dir, out_path):
    run_dir = os.path.abspath(run_dir)
    traj_p, prog_p = os.path.join(run_dir, "trajectories.jsonl"), os.path.join(run_dir, "progress.jsonl")
    ana_p, rcpt_p = os.path.join(run_dir, "analysis.json"), os.path.join(run_dir, "run.receipt.json.gz")
    rows, progress = load_jsonl(traj_p), load_jsonl(prog_p)
    with open(ana_p, encoding="utf-8") as f:
        analysis = json.load(f)

    checks, recomputed = check_run(rows, progress, analysis)

    data_checks = []
    for name, digest in SHA.items():
        got = sha256(os.path.join(DATA, name))
        data_checks.append({"name": f"sha256 of {name} equals PROTOCOL.md", "ok": got == digest, "detail": got})
    train, test = conllu_lengths(os.path.join(DATA, "ga_idt-ud-train.conllu")), conllu_lengths(os.path.join(DATA, "ga_idt-ud-test.conllu"))
    got_counts = {"train_sentences": len(train), "train_tokens": sum(train), "test_sentences": len(test),
                  "test_tokens": sum(test), "short_pool_tokens": sum(n for n in train if n <= 15)}
    for k, want in COUNTS.items():
        data_checks.append({"name": f"{k} equals {want}", "ok": got_counts[k] == want, "detail": str(got_counts[k])})
    with gzip.open(rcpt_p, "rt", encoding="utf-8") as f:
        rcpt = json.load(f)
    ins = str(rcpt.get("input_sha256", ""))
    data_checks.append({"name": "run receipt: exit 0, not timed out, both input hashes recorded",
                        "ok": rcpt.get("returncode") == 0 and not rcpt.get("timed_out") and all(d in ins for d in SHA.values()),
                        "detail": f"{rcpt.get('seconds')} s"})
    checks = data_checks + checks

    # Planted corruptions, each applied to an in-memory copy; a corruption is rejected when any run check fails.
    rng = random.Random(0)
    corrupt = []

    def reorder(r):
        r = copy.deepcopy(r)
        i, j = 5, 50
        r[i], r[j] = r[j], r[i]
        return r

    def score_change(r):
        r = copy.deepcopy(r)
        for x in r:
            if x["method"] == "short" and x["seed"] == 102 and x["round"] == ROUNDS:
                x["corpus_weighted_f1"] += 0.004
        return r

    def membership(r):
        r = copy.deepcopy(r)
        return [x for x in r if not (x["seed"] == 104 and x["method"] == "random" and x["round"] == ROUNDS)] + \
            [dict(next(x for x in r if x["seed"] == 103 and x["method"] == "random" and x["round"] == ROUNDS), seed=104)]

    def label_flip(r):
        r = copy.deepcopy(r)
        for x in r:
            if x["seed"] == 100 and x["round"] == ROUNDS and x["method"] in ("al", "random"):
                x["method"] = "random" if x["method"] == "al" else "al"
        return r

    def shuffle(r):
        r = copy.deepcopy(r)
        rng.shuffle(r)
        return r

    for name, fn in [("reorder: swap two rows", reorder), ("reorder: shuffle all rows", shuffle),
                     ("score change: +0.004 on one round-8 short F1", score_change),
                     ("membership change: replace seed 104 random round 8 with a seed 103 row", membership),
                     ("label flip: swap al and random labels for seed 100 round 8", label_flip)]:
        bad, _ = check_run(fn(rows), progress, analysis)
        failed = [c["name"] for c in bad if not c["ok"]]
        corrupt.append({"name": name, "rejected": bool(failed), "failed_checks": failed})

    rel = lambda p: os.path.relpath(p, PKG)
    out = {"validator": rel(os.path.abspath(__file__)),
           "inputs": {rel(p): sha256(p) for p in (traj_p, prog_p, ana_p, rcpt_p, os.path.join(PKG, "PROTOCOL.md"))},
           "passed": all(c["ok"] for c in checks) and all(t["rejected"] for t in corrupt),
           "checks": checks, "corruption_tests": corrupt, "recomputed": recomputed}
    with open(out_path, "x", encoding="utf-8") as f:
        json.dump(out, f, indent=1)
    print("passed", out["passed"], "checks", sum(c["ok"] for c in checks), "of", len(checks),
          "corruptions rejected", sum(t["rejected"] for t in corrupt), "of", len(corrupt))
    return 0 if out["passed"] else 1


if __name__ == "__main__":
    run = sys.argv[1] if len(sys.argv) > 1 else os.path.join(PKG, "results", "eval-1")
    out = sys.argv[2] if len(sys.argv) > 2 else os.path.join(PKG, "results", "eval-1-validation.json")
    sys.exit(main(run, out))
