"""battles.db -> site/data.js (티어표 + 추천 모델).

    python build.py --days 14
"""
import argparse, json, sys
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
from math import log2
from pathlib import Path
import collector, model

K_ALL, K_MAP, MIN_GAMES = 200, 100, 50
CHANGE_DAYS = 3
MAP_DAYS, MIN_ROWS = 7, 500
RANKED = ["soloRanked", "teamRanked"]
MODES = ("gemGrab", "brawlBall", "heist", "bounty", "hotZone", "knockout")
# 경쟁전 구간: 참가자 6명이 모두 이 단계 이상인 매치. 다이아 이하는 쓰지 않는다.
# 단계 숫자는 티어마다 3개씩(신화 13~15, 전설 16~18, 마스터 19~21, 프로 22)이라고 추정한 값이다.
RANKS = (("mythic", 13), ("legendary", 16), ("masters", 19))
# 티어를 나누는 점수. 실제 데이터 분포를 보고 조정한다.
CUTS = (("S", 65), ("A", 56), ("B", 46), ("C", 38))


def shrink(w, n, prior, k):
    """판수가 적을수록 prior 쪽으로 당긴다."""
    return (w + k * prior) / (n + k)


def score(win, pick, avg_pick):
    """50점이 평균. 승률 1%p가 4점, 픽률은 평균의 2배일 때 3점(최대 6점)."""
    return 50 + 400 * (win - .5) + max(-6, min(6, 3 * log2(pick / avg_pick)))


def tier(x):
    return next((t for t, cut in CUTS if x >= cut), "D")


def tiers(rows):
    """맵 -> [이름, 티어, 점수, 보정 승률, 픽률, 판수, 꿀픽] 목록. 맵 이름 ""은 전체 맵."""
    g = defaultdict(lambda: [0, 0])
    battles = defaultdict(int)
    for r in rows:
        battles[""] += 1
        battles[r["map"]] += 1
        for team, win in ((r["a"], r["win"]), (r["b"], 1 - r["win"])):
            for b in team:
                for m in ("", r["map"]):
                    g[m, b][0] += win
                    g[m, b][1] += 1
    overall = {b: shrink(w, n, .5, K_ALL) for (m, b), (w, n) in g.items() if m == ""}
    avg = 6 / max(1, len(overall))
    out = defaultdict(list)
    for (m, b), (w, n) in g.items():
        if n < MIN_GAMES:
            continue
        p = overall[b] if m == "" else shrink(w, n, overall[b], K_MAP)
        pick = n / battles[m]
        x = score(p, pick, avg)
        out[m].append([b, tier(x), round(x, 1), round(p, 4), round(pick, 4), n, int(p >= .52 and pick < avg * .6)])
    for v in out.values():
        v.sort(key=lambda x: (-x[2], x[0]))
    return dict(out), battles


def add_change(now, before):
    """각 행 끝에 며칠 전보다 오른 순위 수를 붙인다. 비교할 기록이 없으면 None."""
    for m, v in now.items():
        old = {r[0]: i for i, r in enumerate(before.get(m, []))}
        for i, r in enumerate(v):
            r.append(old[r[0]] - i if r[0] in old else None)


def load(db, days, types, until=None):
    """한 줄이 한 판. rank는 참가자 6명 중 가장 낮은 랭크 단계다.

    경쟁전은 3판 2선승의 세트마다 한 줄로 저장돼 있다. 스타 플레이어는 매치의 마지막 세트에만
    있고 그 세트의 승자가 매치 승자이므로, 그 줄만 써서 매치당 한 판으로 센다.
    """
    until = until or datetime.now(timezone.utc)
    since = (until - timedelta(days=days)).strftime("%Y%m%dT%H%M%S")
    q = f"""SELECT time,mode,map,a,b,a_win,players FROM battles WHERE time>=? AND time<?
            AND type IN ({','.join('?' * len(types))}) AND star IS NOT NULL ORDER BY time"""
    return [dict(time=t, mode=mo, map=m, a=json.loads(a), b=json.loads(b), win=w,
                 rank=min(x[3] or 0 for x in json.loads(p)))
            for t, mo, m, a, b, w, p in db.execute(q, [since, until.strftime("%Y%m%dT%H%M%S"), *types])]


def current_maps(rows, now):
    """최근 7일 경쟁전에 나온 맵. 1%도 안 되는 맵은 뺀다."""
    since = (now - timedelta(days=MAP_DAYS)).strftime("%Y%m%dT%H%M%S")
    n = Counter(r["map"] for r in rows if r["time"] >= since)
    return {m for m, c in n.items() if c >= .01 * sum(n.values())}


def view(kind, rows, old, maps, map_ids):
    """화면에서 고르는 구간 하나의 티어표."""
    t, battles = tiers(rows)
    add_change(t, tiers(old)[0] if len(old) >= MIN_ROWS else {})
    modes = {r["map"]: r["mode"] for r in rows}
    return {"type": kind, "battles": len(rows), "tiers": t,
            "maps": [{"name": m, "mode": modes[m], "id": map_ids.get(m), "n": battles[m]}
                     for m in sorted(modes, key=lambda m: (-battles[m], m)) if m in maps]}


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--db", default="battles.db")
    p.add_argument("--out", default="site/data.js")
    p.add_argument("--days", type=int, default=14)
    p.add_argument("--demo", action="store_true")
    a = p.parse_args()
    db, now = collector.connect(a.db), datetime.now(timezone.utc)
    before = now - timedelta(days=CHANGE_DAYS)
    lowest = RANKS[0][1]
    ranked, ranked_old = ([r for r in load(db, a.days, RANKED, t) if r["rank"] >= lowest] for t in (now, before))
    maps = current_maps(ranked, now)
    ranked, ranked_old = ([r for r in rs if r["map"] in maps] for rs in (ranked, ranked_old))
    if len(ranked) < MIN_ROWS:
        sys.exit(f"경쟁전이 {len(ranked)}매치뿐입니다. {MIN_ROWS}매치 이상 모은 뒤 실행하세요.")
    trophy, trophy_old = ([r for r in load(db, a.days, ["ranked"], t) if r["mode"] in MODES] for t in (now, before))
    map_ids = dict(db.execute("SELECT name,id FROM maps"))

    views = {key: view("ranked", [r for r in ranked if r["rank"] >= low],
                       [r for r in ranked_old if r["rank"] >= low], maps, map_ids) for key, low in RANKS}
    if len(trophy) >= MIN_ROWS:
        v = view("trophy", trophy, trophy_old, {r["map"] for r in trophy}, map_ids)
        v["maps"] = [m for m in v["maps"] if m["name"] in v["tiers"]]
        views["trophy"] = v
    for key, v in views.items():
        print(f"{key}: {v['battles']}판, 맵 {len(v['maps'])}개")
    data = {"demo": a.demo, "updated": now.isoformat(timespec="minutes"), "days": a.days, "changeDays": CHANGE_DAYS,
            "views": views, "brawlers": [x[0] for x in views[RANKS[0][0]]["tiers"].get("", [])],
            "ids": dict(db.execute("SELECT name,id FROM brawlers")), "model": model.select(ranked)}
    Path(a.out).write_text("window.DATA=" + json.dumps(data, ensure_ascii=False, separators=(",", ":")) + ";\n", "utf-8")
    print(f"{a.out} 저장 ({Path(a.out).stat().st_size / 1024:.0f}KB)")


if __name__ == "__main__":
    main()
