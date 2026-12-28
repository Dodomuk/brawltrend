"""브롤러, 맵, 모드의 언어별 공식 이름을 받아 site/names.js를 만든다.

    python3 names.py        # 새 브롤러나 맵이 나왔을 때 다시 실행한다

battles.db에 있는 번호를 게임 문구와 연결한다. 아직 문구에 없는 이름은 화면에 영어로 나온다.
"""
import argparse, json, sys
from pathlib import Path
import requests
import collector

SOURCE = "https://api.brawlapi.com"
LANGS = {"en": ("texts", "EN"), "ko": ("kr", "KR"), "ja": ("jp", "JP"), "zh": ("cn", "CN"),
         "zh-tw": ("cnt", "CNT")}
MODES = {"gemGrab": 0, "heist": 2, "bounty": 3, "brawlBall": 5, "hotZone": 17, "knockout": 20}
# 문구 파일에 아직 없는 이름. Supercell 2026년 11월 릴리스 노트의 언어별 표기.
EXTRA = {"THUNDER FROGS": ("Thunder Frogs", "선더 프로그", "サンダーフロッグ", "雷电蛙", "雷電蛙"),
         "REY": ("Rey", "레이", "レイ", "雷伊", "雷伊"), "RUBY": ("Ruby", "루비", "ルビー", "露比", "露比")}


def get(path):
    r = requests.get(f"{SOURCE}/{path}", timeout=60)
    r.raise_for_status()
    return r.json()


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--db", default="battles.db")
    p.add_argument("--out", default="site/names.js")
    a = p.parse_args()
    db = collector.connect(a.db)
    brawlers, maps = (dict(db.execute(f"SELECT name,id FROM {t} ORDER BY id")) for t in ("brawlers", "maps"))
    if not brawlers:
        sys.exit("DB에 브롤러가 없습니다. 먼저 수집하세요.")
    tids = {t: {v["id"]: v.get("TID") for v in get(f"game/csv_logic/{f}").values() if "id" in v}
            for t, f in (("brawlers", "characters"), ("maps", "locations"))}
    proper = {b["id"]: b["name"] for b in get("v1/brawlers")["list"]}  # 영어 문구는 전부 대문자다

    out, missing = {}, {}
    for n, (lang, (path, col)) in enumerate(LANGS.items()):
        text = {k: v.get(col) for k, v in get(f"game/localization/{path}").items()}
        out[lang] = {"modes": {m: text[f"TID_GAME_MODE_{i}"] for m, i in MODES.items()}}
        if lang == "en":
            out[lang]["modes"] = {m: x.title() for m, x in out[lang]["modes"].items()}
        for kind, ids in (("brawlers", brawlers), ("maps", maps)):
            names = {}
            for name, i in ids.items():
                x = proper.get(i) if lang == "en" and kind == "brawlers" else text.get(tids[kind].get(i))
                x = x or (EXTRA[name][n] if name in EXTRA else None)
                if x is None and lang != "en":
                    missing.setdefault(name, []).append(lang)
                elif x and x != name:
                    names[name] = x
            out[lang][kind] = names
    body = json.dumps(out, ensure_ascii=False, separators=(",", ":"))
    Path(a.out).write_text(f"// names.py가 만든 파일. 직접 고치지 않는다.\nwindow.NAMES={body};\n", "utf-8")
    print(f"{a.out} 저장: 브롤러 {len(brawlers)}종, 맵 {len(maps)}개")
    for name, langs in missing.items():
        print(f"  이름 없음(영어로 표시): {name} ({', '.join(langs)})")


if __name__ == "__main__":
    main()
