"""저장할 항목을 정하기 위해 실제 전투 기록 표본을 받는다. DB는 건드리지 않는다.

    python3 probe.py        # 요청 최대 60번, samples/battlelog.json 저장

유저 태그와 닉네임은 가짜 값으로 바꿔 저장한다. 같은 유저는 같은 값이 된다.
"""
import json, os, sys
from collections import Counter
from pathlib import Path
from urllib.parse import quote
import collector

OUT = Path("samples/battlelog.json")
RANKED = ("soloRanked", "teamRanked")
MAX_PLAYERS, FULL_BATTLES = 55, 4


def mask(x, ids):
    if isinstance(x, list):
        return [mask(v, ids) for v in x]
    if not isinstance(x, dict):
        return x
    out = {k: mask(v, ids) for k, v in x.items()}
    if "tag" in x:
        out["tag"] = ids.setdefault(x["tag"], f"#P{len(ids) + 1:04d}")
        if "name" in x:
            out["name"] = "player"
    return out


def tags_of(item):
    b = item.get("battle", {})
    return [p["tag"] for t in b.get("teams") or [b.get("players") or []] for p in t if p.get("tag")]


def collect(api):
    """상위 유저 10명을 본 뒤, 경쟁전 몇 판은 참가자 전원의 기록을 받는다."""
    start = []
    for region in ("kr", "global"):
        start += [x["tag"] for x in (api.get(f"/rankings/{region}/players?limit=20") or {}).get("items", [])]
    logs, full, others = {}, [], []
    battles = set()
    while len(logs) < MAX_PLAYERS:
        done = len(logs) >= 10 and len(battles) >= FULL_BATTLES
        queue = full if done else full + start[:10] + others + start[10:]
        tag = next((t for t in queue if t not in logs), None)
        if tag is None:
            break
        logs[tag] = (api.get(f"/players/{quote(tag)}/battlelog") or {}).get("items", [])
        for item in logs[tag]:
            tags = tags_of(item)
            key = (item.get("battleTime"), tuple(sorted(tags)))
            if item.get("battle", {}).get("type") in RANKED and len(battles) < FULL_BATTLES and key not in battles:
                battles.add(key)
                full += tags
                break  # 한 유저에게서는 한 판만 고른다
            others += tags
    return logs


def main():
    token = os.environ.get("BRAWL_API_TOKEN")
    if not token:
        sys.exit("BRAWL_API_TOKEN 환경 변수를 먼저 설정하세요.")
    logs = collect(collector.Client(token, 0.2))
    items = [i for log in logs.values() for i in log]
    if not items:
        sys.exit("받은 경기가 없습니다. 키와 점검 여부를 확인하세요.")
    ids = {}
    data = [{"viewer": ids.setdefault(t, f"#P{len(ids) + 1:04d}"), "items": mask(log, ids)} for t, log in logs.items()]
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(json.dumps(data, ensure_ascii=False, indent=1), "utf-8")
    print(f"유저 {len(logs)}명, 경기 {len(items)}개를 {OUT}에 저장했습니다.")
    for kind, n in Counter(i.get("battle", {}).get("type", "(없음)") for i in items).most_common():
        print(f"  {kind}: {n}")


if __name__ == "__main__":
    main()
