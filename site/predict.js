// model.py의 predict()와 같은 계산. tests에서 두 결과를 비교한다.
(function (g) {
  const sig = x => 1 / (1 + Math.exp(-x));
  function terms(map, a, b) {
    const out = [];
    for (const [team, s] of [[a, 1], [b, -1]]) {
      for (const x of team) out.push(["b|" + x, s], [`m|${map}|${x}`, s]);
      const t = [...team].sort();
      for (let i = 0; i < t.length; i++) for (let j = i + 1; j < t.length; j++) out.push([`s|${t[i]}|${t[j]}`, s]);
    }
    for (const x of a) for (const y of b) {
      if (x < y) out.push([`c|${x}|${y}`, 1]); else if (y < x) out.push([`c|${y}|${x}`, -1]);
    }
    return out;
  }
  function trees(m, map, a, b) {
    const x = new Float32Array(m.brawlers.length + m.maps.length);
    for (const [team, s] of [[a, 1], [b, -1]]) for (const n of team) { const i = m.brawlers.indexOf(n); if (i >= 0) x[i] += s; }
    const k = m.maps.indexOf(map); if (k >= 0) x[m.brawlers.length + k] = 1;
    let sum = 0;
    for (let t of m.trees) { while (Array.isArray(t)) t = x[t[0]] < t[1] ? t[2] : t[3]; sum += t; }
    return sig(sum);
  }
  function predict(m, map, a, b) {
    if (m.kind === "linear") return sig(terms(map, a, b).reduce((s, [k, v]) => s + v * (m.w[k] || 0), 0));
    return (trees(m, map, a, b) + 1 - trees(m, map, b, a)) / 2;
  }
  // 추천 이유: 이 브롤러가 들어가서 생기는 항 중 큰 것
  function reasons(m, map, me, allies, enemies) {
    if (m.kind !== "linear") return [];
    const w = k => m.w[k] || 0, r = [];
    r.push({ type: "map", v: w(`m|${map}|${me}`) + w("b|" + me) });
    for (const x of allies) r.push({ type: "ally", who: x, v: w("s|" + [me, x].sort().join("|")) });
    for (const y of enemies) r.push({ type: "enemy", who: y, v: me < y ? w(`c|${me}|${y}`) : -w(`c|${y}|${me}`) });
    return r.filter(x => Math.abs(x.v) > .04).sort((p, q) => Math.abs(q.v) - Math.abs(p.v)).slice(0, 3);
  }
  g.Predict = { predict, reasons };
})(typeof window === "undefined" ? globalThis : window);
