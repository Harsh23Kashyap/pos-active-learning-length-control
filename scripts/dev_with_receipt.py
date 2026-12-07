"""Run the dev baseline inside a gzip receipt."""
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "..", "..", "toolkit"))
from prt import integrity  # noqa: E402

py = os.path.join(PKG, "environment", ".venv", "bin", "python")
out = os.path.join(PKG, "results", "dev", "baseline.jsonl")
os.makedirs(os.path.dirname(out), exist_ok=True)
cmd = [py, os.path.join(PKG, "scripts", "run_dev.py"), out, "al,random,novelty", "0,1,2", "8"]
r = integrity.run_with_receipt(cmd, os.path.join(PKG, "results", "dev", "baseline.receipt.json.gz"), cwd=PKG, timeout=3000)
print("returncode", r["returncode"], "seconds", r["seconds"])
print(r["stderr"][-2000:])
