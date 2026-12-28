"""공식 API에서 3대3 경기를 모아 battles.db에 저장한다.

    export BRAWL_API_TOKEN=...      # developer.brawlstars.com 에서 발급
    python collector.py --minutes 60
"""
import argparse, hashlib, json, os, sqlite3, sys, time
from urllib.parse import quote
import requests

API = "https://api.brawlstars.com/v1"

SCHEMA = """
CREATE TABLE IF NOT EXISTS battles(
  id TEXT PRIMARY KEY, time TEXT, type TEXT, mode TEXT, map TEXT,
  a TEXT, b TEXT, a_win INTEGER,
  duration INTEGER, star INTEGER, players TEXT);
CREATE INDEX IF NOT EXISTS battles_time ON battles(time);
CREATE TABLE IF NOT EXISTS players(
  tag TEXT PRIMARY KEY, priority INTEGER DEFAULT 0, checked REAL DEFAULT 0);
CREATE TABLE IF NOT EXISTS brawlers(name TEXT PRIMARY KEY, id INTEGER);
CREATE TABLE IF NOT EXISTS maps(name TEXT PRIMARY KEY, id INTEGER);
"""

# players 칸: 참가자 6명의 목록. 앞 3명이 a팀, 뒤 3명이 b팀이고 팀 안에서는 태그순이다.
# star 칸: 스타 플레이어가 players의 몇 번째인지(0~5). 경쟁전은 매치의 마지막 세트에만 있다.
# trophies: 경쟁전에서는 트로피가 아니라 랭크 단계다. ban은 경쟁전에만 있다.
# mode_value: 모드별 기록(골, 젬, 별, 금고 피해, 점령 시간). 녹아웃에는 없다.
PLAYER_FIELDS = ("tag", "brawler", "power", "trophies", "ban",
                 "kills", "deaths", "dealt", "taken", "healing", "mode_value")


def player_row(p):
    b, s = p["brawler"], p.get("stats") or {}
    return [p["tag"], b.get("id"), b.get("power"), b.get("trophies"), (p.get("bannedBrawler") or {}).get("id"),
            s.get("kills"), s.get("deaths"), s.get("damageDealt"), s.get("damageTaken"), s.get("healing"),
            (s.get("modeStat") or {}).get("value")]


def battle_id(battle_time, players):
    """같은 경기도 조회한 유저에 따라 battleTime이 1초 다를 수 있어 피해량과 회복량으로 구분한다."""
    stats = [[p[0]] + p[7:10] for p in players]
    if any(v is None for p in stats for v in p) or not any(v for p in stats for v in p[1:]):
        stats.append(battle_time)  # 기록이 없으면 시각으로 구분한다
    return hashlib.sha1(json.dumps(stats).encode()).hexdigest()


def connect(path):
    db = sqlite3.connect(path)
    db.executescript(SCHEMA)
    return db


def parse(item, tag):
    """API의 경기 하나를 저장용 행으로 바꾼다. 쓸 수 없는 경기는 None.

    같은 경기가 참가자마다 다른 시점으로 오므로, 팀 순서를 태그 기준으로
    고정해 누가 조회해도 같은 행이 되게 한다.
    """
    battle, event = item.get("battle", {}), item.get("event", {})
    teams, result = battle.get("teams"), battle.get("result")
    if result not in ("victory", "defeat") or battle.get("type") == "friendly":
        return None
    if not teams or len(teams) != 2 or any(len(t) != 3 for t in teams):
        return None
    if not event.get("map") or not all(p.get("tag") and p.get("brawler") for t in teams for p in t):
        return None
    tags = [[p["tag"] for p in t] for t in teams]
    mine = 0 if tag in tags[0] else 1 if tag in tags[1] else None
    if mine is None:
        return None
    winner = mine if result == "victory" else 1 - mine
    a = 0 if min(tags[0]) < min(tags[1]) else 1
    names = [json.dumps(sorted(p["brawler"]["name"].upper() for p in t)) for t in teams]
    players = [p for t in (teams[a], teams[1 - a]) for p in sorted(t, key=lambda p: p["tag"])]
    star = (battle.get("starPlayer") or {}).get("tag")
    star = next((i for i, p in enumerate(players) if p["tag"] == star), None)
    players = [player_row(p) for p in players]
    row = (battle_id(item["battleTime"], players), item["battleTime"], battle.get("type", ""),
           event.get("mode") or battle.get("mode", ""), event["map"],
           names[a], names[1 - a], int(winner == a),
           battle.get("duration"), star, json.dumps(players, separators=(",", ":")))
    return row, tags[0] + tags[1]


class Client:
    def __init__(self, token, delay):
        self.s = requests.Session()
        self.s.headers["Authorization"] = f"Bearer {token}"
        self.delay = delay

    def get(self, path):
        for attempt in range(5):
            time.sleep(self.delay)
            try:
                r = self.s.get(API + path, timeout=15)
            except requests.RequestException:
                time.sleep(2 ** attempt)
                continue
            if r.status_code == 200:
                return r.json()
            if r.status_code == 403:
                sys.exit("API가 접근을 거부했습니다. 키와 등록한 IP를 확인하세요.\n" + r.text[:300])
            if r.status_code == 404:
                return None
            time.sleep(min(60, 5 * 2 ** attempt))  # 429 제한, 503 점검
        return None


def store(db, items, tag):
    new = 0
    for item in items:
        parsed = parse(item, tag)
        if not parsed:
            continue
        row, tags = parsed
        new += db.execute("INSERT OR IGNORE INTO battles VALUES(?,?,?,?,?,?,?,?,?,?,?)", row).rowcount
        # 번호는 화면에서 이미지를 찾을 때 쓴다.
        db.executemany("INSERT OR REPLACE INTO brawlers VALUES(?,?)",
                       [(x["name"].upper(), x["id"]) for t in item["battle"]["teams"] for p in t
                        for x in (p["brawler"], p.get("bannedBrawler") or {}) if x.get("id") and x.get("name")])
        if item["event"].get("id"):
            db.execute("INSERT OR REPLACE INTO maps VALUES(?,?)", (item["event"]["map"], item["event"]["id"]))
        # 경쟁전 참가자를 먼저 조회한다.
        pr = 1 if row[2] in ("soloRanked", "teamRanked") else 0
        db.executemany("INSERT INTO players(tag,priority) VALUES(?,?) ON CONFLICT(tag) "
                       "DO UPDATE SET priority=max(priority,excluded.priority)", [(t, pr) for t in tags])
    db.execute("UPDATE players SET checked=? WHERE tag=?", (time.time(), tag))
    db.commit()
    return new


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--db", default="battles.db")
    p.add_argument("--minutes", type=float, default=60)
    p.add_argument("--delay", type=float, default=0.2, help="요청 사이 간격(초)")
    p.add_argument("--regions", default="global,kr")
    p.add_argument("--recheck-hours", type=float, default=6)
    a = p.parse_args()
    token = os.environ.get("BRAWL_API_TOKEN")
    if not token:
        sys.exit("BRAWL_API_TOKEN 환경 변수를 먼저 설정하세요.")
    db, api = connect(a.db), Client(token, a.delay)

    for region in a.regions.split(","):
        data = api.get(f"/rankings/{region}/players") or {}
        db.executemany("INSERT OR IGNORE INTO players(tag) VALUES(?)",
                       [(x["tag"],) for x in data.get("items", [])])
    db.commit()

    end, seen, new = time.time() + a.minutes * 60, 0, 0
    while time.time() < end:
        row = db.execute("SELECT tag FROM players WHERE checked<? ORDER BY priority DESC, checked LIMIT 1",
                         (time.time() - a.recheck_hours * 3600,)).fetchone()
        if not row:
            print("조회할 유저가 없습니다. 나중에 다시 실행하세요.")
            break
        data = api.get(f"/players/{quote(row[0])}/battlelog") or {}
        new += store(db, data.get("items", []), row[0])
        seen += 1
        if seen % 50 == 0:
            print(f"유저 {seen}명 조회, 새 경기 {new}개", flush=True)
    total = db.execute("SELECT count(*) FROM battles").fetchone()[0]
    print(f"완료: 유저 {seen}명, 새 경기 {new}개, 전체 {total}개")


if __name__ == "__main__":
    main()
