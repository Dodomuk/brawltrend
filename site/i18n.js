// 화면 문구와 언어 선택. 언어를 추가하면 names.py의 LANGS에도 추가한다.
(function (g) {
  const T = {
    ko: {
      tag: "ko", name: "한국어", brand: "브롤트렌드", title: "브롤스타즈 맵별 티어표 | 브롤트렌드", tagline: "브롤스타즈 맵별 브롤러 티어",
      desc: "브롤스타즈 경쟁전 맵별 브롤러 티어, 승률, 픽률 통계와 조합 추천을 보여주는 비공식 팬 사이트입니다.",
      demo: "예시 데이터입니다. 실제 게임 통계가 아니에요.", language: "언어", tierTab: "티어표", pickTab: "조합 추천",
      mythic: "신화 이상", legendary: "전설 이상", masters: "마스터 이상", trophy: "트로피전",
      rankedNote: "경쟁전 · 참가자 6명이 모두 {rank}인 매치만 모았어요.", trophyNote: "트로피전 · 경쟁전과 섞지 않고 따로 계산했어요.",
      viewsAria: "경쟁전 랭크 구간과 트로피전", modesAria: "게임 모드", mapsAria: "맵", all: "전체", allMaps: "전체 맵", allTitle: "전체 맵 브롤러 티어",
      rankedN: "최근 {days}일 {n}매치", trophyN: "최근 {days}일 {n}경기", top: "상위 브롤러", zoom: "맵 이미지 크게 보기", mapImage: "맵 이미지", mapAlt: "{map} 맵",
      find: "브롤러 검색", tableNote: "50판 이상만 표시 · 화살표는 {n}일 전과 비교한 순위",
      cRank: "순위", cBrawler: "브롤러", cScore: "점수", cWin: "승률", cPick: "픽률", cN: "표본수",
      up: "{n}계단 상승", down: "{n}계단 하락", same: "변동 없음", honey: "꿀픽",
      noMatch: "검색한 브롤러가 이 맵에 없어요. 판수가 50판보다 적을 수도 있어요.", noData: "아직 이 맵의 경기가 부족해요.",
      how: "점수는 어떻게 계산하나요?", how1: "경쟁전은 3판 2선승 한 매치를 한 판으로 세고, 승률도 매치 승률이에요.",
      how2: "50점이 평균이에요. 승률이 1%p 높을 때마다 4점씩 오르고, 픽률이 평균보다 높으면 최대 6점까지 더하고 낮으면 최대 6점까지 뺍니다. 판수가 적은 브롤러의 승률은 평균에 가깝게 보정해요.",
      how3: "꿀픽은 승률이 52% 이상인데 픽률이 평균의 60%보다 낮은 브롤러예요.",
      ally: "우리 팀", enemy: "상대 팀", ban: "밴", me: "나", select: "+ 선택", slotEmpty: "{team} {i}번 선택", slotFull: "{team} {i}번 {name} 빼기",
      myPick: "내가 고를 브롤러", reset: "초기화", close: "닫기", choose: "브롤러 선택",
      pickTrophy: "조합 추천은 경쟁전 기준이에요. 위에서 경쟁전 구간을 골라 주세요.", pickWait: "추천에 필요한 경기를 모으는 중이에요. 티어표를 먼저 이용해 주세요.",
      pickMap: "먼저 위에서 게임 모드와 맵을 골라 주세요.", pickPart: "아직 안 고른 자리는 빼고 계산해요. 팀을 채울수록 정확해져요.", pickFull: "같은 조건에서 비교한 예상 승률이에요.",
      mapGood: "이 맵에서 강함", mapBad: "이 맵에서 약함", allyGood: "{name} 궁합 좋음", allyBad: "{name} 궁합 나쁨", enemyGood: "상대 {name}에게 유리", enemyBad: "상대 {name}에게 불리",
      infoNote: "맵별 성적. 누르면 그 맵의 티어표로 이동해요.", infoRow: "{mode} {r}위 · {n}판", updated: "{view} · {count} 기준 · {date} 업데이트",
      legal: "이 콘텐츠는 비공식이며 Supercell의 승인을 받지 않았습니다. 이미지와 게임 이름의 권리는 Supercell에 있습니다.", policy: "Supercell 팬 콘텐츠 정책"
    },
    en: {
      tag: "en", name: "English", brand: "BrawlTrend", title: "Brawl Stars Tier List by Map | BrawlTrend", tagline: "Brawl Stars tiers for every map",
      desc: "Unofficial fan site with Brawl Stars Ranked tier lists, win rates, pick rates and draft suggestions for every map.",
      demo: "This is sample data, not real game statistics.", language: "Language", tierTab: "Tier list", pickTab: "Draft helper",
      mythic: "Mythic+", legendary: "Legendary+", masters: "Masters+", trophy: "Trophies",
      rankedNote: "Ranked · Only matches where all 6 players are {rank}.", trophyNote: "Trophy games · Calculated separately from Ranked.",
      viewsAria: "Ranked tier or trophy games", modesAria: "Game mode", mapsAria: "Map", all: "All", allMaps: "All maps", allTitle: "Brawler tiers on all maps",
      rankedN: "{n} matches in the last {days} days", trophyN: "{n} games in the last {days} days", top: "Top Brawlers", zoom: "Enlarge map image", mapImage: "Map image", mapAlt: "{map} map",
      find: "Search Brawlers", tableNote: "Shows Brawlers with 50+ games · Arrows compare rank with {n} days ago",
      cRank: "#", cBrawler: "Brawler", cScore: "Score", cWin: "Win", cPick: "Pick", cN: "Games",
      up: "Up {n}", down: "Down {n}", same: "No change", honey: "Sleeper",
      noMatch: "That Brawler isn't listed on this map. It may have fewer than 50 games.", noData: "Not enough games on this map yet.",
      how: "How is the score calculated?", how1: "In Ranked, one best-of-3 match counts as one game, and win rate means match win rate.",
      how2: "50 is average. Each percentage point of win rate adds 4 points. Pick rate adds up to 6 points when above average and removes up to 6 when below. Win rates based on few games are pulled toward the average.",
      how3: "A Sleeper wins at least 52% of games but is picked less than 60% as often as the average Brawler.",
      ally: "Your team", enemy: "Enemy team", ban: "Bans", me: "You", select: "+ Pick", slotEmpty: "{team}, slot {i}: choose", slotFull: "{team}, slot {i}: remove {name}",
      myPick: "Best picks for you", reset: "Reset", close: "Close", choose: "Choose a Brawler",
      pickTrophy: "The draft helper uses Ranked data. Choose a Ranked tier above.", pickWait: "We're still collecting enough games for suggestions. Try the tier list for now.",
      pickMap: "Choose a game mode and map above first.", pickPart: "Empty slots are ignored. Suggestions improve as you fill in the teams.", pickFull: "Estimated win rates under the same conditions.",
      mapGood: "Strong on this map", mapBad: "Weak on this map", allyGood: "Works well with {name}", allyBad: "Works poorly with {name}", enemyGood: "Good against {name}", enemyBad: "Bad against {name}",
      infoNote: "Results by map. Select one to open its tier list.", infoRow: "{mode} #{r} · {n} games", updated: "{view} · {count} · Updated {date}",
      legal: "This material is unofficial and is not endorsed by Supercell. Images and game names belong to Supercell.", policy: "Supercell's Fan Content Policy"
    },
    ja: {
      tag: "ja", name: "日本語", brand: "BrawlTrend", title: "ブロスタ マップ別最強キャラランキング | BrawlTrend", tagline: "ブロスタのマップ別キャラTier",
      desc: "ブロスタのガチバトルのマップ別Tier表、勝率、使用率、編成のおすすめを掲載する非公式ファンサイトです。",
      demo: "これはサンプルデータです。実際のゲームの統計ではありません。", language: "言語", tierTab: "Tier表", pickTab: "編成のおすすめ",
      mythic: "エリート以上", legendary: "レジェンド以上", masters: "マスター以上", trophy: "トロフィー",
      rankedNote: "ガチバトル · 参加者6人全員が{rank}の試合だけを集計しています。", trophyNote: "トロフィー戦 · ガチバトルとは分けて集計しています。",
      viewsAria: "ガチバトルのランク帯とトロフィー戦", modesAria: "ゲームモード", mapsAria: "マップ", all: "すべて", allMaps: "全マップ", allTitle: "全マップのキャラTier",
      rankedN: "直近{days}日間 {n}試合", trophyN: "直近{days}日間 {n}試合", top: "上位キャラ", zoom: "マップ画像を拡大", mapImage: "マップ画像", mapAlt: "{map}のマップ",
      find: "キャラを検索", tableNote: "50試合以上のキャラのみ表示 · 矢印は{n}日前との順位比較",
      cRank: "順位", cBrawler: "キャラ", cScore: "スコア", cWin: "勝率", cPick: "使用率", cN: "試合数",
      up: "{n}ランク上昇", down: "{n}ランク下降", same: "変動なし", honey: "穴場",
      noMatch: "このマップには該当するキャラがいません。試合数が50未満の可能性もあります。", noData: "このマップはまだ試合数が足りません。",
      how: "スコアの計算方法", how1: "ガチバトルは2本先取の1マッチを1試合と数え、勝率もマッチの勝率です。",
      how2: "50点が平均です。勝率が1ポイント高いごとに4点上がり、使用率が平均より高いと最大6点を加え、低いと最大6点を引きます。試合数が少ないキャラの勝率は平均に近づけて補正します。",
      how3: "「穴場」は、勝率が52%以上なのに使用率が平均の60%未満のキャラです。",
      ally: "味方チーム", enemy: "敵チーム", ban: "使用禁止", me: "自分", select: "+ 選択", slotEmpty: "{team} {i}番を選択", slotFull: "{team} {i}番の{name}を外す",
      myPick: "おすすめのキャラ", reset: "リセット", close: "閉じる", choose: "キャラを選択",
      pickTrophy: "編成のおすすめはガチバトルが対象です。上でランク帯を選んでください。", pickWait: "おすすめに必要な試合データを集めています。先にTier表をご利用ください。",
      pickMap: "先に上でゲームモードとマップを選んでください。", pickPart: "未選択の枠は除いて計算します。チームが埋まるほど正確になります。", pickFull: "同じ条件で比べた予想勝率です。",
      mapGood: "このマップで強い", mapBad: "このマップで弱い", allyGood: "{name}と好相性", allyBad: "{name}と相性が悪い", enemyGood: "敵の{name}に有利", enemyBad: "敵の{name}に不利",
      infoNote: "マップ別の成績です。選ぶとそのマップのTier表を開きます。", infoRow: "{mode} {r}位 · {n}試合", updated: "{view} · {count} · {date} 更新",
      legal: "このコンテンツは非公式であり、Supercellの承認を受けていません。画像とゲーム名の権利はSupercellに帰属します。", policy: "Supercellファンコンテンツポリシー"
    },
    zh: {
      tag: "zh-CN", name: "简体中文", brand: "BrawlTrend", title: "荒野乱斗各地图英雄强度榜 | BrawlTrend", tagline: "荒野乱斗各地图英雄强度",
      desc: "荒野乱斗非官方粉丝网站，提供排位赛各地图的英雄强度榜、胜率、选取率和阵容推荐。",
      demo: "这是示例数据，并非真实的游戏统计。", language: "语言", tierTab: "强度榜", pickTab: "阵容推荐",
      mythic: "神话以上", legendary: "传奇以上", masters: "大师以上", trophy: "奖杯赛",
      rankedNote: "排位赛 · 只统计6名玩家段位均为{rank}（含）的比赛。", trophyNote: "奖杯赛 · 与排位赛分开统计。",
      viewsAria: "排位赛段位或奖杯赛", modesAria: "游戏模式", mapsAria: "地图", all: "全部", allMaps: "全部地图", allTitle: "全部地图英雄强度",
      rankedN: "最近{days}天 {n}场比赛", trophyN: "最近{days}天 {n}场比赛", top: "最强英雄", zoom: "放大地图图片", mapImage: "地图图片", mapAlt: "{map}地图",
      find: "搜索英雄", tableNote: "仅显示50场以上的英雄 · 箭头表示与{n}天前相比的名次变化",
      cRank: "排名", cBrawler: "英雄", cScore: "评分", cWin: "胜率", cPick: "选取率", cN: "场次",
      up: "上升{n}名", down: "下降{n}名", same: "没有变化", honey: "冷门强势",
      noMatch: "此地图没有该英雄的数据，可能是因为不足50场。", noData: "此地图的比赛数据还不够。",
      how: "评分是怎么计算的？", how1: "排位赛以一场三局两胜的比赛计为一场，胜率也是整场比赛的胜率。",
      how2: "50分为平均水平。胜率每高1个百分点加4分；选取率高于平均时最多加6分，低于平均时最多减6分。场次较少的英雄，其胜率会向平均值修正。",
      how3: "“冷门强势”指胜率达到52%以上，但选取率低于平均值60%的英雄。",
      ally: "我方队伍", enemy: "对方队伍", ban: "禁用", me: "我", select: "+ 选择", slotEmpty: "{team}{i}号位：选择", slotFull: "{team}{i}号位：移除{name}",
      myPick: "推荐选择的英雄", reset: "重置", close: "关闭", choose: "选择英雄",
      pickTrophy: "阵容推荐基于排位赛数据，请先在上方选择排位赛段位。", pickWait: "推荐所需的比赛数据仍在收集中，请先查看强度榜。",
      pickMap: "请先在上方选择游戏模式和地图。", pickPart: "未选择的位置不计入计算，阵容越完整越准确。", pickFull: "相同条件下的预计胜率。",
      mapGood: "在此地图较强", mapBad: "在此地图较弱", allyGood: "与{name}配合好", allyBad: "与{name}配合差", enemyGood: "对阵{name}有优势", enemyBad: "对阵{name}处于劣势",
      infoNote: "各地图战绩。点击可打开该地图的强度榜。", infoRow: "{mode} 第{r}名 · {n}场", updated: "{view} · {count} · {date} 更新",
      legal: "本内容为非官方内容，未获得Supercell认可。图片及游戏名称的权利归Supercell所有。", policy: "Supercell粉丝内容政策"
    },
    "zh-tw": {
      tag: "zh-TW", name: "繁體中文", brand: "BrawlTrend", title: "荒野亂鬥各地圖英雄強度榜 | BrawlTrend", tagline: "荒野亂鬥各地圖英雄強度",
      desc: "荒野亂鬥非官方粉絲網站，提供排位賽各地圖的英雄強度榜、勝率、選用率和陣容推薦。",
      demo: "這是範例資料，並非真實的遊戲統計。", language: "語言", tierTab: "強度榜", pickTab: "陣容推薦",
      mythic: "神話以上", legendary: "傳奇以上", masters: "大師以上", trophy: "獎盃賽",
      rankedNote: "排位賽 · 只統計6名玩家段位皆為{rank}（含）的對戰。", trophyNote: "獎盃賽 · 與排位賽分開統計。",
      viewsAria: "排位賽段位或獎盃賽", modesAria: "遊戲模式", mapsAria: "地圖", all: "全部", allMaps: "全部地圖", allTitle: "全部地圖英雄強度",
      rankedN: "最近{days}天 {n}場對戰", trophyN: "最近{days}天 {n}場對戰", top: "最強英雄", zoom: "放大地圖圖片", mapImage: "地圖圖片", mapAlt: "{map}地圖",
      find: "搜尋英雄", tableNote: "僅顯示50場以上的英雄 · 箭頭表示與{n}天前相比的名次變化",
      cRank: "排名", cBrawler: "英雄", cScore: "評分", cWin: "勝率", cPick: "選用率", cN: "場次",
      up: "上升{n}名", down: "下降{n}名", same: "沒有變化", honey: "冷門強勢",
      noMatch: "此地圖沒有該英雄的資料，可能是因為不足50場。", noData: "此地圖的對戰資料還不夠。",
      how: "評分是怎麼計算的？", how1: "排位賽以一場三戰兩勝的對戰計為一場，勝率也是整場對戰的勝率。",
      how2: "50分為平均水準。勝率每高1個百分點加4分；選用率高於平均時最多加6分，低於平均時最多減6分。場次較少的英雄，其勝率會向平均值修正。",
      how3: "「冷門強勢」指勝率達到52%以上，但選用率低於平均值60%的英雄。",
      ally: "我方隊伍", enemy: "敵方隊伍", ban: "禁用", me: "我", select: "+ 選擇", slotEmpty: "{team}{i}號位：選擇", slotFull: "{team}{i}號位：移除{name}",
      myPick: "推薦選擇的英雄", reset: "重設", close: "關閉", choose: "選擇英雄",
      pickTrophy: "陣容推薦以排位賽資料為準，請先在上方選擇排位賽段位。", pickWait: "推薦所需的對戰資料仍在收集中，請先查看強度榜。",
      pickMap: "請先在上方選擇遊戲模式和地圖。", pickPart: "未選擇的位置不列入計算，陣容越完整越準確。", pickFull: "相同條件下的預計勝率。",
      mapGood: "在此地圖較強", mapBad: "在此地圖較弱", allyGood: "與{name}搭配良好", allyBad: "與{name}搭配不佳", enemyGood: "對上{name}有優勢", enemyBad: "對上{name}處於劣勢",
      infoNote: "各地圖戰績。點選可開啟該地圖的強度榜。", infoRow: "{mode} 第{r}名 · {n}場", updated: "{view} · {count} · {date} 更新",
      legal: "本內容為非官方內容，未獲得Supercell認可。圖片及遊戲名稱的權利歸Supercell所有。", policy: "Supercell粉絲內容政策"
    }
  };

  // 우선순위: 주소의 ?lang= -> 전에 고른 언어 -> 브라우저 언어 설정 순서 -> 영어
  function detect(search, saved, languages) {
    const codes = [new URLSearchParams(search).get("lang"), saved, ...(languages || [])];
    for (const c of codes) {
      const s = String(c || "").toLowerCase();
      // 대만, 홍콩, 마카오와 Hant 표기는 번체, 나머지 중국어는 간체
      const k = /^zh\b.*-(tw|hk|mo|hant)\b/.test(s) && !s.includes("hans") ? "zh-tw" : s.split("-")[0];
      if (Object.prototype.hasOwnProperty.call(T, k)) return k;
    }
    return "en";
  }
  function text(lang, key, values) {
    return T[lang][key].replace(/\{(\w+)\}/g, (_, k) => values[k]);
  }
  g.I18N = { T, detect, text };
})(typeof window === "undefined" ? globalThis : window);
