import json, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT))
import numpy as np
import build, collector, model


def battle(result="victory", **kw):
    t = lambda tags, names: [{"tag": a, "name": "x", "brawler": {"id": 7, "name": n}} for a, n in zip(tags, names)]
    return {"battleTime": "20261227T010203.000Z", "event": {"id": 9, "mode": "gemGrab", "map": "M"},
            "battle": {"type": "soloRanked", "result": result,
                       "teams": [t(["#C", "#D", "#E"], ["Z", "Y", "X"]), t(["#A", "#B", "#F"], ["P", "Q", "R"])], **kw}}


def test_same_battle_from_both_sides_is_one_row(tmp_path):
    db = collector.connect(tmp_path / "x.db")
    assert collector.store(db, [battle("victory")], "#C") == 1
    assert collector.store(db, [battle("defeat")], "#A") == 0
    assert db.execute("SELECT count(*) FROM brawlers").fetchone()[0] == 6
    assert db.execute("SELECT * FROM maps").fetchall() == [("M", 9)]
    a, win = db.execute("SELECT a,a_win FROM battles").fetchone()
    assert json.loads(a) == ["P", "Q", "R"] and win == 0  # A팀(#A)이 졌다


def test_skips_unusable():
    assert collector.parse(battle("draw"), "#C") is None
    assert collector.parse(battle(type="friendly"), "#C") is None
    assert collector.parse(battle(teams=[]), "#C") is None
    assert collector.parse(battle(), "#ZZZ") is None


def test_small_samples_are_pulled_to_average():
    assert build.shrink(3, 3, .5, 100) < .52 < build.shrink(600, 1000, .5, 100)


def test_tier_table():
    t, n = build.tiers(rows(2000))
    assert n[""] == 2000 and set(t) == {"", "m1", "m2"}
    assert t[""][0][0] == "A" and t[""][0][1] == "S"
    assert [r[2] for r in t["m1"]] == sorted((r[2] for r in t["m1"]), reverse=True)
    before = {"m1": t["m1"][::-1]}
    build.add_change(t, before)
    assert t["m1"][0][-1] == len(t["m1"]) - 1 and t["m2"][0][-1] is None


def test_score_is_50_at_average():
    assert build.score(.5, .1, .1) == 50 and round(build.score(.52, .2, .1), 6) == 61


def rows(n=400):
    r, names = np.random.default_rng(0), list("ABCDEFGH")
    out = []
    for _ in range(n):
        s = list(r.choice(names, 6, replace=False))
        out.append({"map": str(r.choice(["m1", "m2"])), "a": s[:3], "b": s[3:], "win": int(r.random() < (.8 if "A" in s[:3] else .4))})
    return out


TREES = {"kind": "trees", "brawlers": list("ABCDEFGH"), "maps": ["m1", "m2"],
         "trees": [model.convert_tree({"nodeid": 0, "split": "f0", "split_condition": .5, "yes": 1, "no": 2, "missing": 1,
                   "children": [{"nodeid": 1, "leaf": -.3}, {"nodeid": 2, "split": "f8", "split_condition": 1, "yes": 3, "no": 4,
                                 "missing": 3, "children": [{"nodeid": 3, "leaf": .2}, {"nodeid": 4, "leaf": .7}]}]})]}


def test_browser_matches_python_and_is_symmetric():
    rs = rows(50)
    for m in (model.fit_linear(rows(), .1), TREES):
        p = model.predict(m, rs)
        q = model.predict(m, [{**r, "a": r["b"], "b": r["a"]} for r in rs])
        assert np.allclose(p + q, 1)
        js = "require('./site/predict.js');const [m,r]=JSON.parse(require('fs').readFileSync(0));console.log(JSON.stringify(r.map(x=>Predict.predict(m,x.map,x.a,x.b))))"
        o = subprocess.run(["node", "-e", js], input=json.dumps([m, rs]), capture_output=True, text=True, cwd=ROOT, check=True)
        assert np.allclose(p, json.loads(o.stdout), atol=1e-6)


def test_noise_disables_recommendations():
    r = np.random.default_rng(1)
    assert model.select([{**x, "win": int(r.integers(2))} for x in rows(2000)]) is None


def test_xgboost_roundtrip():
    import pytest
    pytest.importorskip("xgboost")
    assert model.fit_xgb(rows(), 20)["trees"]
