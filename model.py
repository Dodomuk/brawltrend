"""승률 예측 모델. 학습 결과를 브라우저에서 계산할 수 있는 JSON으로 내보낸다."""
import json
import numpy as np
from sklearn.feature_extraction import DictVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import log_loss, roc_auc_score

try:
    import xgboost as xgb
except Exception:  # 미설치 또는 맥에서 libomp 누락
    xgb = None


def sigmoid(x):
    return 1 / (1 + np.exp(-x))


# ---- 선형 모델: 브롤러, 맵 상성, 팀 궁합, 상대 상성 -----------------------
def features(mp, a, b):
    """A팀이면 +, B팀이면 -. 두 팀을 바꾸면 부호만 바뀌어 승률 합이 항상 1이 된다."""
    f = {}

    def add(k, v):
        f[k] = f.get(k, 0) + v
    for team, s in ((a, 1), (b, -1)):
        for x in team:
            add("b|" + x, s)
            add(f"m|{mp}|{x}", s)
        t = sorted(team)
        for i in range(len(t)):
            for j in range(i + 1, len(t)):
                add(f"s|{t[i]}|{t[j]}", s)
    for x in a:
        for y in b:
            if x < y:
                add(f"c|{x}|{y}", 1)
            elif y < x:
                add(f"c|{y}|{x}", -1)
    return f


def fit_linear(rows, c):
    v = DictVectorizer()
    x = v.fit_transform([features(r["map"], r["a"], r["b"]) for r in rows])
    m = LogisticRegression(C=c, fit_intercept=False, max_iter=2000)
    m.fit(x, [r["win"] for r in rows])
    w = {k: round(float(z), 4) for k, z in zip(v.get_feature_names_out(), m.coef_[0]) if abs(z) >= 5e-4}
    return {"kind": "linear", "w": w}


# ---- XGBoost ---------------------------------------------------------------
def matrix(rows, brawlers, maps):
    bi = {b: i for i, b in enumerate(brawlers)}
    mi = {m: i + len(brawlers) for i, m in enumerate(maps)}
    x = np.zeros((len(rows), len(brawlers) + len(maps)), dtype=np.float32)
    for n, r in enumerate(rows):
        for team, s in ((r["a"], 1), (r["b"], -1)):
            for b in team:
                if b in bi:
                    x[n, bi[b]] += s
        if r["map"] in mi:
            x[n, mi[r["map"]]] = 1
    return x


def convert_tree(node):
    """XGBoost JSON 트리 -> [열, 기준값, 작을 때, 아닐 때] 또는 말단 값."""
    if "leaf" in node:
        return round(node["leaf"], 6)
    kids = {c["nodeid"]: c for c in node["children"]}
    return [int(node["split"].lstrip("f")), node["split_condition"],
            convert_tree(kids[node["yes"]]), convert_tree(kids[node["no"]])]


def fit_xgb(rows, rounds):
    brawlers = sorted({b for r in rows for b in r["a"] + r["b"]})
    maps = sorted({r["map"] for r in rows})
    flip = [{**r, "a": r["b"], "b": r["a"], "win": 1 - r["win"]} for r in rows]
    data = rows + flip
    d = xgb.DMatrix(matrix(data, brawlers, maps), label=[r["win"] for r in data])
    bst = xgb.train({"objective": "binary:logistic", "max_depth": 4, "eta": 0.05, "subsample": 0.8,
                     "colsample_bytree": 0.6, "min_child_weight": 20, "base_score": 0.5}, d, rounds)
    out = {"kind": "trees", "brawlers": brawlers, "maps": maps,
           "trees": [convert_tree(json.loads(t)) for t in bst.get_dump(dump_format="json")]}
    # 내보낸 트리가 원본과 같은 값을 내는지 확인한다.
    x = matrix(rows[:200], brawlers, maps)
    mine = np.array([sigmoid(sum(walk(t, z) for t in out["trees"])) for z in x])
    if np.abs(mine - bst.predict(xgb.DMatrix(x))).max() > 1e-3:
        raise RuntimeError("XGBoost 내보내기 결과가 원본과 다릅니다.")
    return out


def walk(t, x):
    while isinstance(t, list):
        t = t[2] if x[t[0]] < t[1] else t[3]
    return t


# ---- 공통 --------------------------------------------------------------------
def predict(model, rows):
    if model["kind"] == "linear":
        w = model["w"]
        return np.array([sigmoid(sum(v * w.get(k, 0) for k, v in features(r["map"], r["a"], r["b"]).items()))
                         for r in rows])
    flip = [{**r, "a": r["b"], "b": r["a"]} for r in rows]
    p, q = (np.array([sigmoid(sum(walk(t, z) for t in model["trees"]))
                      for z in matrix(rs, model["brawlers"], model["maps"])]) for rs in (rows, flip))
    return (p + 1 - q) / 2


def select(rows):
    """시간순 70/15/15로 나눠 고르고, 마지막 15%로 성적을 잰 뒤 전체로 다시 학습한다."""
    n = len(rows)
    tr, va, te = rows[:int(n * .7)], rows[int(n * .7):int(n * .85)], rows[int(n * .85):]
    y = lambda rs: [r["win"] for r in rs]
    cands = [("선형", lambda rs, c=c: fit_linear(rs, c), c) for c in (0.003, 0.01, 0.03, 0.1)]
    if xgb:
        cands += [("XGBoost", lambda rs, k=k: fit_xgb(rs, k), k) for k in (150, 400)]
    scored = []
    for name, fit, param in cands:
        loss = log_loss(y(va), predict(fit(tr), va), labels=[0, 1])
        print(f"  {name:8} {param:<6} 검증 log loss {loss:.4f}")
        scored.append((loss, name, fit))
    _, name, fit = min(scored, key=lambda s: s[0])
    p = predict(fit(tr + va), te)
    loss = log_loss(y(te), p, labels=[0, 1])
    base = float(np.log(2))
    print(f"  선택: {name}, 테스트 log loss {loss:.4f} (찍기 {base:.4f}), AUC {roc_auc_score(y(te), p):.3f}")
    # 확실히 찍기보다 나을 때만 공개한다.
    z = np.array([-np.log(q if t else 1 - q) for q, t in zip(p, y(te))])
    if loss + 1.64 * z.std() / np.sqrt(len(z)) >= base:
        print("  아직 찍기보다 확실히 낫지 않아 추천 기능을 끕니다. 경기를 더 모으세요.")
        return None
    out = fit(rows)
    out["name"], out["auc"] = name, round(float(roc_auc_score(y(te), p)), 3)
    return out
