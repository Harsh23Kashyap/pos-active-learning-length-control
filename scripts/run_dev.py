"""Development-slice baseline: AL, random and novelty trajectories evaluated on the UD dev split."""
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(PKG, "src"))
import altag  # noqa: E402

DATA = os.environ.get("UD_IRISH_DIR", os.path.join(PKG, "..", "..", "cache", "datasets", "UD_Irish-IDT-r2.14"))


def main(out_path, methods, seeds, rounds):
    pool = altag.read_conllu(os.path.join(DATA, "ga_idt-ud-train.conllu"))
    dev = altag.read_conllu(os.path.join(DATA, "ga_idt-ud-dev.conllu"))
    with open(out_path, "x") as out:
        for seed in seeds:
            for method in methods:
                t0 = time.time()
                for rec in altag.trajectory(method, pool, dev, seed, rounds):
                    rec["elapsed_s"] = round(time.time() - t0, 2)
                    out.write(json.dumps(rec) + "\n")
                    out.flush()
                    print(json.dumps(rec), flush=True)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2].split(","), [int(s) for s in sys.argv[3].split(",")], int(sys.argv[4]))
