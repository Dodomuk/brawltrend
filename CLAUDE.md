# 브롤트렌드 (brawltrend)

브롤스타즈 맵별 브롤러 티어 사이트. 참고 모델은 lol.ps/statistics.
1차 목표: 공개 도메인에서 실제 유저가 쓰게 한다. 2차 목표: 광고 수익.
사용자와는 한국어로 대화한다. 실행 방법은 README.md에 있다.

## 정해진 것
- 정적 사이트. `collector.py` -> `battles.db` -> `build.py` -> `site/data.js`. 웹 서버를 두지 않는다.
- 이름에 brawl을 쓴다(사용자 결정, 상표 위험을 알고 있음). brawl 없는 예비 도메인도 함께 둔다.
- 유료 기능 금지, 광고만. 화면 아래 비공식 고지를 유지한다. Supercell 이미지는 수정하지 않는다.
- 첫 화면은 맵별 티어표, 조합 추천은 두 번째 탭.
- 도메인은 brawltrend.com (2026-12-28 기준 미등록 확인, 구매 여부는 사용자에게 확인). brawltier.com은 남의 서비스다.
- 배포는 Cloudflare Pages(정적, 무료). SageMaker 실시간 엔드포인트처럼 켜 둔 시간만큼 과금되는 것은 쓰지 않는다.

## ML 방향
- 주력은 조합 추천이 아니라 티어표 정확도다. 적은 표본 추정(다른 맵, 비슷한 맵, 이전 패치 활용)과 실력 보정 승률.
- 로지스틱 회귀 계열을 우선하고 XGBoost는 비교용으로만 쓴다.
- 이번 주 데이터로 만든 값이 다음 주 승률을 얼마나 맞히는지로 평가한다. 지금의 보정 승률보다 확실히 나을 때만 적용한다.
- 출시는 ML 없이 먼저 한다.

## 경쟁 사이트
- brawlstats.org(브롤메타, 한국어): 솔로 경쟁전 맵별 티어, 밴픽, 패치 전후 승률 변화.
- brawltier.com(영어): 트로피전 맵별 티어.
- 노리는 차이: 한국어 + 날짜별 추이 + 실력 보정.
- API 키는 환경 변수 `BRAWL_API_TOKEN`으로만 받는다. `battles.db`는 유저 태그가 있어 커밋하지 않는다.

## 현재 상태
- 실제 API로는 아직 한 번도 실행하지 않았다. 화면의 수치는 전부 `demo_data.py`의 가짜 데이터다.
- XGBoost 학습 경로는 미검증(테스트가 건너뛰어짐). 맥에서 설치 후 `pytest`로 확인한다.

## API에서 확인한 것
- 전투 기록은 유저당 최근 25경기뿐이다. 놓친 과거는 다시 받을 수 없다.
- `battle.type`: `soloRanked`, `teamRanked` = 경쟁전. `ranked` = 트로피전(이름 주의, 유저 제작 맵도 섞일 수 있음).
- 패치 버전과 밴 정보는 없다. 패치는 `battleTime`과 직접 관리하는 패치 날짜표로 나눈다.
- 한글 문구: https://api.brawlapi.com/game/localization/kr (내용은 미확인). 맵 정의: /game/csv_logic/locations
- /game/csv_logic/ranked_locations 는 18개뿐이라 현재 경쟁전 24개 맵과 맞지 않는다. 쓰지 않는다.

## 할 일 (순서대로)
1. 본격 수집 전: 경기 행에 스타 플레이어의 브롤러, 경기 시간, 참가자별 트로피/랭크 값을 함께 저장한다.
   나중에 추가하면 이전 경기에는 채울 수 없다. 실제 응답을 먼저 보고 필드를 정한다.
2. 10분 수집 후 확인: 중복 저장 여부, type별 경기 수, 경쟁전 맵이 아래 24개와 맞는지.
3. 경쟁전/트로피전 전환. 티어표를 type별로 따로 만든다. 섞어서 집계하지 않는다.
   경쟁전 맵 목록은 최근 7일 경쟁전에서 나온 맵으로 자동 결정한다(소수 표본 제외).
   트로피전에서는 유저 제작 맵을 뺀다. 지금 수집기는 3대3만 저장하므로 쇼다운과 5대5는 별도 과제다.
4. 한글 이름: localization/kr에서 맵과 브롤러 이름을 만들어 `site/names_ko.js`를 채운다.
5. 추이 그래프: 브롤러 상세에 승률, 픽률, 티어 점수. lol.ps처럼 날짜별 선 그래프에 패치 날짜 세로선을 긋는다.
   `patches.json`(날짜, 이름)을 직접 관리한다. 맵별은 표본이 적으므로 패치별 또는 주별로 묶고 판수를 함께 표시한다.
   날짜별 집계는 별도 테이블에 저장해 원본 경기를 지워도 남게 한다.
6. 예시 데이터의 맵을 아래 24개로 교체한다(Backyard Bowl, Goldarm Gulch는 현재 경쟁전 맵이 아님).
7. 맵마다 주소가 있는 페이지를 만들어 검색에 노출한다. 도메인 연결, 개인정보처리방침, 광고 순으로 진행한다.

## 2026년 12월 경쟁전 맵 (외부 가이드 기준, 수집 데이터로 재확인)
- 젬 그랩: Double Swoosh, Gem Fort, Hard Rock Mine, Undermine
- 브롤 볼: Center Stage, Pinball Dreams, Sneaky Fields, Triple Dribble
- 녹아웃: Belle's Rock, Flaring Phoenix, New Horizons, Out in the Open
- 핫 존: Dueling Beetles, Open Business, Parallel Plays, Ring of Fire
- 하이스트: Bridge Too Far, Hot Potato, Kaboom Canyon, Safe Zone
- 바운티: Dry Season, Hideout, Layer Cake, Shooting Star
