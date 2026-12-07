import os
import random
import sys

import pytest

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(PKG, "scripts"))
import altag  # noqa: E402
import analyze  # noqa: E402
import run_eval  # noqa: E402

CONLLU = "# sent_id = a\n1\tAn\tan\tDET\t_\t_\t0\t_\t_\t_\n2-3\tx\t_\t_\t_\t_\t_\t_\t_\t_\n2\tfear\tfear\tNOUN\t_\t_\t1\t_\t_\t_\n\n# sent_id = b\n1\t.\t.\tPUNCT\t_\t_\t0\t_\t_\t_\n\n"


def toy_pool():
    rng = random.Random(0)
    return [[(f"w{rng.randint(0, 30)}", rng.choice(["NOUN", "VERB"])) for _ in range(rng.randint(3, 30))] for _ in range(80)]


def test_read_conllu_skips_ranges(tmp_path):
    p = tmp_path / "x.conllu"
    p.write_text(CONLLU)
    assert altag.read_conllu(str(p)) == [[("An", "DET"), ("fear", "NOUN")], [(".", "PUNCT")]]


def test_initial_split_deterministic_and_sized():
    pool = toy_pool()
    a, b = altag.initial_split(pool, 3, 200), altag.initial_split(pool, 3, 200)
    assert a == b and altag.ntok([pool[i] for i in a]) >= 200


def test_short_prefers_short_sentences():
    pool = toy_pool()
    chosen = altag.select("short", None, pool, [], list(range(len(pool))), 50, random.Random(1))
    assert all(len(pool[i]) <= altag.SHORT_MAX_LEN for i in chosen)
    assert altag.ntok([pool[i] for i in chosen]) >= 50


def test_trajectory_shared_start_and_growth():
    pool = toy_pool()
    recs = {m: list(altag.trajectory(m, pool, pool[:10], 0, 2, init_size=100, step=50)) for m in ("al", "random", "short")}
    assert len({recs[m][0]["tokens"] for m in recs}) == 1
    for m in recs:
        assert recs[m][-1]["tokens"] >= recs[m][0]["tokens"] + 100


def test_runner_refuses_without_seal(tmp_path):
    assert "no seal" in run_eval.preflight(pkg=str(tmp_path), data=str(tmp_path))


def test_runner_refuses_overwrite(tmp_path):
    d = tmp_path / "run"
    d.mkdir()
    (d / "trajectories.jsonl").write_text("{}\n")
    with pytest.raises(FileExistsError):
        run_eval.integrity.open_new(str(d / "trajectories.jsonl"))


def test_verdict_bands():
    al = {"mean": 0.03, "ci95": [0.025, 0.035], "half_width": 0.005}
    assert "most" in analyze.verdict({"mean": 0.02, "ci95": [0.016, 0.024], "half_width": 0.004}, al)
    assert "none" in analyze.verdict({"mean": 0.001, "ci95": [-0.003, 0.005], "half_width": 0.004}, al)
    assert "floor" in analyze.verdict({"mean": 0.02, "ci95": [0.0, 0.04], "half_width": 0.02}, al)
