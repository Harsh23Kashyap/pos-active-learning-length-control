"""Check an exported seed comparison against the site's data.json. Exit 0 if every value matches, 1 otherwise.

Usage: python3 website/tools/check_export.py <export.json> [data.json]
"""
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ARMS = {"al", "random", "short", "novelty"}


def summarise(runs, seed, arm, last_round):
    curve = sorted((r for r in runs if r["seed"] == seed and r["method"] == arm), key=lambda r: r["round"])
    last = next(r for r in curve if r["round"] == last_round)
    lens = [r["added_mean_len"] for r in curve if "added_mean_len" in r]
    return {"arm": arm, "tokens": last["tokens"], "sentences": last["sentences"], "f1": last["corpus_weighted_f1"], "mean_added_len": sum(lens) / len(lens)}


def check(exp, data):
    problems = []
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("data.json does not match its own data_sha256")
    if exp.get("schema") != 1 or exp.get("kind") != "seed comparison":
        return problems + ["not a seed comparison export"]
    if exp.get("data_sha256") != data["data_sha256"]:
        problems.append("export was made from different data (data_sha256 differs)")
    if exp.get("package_version") != data["package_version"]:
        problems.append("package_version differs")
    known = {c["id"] for c in data["claims"]}
    if not exp.get("claim_ids") or not set(exp["claim_ids"]) <= known:
        problems.append("claim_ids missing or unknown")
    seeds = {r["seed"] for r in data["runs"]}
    a, b = exp.get("a", {}), exp.get("b", {})
    if exp.get("seed") not in seeds or a.get("arm") not in ARMS or b.get("arm") not in ARMS or a.get("arm") == b.get("arm"):
        return problems + ["seed or strategies are not a valid pair from the data"]
    for got in (a, b):
        want = summarise(data["runs"], exp["seed"], got["arm"], exp["round"])
        for k, v in want.items():
            if k == "arm":
                continue
            if not isinstance(got.get(k), (int, float)) or abs(got[k] - v) > 1e-9:
                problems.append(f"{got['arm']}.{k} is {got.get(k)}, data gives {v}")
    if abs(exp.get("difference", float("nan")) - (a.get("f1", 0) - b.get("f1", 0))) > 1e-12:
        problems.append("difference is not a.f1 minus b.f1")
    return problems


def main():
    exp = json.load(open(sys.argv[1]))
    data_path = sys.argv[2] if len(sys.argv) > 2 else next(p for p in (os.path.join(HERE, "..", "dist", "data.json"), os.path.join(HERE, "..", "public", "data.json")) if os.path.exists(p))
    problems = check(exp, json.load(open(data_path)))
    for p in problems:
        print("FAIL", p)
    print("export check", "FAIL" if problems else "PASS")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
