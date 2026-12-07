"""Run the sealed evaluation (scripts/run_eval.py) inside one gzip receipt. Not sealed; it only wraps the sealed runner."""
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "..", "..", "toolkit"))
from prt import integrity  # noqa: E402

run_dir = sys.argv[1] if len(sys.argv) > 1 else os.path.join(PKG, "results", "eval-1")
py = os.path.join(PKG, "environment", ".venv", "bin", "python")
data = os.path.join(PKG, "..", "..", "cache", "datasets", "UD_Irish-IDT-r2.14")
inputs = [os.path.join(data, n) for n in ("ga_idt-ud-train.conllu", "ga_idt-ud-test.conllu")]
cmd = [py, os.path.join(PKG, "scripts", "run_eval.py"), run_dir]
r = integrity.run_with_receipt(cmd, os.path.join(run_dir, "run.receipt.json.gz"), cwd=PKG, timeout=7200, inputs=inputs)
print("returncode", r["returncode"], "seconds", r["seconds"], "timed_out", r["timed_out"])
print(r["stderr"][-2000:])
sys.exit(0 if r["returncode"] == 0 else 1)
