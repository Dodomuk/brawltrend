"""화면 확인용 가짜 경기를 demo.db에 만든다. 실제 게임 통계가 아니다."""
import json, random
from datetime import datetime, timedelta, timezone
from math import exp
from pathlib import Path
import collector

NAMES = ("SHELLY COLT BULL BROCK SPIKE CROW LEON SANDY MORTIS TARA GENE MAX POCO ROSA JESSIE NITA "
         "PENNY CARL PIPER PAM FRANK BIBI BEA TICK DARRYL RICO BARLEY DYNAMIKE SPROUT JACKY").split()
# 2026년 12월 경쟁전 맵
MAPS = [("Dry Season", "bounty", 15000083), ("Hideout", "bounty", 15000022),
        ("Layer Cake", "bounty", 15000082), ("Shooting Star", "bounty", 15000005),
        ("Center Stage", "brawlBall", 15000132), ("Pinball Dreams", "brawlBall", 15000118),
        ("Sneaky Fields", "brawlBall", 15000050), ("Triple Dribble", "brawlBall", 15000025),
        ("Double Swoosh", "gemGrab", 15000115), ("Gem Fort", "gemGrab", 15000010),
        ("Hard Rock Mine", "gemGrab", 15000007), ("Undermine", "gemGrab", 15000011),
        ("Bridge Too Far", "heist", 15000072), ("Hot Potato", "heist", 15000053),
        ("Kaboom Canyon", "heist", 15000018), ("Safe Zone", "heist", 15000019),
        ("Dueling Beetles", "hotZone", 15000306), ("Open Business", "hotZone", 15000292),
        ("Parallel Plays", "hotZone", 15000293), ("Ring of Fire", "hotZone", 15000300),
        ("Belle's Rock", "knockout", 15000368), ("Flaring Phoenix", "knockout", 15000440),
        ("New Horizons", "knockout", 15000703), ("Out in the Open", "knockout", 15000548)]


# 공식 번호 순서. _는 예시에 쓰지 않는 번호.
ORDER = ("SHELLY COLT BULL BROCK RICO SPIKE BARLEY JESSIE NITA DYNAMIKE _ MORTIS CROW POCO _ PIPER PAM TA"
         "RA DARRYL PENNY FRANK GENE TICK LEON ROSA CARL BIBI _ SANDY BEA _ _ MAX _ JACKY _ _ SPROUT").split()
IDS = {n: 16000000 + i for i, n in enumerate(ORDER) if n != "_"}


def make(path="demo.db", n=30000, seed=7):
    Path(path).unlink(missing_ok=True)
    r, db = random.Random(seed), collector.connect(path)
    db.executemany("INSERT INTO brawlers VALUES(?,?)", IDS.items())
    db.executemany("INSERT INTO maps VALUES(?,?)", [(m, i) for m, _, i in MAPS])
    base = {b: r.gauss(0, .07) for b in NAMES}
    onmap = {(m, b): r.gauss(0, .08) for m, _, _ in MAPS for b in NAMES}
    vs = {(x, y): r.gauss(0, .2) for x in NAMES for y in NAMES if x < y}
    weights = [exp(r.gauss(0, .6)) for _ in NAMES]
    now = datetime.now(timezone.utc)
    for i in range(n):
        m, mode, _ = r.choice(MAPS)
        six = []
        while len(six) < 6:
            x = r.choices(NAMES, weights)[0]
            if x not in six:
                six.append(x)
        a, b = sorted(six[:3]), sorted(six[3:])
        s = sum(base[x] + onmap[m, x] for x in a) - sum(base[x] + onmap[m, x] for x in b)
        s += sum(vs[x, y] if x < y else -vs[y, x] for x in a for y in b)
        t = (now - timedelta(days=13) * (1 - i / n)).strftime("%Y%m%dT%H%M%S.000Z")
        kind = "ranked" if i % 5 == 0 else "soloRanked"  # 트로피전 20%
        level = r.choice((14, 17, 17, 20))
        players = [[f"#D{k}", IDS[x], 11, level] + [None] * 7 for k, x in enumerate(a + b)]
        db.execute("INSERT INTO battles VALUES(?,?,?,?,?,?,?,?,?,?,?)",
                   (str(i), t, kind, mode, m, json.dumps(a), json.dumps(b), int(r.random() < 1 / (1 + exp(-s))),
                    120, 0, json.dumps(players)))
    db.commit()


if __name__ == "__main__":
    make()
    print("demo.db 생성")
