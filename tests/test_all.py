import json, re, subprocess, sys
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


def test_one_second_difference_is_same_battle(tmp_path):
    def item(second, dealt):
        x = battle()
        x["battleTime"] = f"20261227T01020{second}.000Z"
        for t in x["battle"]["teams"]:
            for p in t:
                p["stats"] = {"damageDealt": dealt, "damageTaken": 2, "healing": 0}
        return x
    db = collector.connect(tmp_path / "x.db")
    assert collector.store(db, [item(3, 10), item(4, 10), item(5, 11)], "#C") == 2


def test_keeps_details_that_cannot_be_refetched(tmp_path):
    item = battle(duration=96, starPlayer={"tag": "#D"})
    item["battle"]["teams"][0][1].update(
        brawler={"id": 5, "name": "Y", "power": 11, "trophies": 17}, bannedBrawler={"id": 8, "name": "BAN"},
        stats={"kills": 1, "deaths": 2, "damageDealt": 3, "damageTaken": 4, "healing": 0,
               "modeStat": {"type": "goals", "value": 0}})
    db = collector.connect(tmp_path / "x.db")
    collector.store(db, [item], "#C")
    duration, star, players = db.execute("SELECT duration,star,players FROM battles").fetchone()
    players = json.loads(players)
    assert duration == 96 and [p[0] for p in players] == ["#A", "#B", "#F", "#C", "#D", "#E"]
    assert players[star] == ["#D", 5, 11, 17, 8, 1, 2, 3, 4, 0, 0]
    assert len(players[0]) == len(collector.PLAYER_FIELDS) and players[0][4:] == [None] * 7
    assert db.execute("SELECT id FROM brawlers WHERE name='BAN'").fetchone() == (8,)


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


def test_ranked_match_counts_once_and_keeps_lowest_rank(tmp_path):
    from datetime import datetime, timezone
    db = collector.connect(tmp_path / "x.db")
    def put(i, star, win, ranks, kind="soloRanked"):
        players = json.dumps([[f"#{k}", k, 11, x] + [None] * 7 for k, x in enumerate(ranks)])
        db.execute("INSERT INTO battles VALUES(?,?,?,?,?,?,?,?,?,?,?)",
                   (str(i), f"20261227T01000{i}.000Z", kind, "heist", "M", '["A"]', '["B"]', win, 60, star, players))
    put(1, None, 0, [17] * 6)  # 1세트
    put(2, None, 1, [17] * 6)  # 2세트
    put(3, 4, 1, [17] * 5 + [15])  # 마지막 세트: 매치 승자
    put(4, 0, 0, [900] * 6, "ranked")
    now = datetime(2026, 12, 28, tzinfo=timezone.utc)
    got = build.load(db, 14, build.RANKED, now)
    assert [(r["win"], r["rank"]) for r in got] == [(1, 15)]
    assert len(build.load(db, 14, ["ranked"], now)) == 1


def test_current_maps_drop_old_and_rare():
    from datetime import datetime, timezone
    r = lambda m, day: {"map": m, "time": f"202612{day}T000000.000Z"}
    rs = [r("now", 27)] * 200 + [r("rare", 27)] + [r("old", 10)] * 100
    assert build.current_maps(rs, datetime(2026, 12, 28, tzinfo=timezone.utc)) == {"now"}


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


def test_languages():
    js = """global.window=globalThis;require('./site/names.js');delete global.window;require('./site/i18n.js');
    const d=I18N.detect;console.log(JSON.stringify({T:I18N.T,names:Object.keys(NAMES),got:[
      d('',null,['ja-JP','en']),d('',null,['zh-TW']),d('',null,['zh-CN']),d('',null,['zh-Hant-HK']),d('',null,['zh-Hans-HK']),d('?lang=zh-tw',null,[]),d('',null,['fr-FR','ko-KR']),d('',null,['fr']),
      d('','en',['ko']),d('?lang=zh','en',['ko']),d('?lang=constructor',null,['ko'])]}))"""
    o = json.loads(subprocess.run(["node", "-e", js], capture_output=True, text=True, cwd=ROOT, check=True).stdout)
    assert o["got"] == ["ja", "zh-tw", "zh", "zh-tw", "zh", "zh-tw", "ko", "en", "en", "zh", "ko"]
    assert set(o["names"]) == set(o["T"]) == {"ko", "en", "ja", "zh", "zh-tw"}
    slots = lambda s: sorted(re.findall(r"{(\w+)}", s))
    for lang, texts in o["T"].items():
        assert texts.keys() == o["T"]["ko"].keys(), lang
        for k, s in texts.items():
            assert s and slots(s) == slots(o["T"]["ko"][k]), (lang, k)


def test_noise_disables_recommendations():
    r = np.random.default_rng(1)
    assert model.select([{**x, "win": int(r.integers(2))} for x in rows(2000)]) is None


def test_xgboost_roundtrip():
    import pytest
    pytest.importorskip("xgboost")
    assert model.fit_xgb(rows(), 20)["trees"]
