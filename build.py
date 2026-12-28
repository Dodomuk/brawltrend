"""battles.db -> site/data.js (티어표 + 추천 모델).

    python build.py --days 14
"""
import argparse, json, sys
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from math import log2
from pathlib import Path
import collector, model

K_ALL, K_MAP, MIN_GAMES = 200, 100, 50
CHANGE_DAYS = 3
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
    until = until or datetime.now(timezone.utc)
    since = (until - timedelta(days=days)).strftime("%Y%m%dT%H%M%S")
    q = "SELECT time,mode,map,a,b,a_win FROM battles WHERE time>=? AND time<?"
    args = [since, until.strftime("%Y%m%dT%H%M%S")]
    if types:
        q += f" AND type IN ({','.join('?' * len(types))})"
        args += types
    return [dict(time=t, mode=mo, map=m, a=json.loads(a), b=json.loads(b), win=w)
            for t, mo, m, a, b, w in db.execute(q + " ORDER BY time", args)]


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--db", default="battles.db")
    p.add_argument("--out", default="site/data.js")
    p.add_argument("--days", type=int, default=14)
    p.add_argument("--types", default="soloRanked,teamRanked", help="비우면 전체")
    p.add_argument("--demo", action="store_true")
    a = p.parse_args()
    db, types = collector.connect(a.db), [t for t in a.types.split(",") if t]
    rows = load(db, a.days, types)
    if len(rows) < 500:
        sys.exit(f"경기가 {len(rows)}개뿐입니다. 500개 이상 모은 뒤 실행하세요.")
    print(f"경기 {len(rows)}개로 만듭니다.")
    t, battles = tiers(rows)
    old = load(db, a.days, types, datetime.now(timezone.utc) - timedelta(days=CHANGE_DAYS))
    add_change(t, tiers(old)[0] if len(old) >= 500 else {})
    map_ids = dict(db.execute("SELECT name,id FROM maps"))
    modes = {r["map"]: r["mode"] for r in rows}
    data = {"demo": a.demo, "updated": datetime.now(timezone.utc).isoformat(timespec="minutes"),
            "days": a.days, "changeDays": CHANGE_DAYS, "battles": len(rows),
            "maps": [{"name": m, "mode": modes[m], "id": map_ids.get(m), "n": battles[m]}
                     for m in sorted(modes, key=lambda m: -battles[m]) if m in t],
            "tiers": t, "brawlers": [x[0] for x in t.get("", [])],
            "ids": dict(db.execute("SELECT name,id FROM brawlers")), "model": model.select(rows)}
    Path(a.out).write_text("window.DATA=" + json.dumps(data, ensure_ascii=False, separators=(",", ":")) + ";\n", "utf-8")
    print(f"{a.out} 저장 ({Path(a.out).stat().st_size / 1024:.0f}KB)")


if __name__ == "__main__":
    main()
