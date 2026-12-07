"""Primary and secondary analysis of a sealed run, as fixed in PROTOCOL.md."""
import json
import math
import os
import statistics as st
import sys

T975 = {4: 2.776, 5: 2.571, 6: 2.447, 7: 2.365, 8: 2.306, 9: 2.262}
TIE_MARGIN = 0.006
FLOOR = 0.006


def paired(rows, a, b, key, rnd):
    by = {(r["method"], r["seed"]): r for r in rows if r["round"] == rnd}
    seeds = sorted({s for m, s in by if m == a} & {s for m, s in by if m == b})
    d = [by[(a, s)][key] - by[(b, s)][key] for s in seeds]
    mean = st.mean(d)
    half = T975[len(d) - 1] * st.stdev(d) / math.sqrt(len(d))
    return {"n": len(d), "diffs": d, "mean": mean, "ci95": [mean - half, mean + half], "half_width": half}


def verdict(short_vs_random, al_vs_random):
    if al_vs_random["ci95"][0] <= 0:
        return "inconclusive: AL does not beat random on test, so a share of the gap is undefined"
    if short_vs_random["half_width"] > FLOOR:
        return "inconclusive: precision floor not met"
    share = short_vs_random["mean"] / al_vs_random["mean"]
    if abs(short_vs_random["mean"]) < TIE_MARGIN and short_vs_random["ci95"][0] > -TIE_MARGIN and short_vs_random["ci95"][1] < TIE_MARGIN:
        return f"length explains none of the gap (tie with random; share {share:.2f})"
    if share >= 0.5:
        return f"length explains most of the gap (share {share:.2f})"
    if share > 0.2:
        return f"length explains part of the gap (share {share:.2f})"
    return f"length explains little of the gap (share {share:.2f})"


def main(run_dir):
    rows = [json.loads(line) for line in open(os.path.join(run_dir, "trajectories.jsonl"))]
    rnd = max(r["round"] for r in rows)
    key = "corpus_weighted_f1"
    out = {
        "primary_short_vs_random": paired(rows, "short", "random", key, rnd),
        "al_vs_random": paired(rows, "al", "random", key, rnd),
        "secondary_sentence_mean_al_vs_random": paired(rows, "al", "random", "sentence_mean_f1", rnd),
        "secondary_novelty_vs_random": paired(rows, "novelty", "random", key, rnd),
        "mechanism_added_mean_len": {m: st.mean(r["added_mean_len"] for r in rows if r["method"] == m and "added_mean_len" in r)
                                     for m in sorted({r["method"] for r in rows})},
    }
    out["mechanism_added_mean_len_by_seed"] = {
        f"{m}:{seed}": st.mean(r["added_mean_len"] for r in rows if r["method"] == m and r["seed"] == seed and "added_mean_len" in r)
        for m in sorted({r["method"] for r in rows}) for seed in sorted({r["seed"] for r in rows})}
    out["verdict"] = verdict(out["primary_short_vs_random"], out["al_vs_random"])
    with open(os.path.join(run_dir, "analysis.json"), "x") as f:
        json.dump(out, f, indent=1)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main(sys.argv[1])
