# 크립토 퀀트 오픈소스 조사 (2026-11-17)

- 조사 범위: 데이터 수집·저장 / 백테스트 엔진 / 팩터·ML / 전략 구현 / 국내 거래소·운영. 다섯 갈래를 병렬로 조사했다.
- 규모: 약 190개 레포를 조사했다(갈래 간 중복 포함).
- 확인한 것: 모든 레포의 ★·최근 push·라이선스·아카이브 여부를 `gh api`로 직접 확인했다(2026-11-17 기준).
- 제외한 것: `주식 깃허브 오픈 스킬.docx`에 이미 있는 13개(freqtrade, hummingbot, vectorbt, backtrader, ccxt, FinRL, nautilus_trader, TradingAgents, lumibot, py-clob-client, Kronos, skfolio, Vibe-Trading)는 필요할 때만 언급했다.
- **수익률·샤프 수치는 전부 "README 주장"이다. 우리가 직접 돌려 확인한 값이 아니다.**

---

## 1. 기획을 바꿔야 하는 발견

| # | 발견 | 근거 | 조치 |
|---|---|---|---|
| 1 | **OI·롱숏비율 과거 데이터가 있다.** `data.binance.vision/futures/um/daily/metrics/`에 5분 간격으로 들어 있다(sum_open_interest, toptrader L/S, count_long_short_ratio, taker L/S vol ratio) | 직접 내려받아 확인함: BTCUSDT 2021-01-01 파일 577줄. ETH 2020-09-15는 404라 종목마다 시작일이 다르다 | "30일만 → 오늘부터 저장"은 **청산만 해당**한다. OI·L/S는 백필하고, REST로 매일 받는 건 최근 1~2일 보충과 global L/S 비율용이다 |
| 2 | **청산 과거 파일은 없다.** WS `forceOrder`도 **종목당 1초에 최대 1건**만 보낸다(바이낸스 공식 문서) | liquidationSnapshot 404를 확인함 | 청산 팩터는 실제보다 적게 잡힌다는 점을 문서에 적어 둔다. 수집기는 가장 먼저 켠다 |
| 3 | **bookDepth(±1~5% 구간 누적 수량)는 2023-01부터 파일로 있다** | 2023-06-01 파일 200 확인 | 호가 팩터의 과거 대용품이자 우리 수집기 품질을 검증하는 대조군으로 쓴다. 이 덕분에 M6를 앞당길 수 있다 |
| 4 | **오픈소스 vectorbt는 펀딩비를 반영하지 못한다.** 기간별 현금흐름 기능(`cash_earnings`)은 PRO판에만 있다 | 백테스트 조사 결과 | 메인 백테스터는 pandas로 100~150줄을 직접 짠다. 교차검증은 `bt`(CouponPayingSecurity의 cost_long/short에 펀딩 반영)로 한다 |
| 5 | **생존편향 효과가 크다**(README 주장): 살아남은 30종목만 쓰면 XSMOM 샤프 0.68~0.90인데, 상폐를 포함한 PIT 유니버스로는 0.22. 리밸런싱 요일만 바꿔도 0.39~1.24 | ayushk2s/crypto-momentum-survivorship-audit | 상폐 포함 유니버스는 필수다. 리밸런싱 시각 민감도도 보고 항목에 넣는다 |
| 6 | **모멘텀만으로는 결과가 안 나왔다는 보고가 여럿 있다**(README 주장: 20종목 rank IC −0.002, 비용 차감 후 샤프 −0.01. Robot Wealth는 10일 모멘텀이 약한 역방향이라고 서술) | DunithDeSilva, Robot Wealth | "가격만"이 약하게 나와도 이상한 결과가 아니다. 오히려 "가격만 vs +파생" 비교의 근거가 된다 |
| 7 | 바이낸스 테스트넷은 **Demo Trading**으로 바뀌었다. ccxt는 `enable_demo_trading(True)`, 키는 demo.binance.com에서 받는다 | ccxt 소스 확인. 공식 FAQ 원문은 미확인 | M7 계정 경로를 수정한다 |
| 8 | 크립토는 **연율화를 365일로** 해야 한다(quantstats 기본값은 252) | 공통 지적 | 리포트 코드에 고정한다 |

---

## 2. 마일스톤별 추천 (바로 쓸 것 위주)

| 마일스톤 | 바로 사용 | 코드 참고 |
|---|---|---|
| **M1 수집기** | `binance/binance-public-data`(원천)<br>`lostleaf/binance-datatool`: 백필과 증분 동기화, SHA256 검증. Windows에서는 aria2 필요<br>`binance/binance-connector-python`: 공식 SDK. REST로 OI·L/S·exchangeInfo 수집<br>`websockets`: 청산·depth20 수집기는 직접 짠다<br>`pandera`: 수집 직후 데이터 검증<br>`healthchecks`: 크론이 아예 안 돈 경우 감지 | `unicorn-binance-websocket-api`: 재연결 처리<br>`rogertan1977/fusetrace`: 청산 캐스케이드 탐지 뼈대<br>`terrylica/binance-futures-availability`: 유니버스 대조용, ★1<br>`RigpaLabs/fathom`: 1분 호가 피처 스키마<br>`hgnx/binance-liquidation-tracker` |
| **M2 패널+가격 팩터** | `wukan1986/polars_ta`: ts_*, cs_rank 연산자<br>`alphalens-reloaded`: 원본 alphalens는 2024년에 멈춤<br>Robot Wealth `quantifying-combining-alphas`: 바이낸스 무기한선물 일봉과 펀딩 CSV, IC 분석과 결합까지 | `Natalie2337/replication-crypto-risk-factors`: LTW 3팩터 재현. ★0이라 원 논문 표와 대조할 것<br>`chickenopoulos/crypto-factors`: 생존편향 없는 유니버스<br>`qniequn-boop/open-crypto-factor-research`: OHLC 스프레드 추정, 다중검정 기록<br>`warren618/AlphaForge`: rolling IC, FDR, Newey-West 평가기 |
| **M3 파생 팩터** | data.binance.vision `metrics`와 `fundingRate` | `jesusgraterol/binance-futures-dataset-builder`<br>Robot Wealth carry 피처: 24시간 펀딩 정규화 |
| **M4 백테스트** | **직접 짠 pandas 엔진**(펀딩 포함)<br>`pmorissette/bt`: 교차검증<br>`quantstats`(periods=365)<br>`pyfolio-reloaded`<br>`empyrical-reloaded` | `QuantConnect/Lean`: 실제 펀딩 정산 모델. 가장 엄밀하지만 무겁다<br>`quantrocket-llc/moonshot`: 우리 설계와 같은 가중치 DataFrame 구조<br>`OctopusTakopi/crypto-trend-following`: 788종목 PIT, 펀딩 반영, 결정론적 재현<br>`carlosbarredo/qinvia-...`: 비용 민감도 연구의 모범 |
| **M5 이벤트 전략** | — | 청산: `fusetrace`, Hummingbot의 Liquidation Sniper V2 글<br>캐리: `AHA-HH/optimising-funding-rate-arbitrage`(18개월 데이터 동봉, 임계값 변형 비교), `c9s/bbgo` xfunding(AGPL이라 로직만 참고)<br>거래소 간 펀딩: `counterfactual5/funding-arb`(HL 1h vs CEX 8h 정산 주기 차이 문서), hummingbot `v2_funding_rate_arb.py`, `crypto-crawler/FundingRate`(다거래소 펀딩 스냅샷 데이터)<br>상장 이벤트: `EthanMartinez11/binance-new-listings-short`<br>언락: `tokenomist-cli`(유료 키 여부 확인 필요) |
| **M6 호가 팩터** | `nkaz001/hftbacktest`: OBI 예제 노트북과 바이낸스 USDM 데이터 변환기 | `nkaz001/algotrading-example`: OBI IC<br>`kailiu0712/...`: microprice, 다층 imbalance<br>`nyanp/optiver-realized-volatility-prediction`: WAP, 스프레드 피처<br>`beatzxbt/mm-toolbox` |
| **M7 페이퍼→실전** | ccxt Demo Trading과 직접 짠 일일 리밸런싱 스크립트<br>`python-dotenv` 또는 기존 `env_loader`<br>기존 텔레그램 봇 | `gbeced/basana`: 경량 이벤트 엔진<br>`robcarver17/pysystemtrade`: carry와 변동성 타기팅<br>포지션 대조와 킬스위치는 맞는 라이브러리가 없어 함수 하나를 직접 짠다 |
| 통계 검증 | `eslazarev/purged-cross-validation`(ML 단계)<br>statsmodels HAC | `baobach/mlfinpy`: mlfinlab 대체<br>`stefan-jansen/machine-learning-for-trading`: LightGBM 순위 모델 |

### 계획에 없었지만 추가할 만한 피처
- **Corwin-Schultz / Abdi-Ranaldo 스프레드 추정**: OHLC만으로 계산한다. 호가 이력이 없는 2019~2022 구간에도 유동성 팩터를 만들 수 있어 "+호가" 열의 대조군이 된다.
- **20일 신고가 근접도(breakout)**: Robot Wealth 노트북에 있다.
- **회전율 변동성(turnover volatility)**.
- **bookDepth ±1~5% 누적 수량 불균형**: 2023년부터 파일로 받을 수 있다.
- **top trader L/S 비율과 전체 계정 L/S 비율의 괴리**: metrics 파일에 둘 다 있다.

---

## 3. 쓰지 말 것 / 주의

- **사칭·복제 레포**: `bigmacman1129/btc-arbitrage-trading-bot`(★173)은 mammuth의 레포를 복제하고 텔레그램 연락처를 끼워 넣었다. `StasonNoder`, `kenny1st/crypto-arbitrage-bot`은 생성 당일에 별이 30~46개다. `awesome-crypto-trading-bot-2` 복제 포크들(verixiaapps, KravitzMC, Sweetieprovider385, affl123)은 **클론하거나 실행하지 말 것**.
- **키·지갑**: `bithumb-ai-trade-kit`에는 출금 기능이 있다. DEX와 Hyperliquid 봇 다수는 지갑 개인키를 요구한다. `trader-going/tradingview-webhook-bot`은 ngrok으로 포트를 외부에 노출한다. 우리 원칙은 출금 권한 없는 키와 IP 화이트리스트다.
- **백테스트에서 펀딩을 0으로 처리하는 엔진**: jesse(백테스트 중 funding_rate=0), qlib(롱온리 주식 중심), backtesting.py(단일 종목, AGPL).
- **버려졌거나 대체된 것**: binance-futures-connector-python(deprecated), python-binance(WS 재연결 이슈), collect-binancefutures, coinglass-api(2023), mlfinlab 공개판, 원본 alphalens·pyfolio·zipline, catalyst, blankly, AutoTrader, pybithumb(구 v1 API), pandas-ta 원본(현재 GitHub에서 404).
- **과적합 함정**: alphagen, AlphaForge(AAAI), alpha-gfn, RD-Agent 같은 RL·GP·LLM 수식 마이닝, tsfresh 대량 피처, Alpha101/191 전수 검정. 종목 50개짜리 일봉에서는 다중검정 문제를 피하기 어렵다. 쓴다면 탐색 횟수를 기록하고 FDR이나 Deflated Sharpe로 보정한다.
- **용도가 다른 것**: NostalgiaForInfinity와 freqtrade-strategies(단일 종목 TA, 과최적화), OctoBot, Superalgos(자체 토큰 생태계), passivbot(그리드), DeepLOB 계열(초 단위 예측).

---

## 4. 갈래별 전체 목록

판정 기호: ✅ 바로 사용 · 📖 코드 참고 · ✗ 패스

### 4-1. 데이터 수집·저장
| 레포 | ★ | 최근 | 판정 | 메모 |
|---|---|---|---|---|
| binance/binance-public-data | 2572 | 26-10 | ✅ | data.binance.vision 원천과 명세 |
| lostleaf/binance-datatool | 148 | 26-11 | ✅ | 백필과 증분 동기화, 체크섬 검증, aria2 |
| binance/binance-connector-python | 2963 | 26-11 | ✅ | 공식 모듈형 SDK |
| python-websockets/websockets | 5745 | 26-11 | ✅ | WS 수집기 기반 |
| terrylica/binance-futures-availability | 1 | 26-11 | ✅(대조) | 상장 기간 DB, 거래량 순위 Parquet |
| duckdb / polars | 43k / 40k | 26-11 | ✅ | 이미 스택에 있음 |
| unionai-oss/pandera | 4527 | 26-11 | ✅ | 스키마·결측 검증 |
| oliver-zehentleitner/unicorn-binance-websocket-api | 739 | 26-10 | ✅/대안 | 자동 재연결, 24시간 끊김 처리 |
| aoki-h-jp/binance-bulk-downloader | 76 | 25-01 | 📖 | datatool 대안 |
| bmoscon/cryptofeed | 3036 | 26-11 | 📖 | 다거래소. Python 3.13+, Parquet 백엔드 없음 |
| bmoscon/cryptostore | 419 | 26-11 | 📖 | Docker 상시 수집 |
| unicorn-binance-local-depth-cache | 55 | 26-10 | 📖 | 전체 L2 동기화(나중에) |
| Balleing/crypto-l2-capture | 0 | 26-11 | 📖 | 연속성 검사, halt 로직 |
| nkaz001/hftbacktest (collector) | 5090 | 25-12 | 📖 | 원본 WS 기록 형식 |
| Crypto-toolbox/HFT-Orderbook | 1391 | 26-11 | 📖 | LOB 자료구조 |
| RigpaLabs/fathom | 11 | 26-08 | 📖 | 64열짜리 1초 스냅샷 스키마 |
| Mattbusel/crypto-orderbook | 5 | 26-11 | 📖 | 동기화 알고리즘 |
| hgnx/binance-liquidation-tracker | 45 | 23-07 | 📖 | 청산 수집 100줄 예제 |
| tardis-dev/tardis-python | 149 | 26-10 | 📖 | 유료(매월 1일치 무료) |
| tardis-machine, crypto-lake/lake-api | 313 / 75 | — | ✗ | 유료 |
| python-binance, binance-futures-connector-python | 7226 / 1240 | — | ✗ | 재연결 이슈 / deprecated |
| stas-prokopiev/binance_historical_data, lancechua/… | 162 / 3 | 24~25 | ✗ | 정체 |
| collect-binancefutures, sieblyio/orderbooks | 111 / 164 | — | ✗ | 이전됨 / Node |
| kukapay/crypto-liquidations-mcp, py-liquidation-map | 8 / 134 | — | ✗ | 저장 안 함 / 시각화용 |
| questdb, py-questdb-client, ArcticDB, timescaledb, pystore, binge | — | — | ✗(나중) | 지금 규모에서는 Parquet+DuckDB로 충분 |
| coinglass-api, coinglass-python, coinalyze | 69 / 3 / 5 | — | ✗ | 구버전 / 유료 / 교차검증용 |
| xeronsh/coinglass-decrypt | 17 | 26-10 | ✗ | 스크래핑, 약관 위반 소지 |

### 4-2. 백테스트·실행 엔진
| 레포 | ★ | 최근 | 판정 | 크로스섹션/펀딩/숏 | 메모 |
|---|---|---|---|---|---|
| ranaroussi/quantstats | 7.9k | 26-11 | ✅ | 리포트 | periods=365 |
| pyfolio-reloaded / empyrical-reloaded | 624 / 133 | 26-11 | ✅ | 리포트 | 회전율, 레짐별 지표 |
| alphalens-reloaded | 689 | 26-10 | ✅ | 팩터 | HAC는 별도 |
| pmorissette/bt | 3.0k | 26-11 | ✅(검증) | ✅/△/✅ | cost_long/short로 펀딩 반영 |
| QuantConnect/Lean | 22.6k | 26-11 | 📖(교차검증) | ✅/✅/✅ | 실제 펀딩 정산, 무거움 |
| pmorissette/ffn | 2.7k | 26-11 | 📖 | — | 지표 |
| MathisWellmann/lfest-rs | 83 | 26-11 | 📖 | ❌/✅/✅ | Rust, 펀딩 정산 |
| alphabench/raptorbt | 58 | 26-09 | 📖 | ✅/❌/✅ | 팩터 패널, rank-IC |
| ml4t/backtest | 47 | 26-11 | 📖 | ✅/?/✅ | 슬리피지 모델 |
| nikkisora/PolarBT | 13 | 26-03 | 📖 | ✅/△/✅ | borrow cost |
| edtechre/pybroker | 3.7k | 26-11 | 📖 | ✅/❌/✅ | ML 로테이션 |
| quantrocket-llc/moonshot | 299 | 26-10 | 📖 | ✅/❌/✅ | 가중치 DataFrame 설계 |
| robcarver17/pysystemtrade | 3.6k | 26-11 | 📖 | ✅/△/✅ | carry, 변동성 타기팅 |
| gbeced/basana | 879 | 26-11 | 📖 | △ | 경량 이벤트 엔진 |
| baobach/mlfinpy, sam31415/timeseriescv | 92 / 290 | — | 📖 | 검증 | purged CV |
| jesse-ai/jesse | 8.8k | 26-11 | ✗ | ❌/❌/✅ | 백테스트 중 펀딩 0 |
| kernc/backtesting.py | 9.3k | 26-08 | ✗ | 단일 종목, AGPL |
| zipline-reloaded / zipline | 2.0k / 20.2k | — | ✗ | 주식 캘린더 / 방치 |
| hftbacktest | 5.1k | 25-12 | ✗(일봉) | M6에서 사용 |
| barter-rs, polars_backtest_extension, qstrader | — | — | ✗ | 펀딩 없음 / 라이선스 불명 / 정체 |
| microsoft/qlib | 50k | 26-11 | ✗ | 롱온리 주식 중심 |
| passivbot, OctoBot, Superalgos, trading-strategy, pfund, quantoxide, hyperliquid-backtest, catalyst, blankly, AutoTrader, rqalpha, vnpy, tensortrade, finmarketpy, quantstats_lumi, pyfolio(원본), mlfinlab, RiskLabAI, Riskfolio/PyPortfolioOpt | — | — | ✗ | 용도가 다르거나 방치 |

### 4-3. 팩터·ML 리서치
| 레포 | ★ | 최근 | 판정 | 메모 |
|---|---|---|---|---|
| Robot-Wealth/trader-tales (r-quant-recipes) | 103 | 25-10 | ✅ | carry·모멘텀·breakout IC와 결합, R, CSV 포함 |
| wukan1986/polars_ta | 271 | 26-10 | ✅ | WorldQuant 연산자 |
| xgboosted/pandas-ta-classic | 491 | 26-11 | ✅(필요할 때) | pandas-ta 대체 |
| eslazarev/purged-cross-validation | 66 | 26-11 | ✅(ML 단계) | CPCV |
| Natalie2337/replication-crypto-risk-factors | 0 | 26-08 | 📖 | LTW 재현, 대조 필수 |
| Robot-Wealth/stat-arb-book | 15 | 24-03 | 📖 | 비용과 회전율 |
| qniequn-boop/open-crypto-factor-research | 1 | 26-09 | 📖 | 스프레드 추정, 다중검정 원장 |
| chickenopoulos/crypto-factors | 1 | 25-12 | 📖 | PIT 유니버스 템플릿 |
| DunithDeSilvaProjects/crypto-momentum-research-engine | 0 | 26-10 | 📖 | 결과 없음(null) 기준선 |
| warren618/AlphaForge | 39 | 26-04 | 📖 | IC·FDR·Newey-West 평가기 |
| jesusgraterol/binance-futures-dataset-builder | 12 | 23-11 | 📖 | 파생 데이터 수집 |
| yli188/WorldQuant_alpha101_code, popbo/alphas | 883 / 605 | — | 📖 | Alpha101/191(전수 검정 금지) |
| wukan1986/expr_codegen, alpha_examples | 151 / 98 | 26 | 📖 | 수식으로 팩터 선언 |
| stefan-jansen/machine-learning-for-trading | 21.8k | 26-11 | 📖 | LightGBM 순위 모델 |
| kailiu0712/5-min Crypto HFT | 0 | 26-04 | 📖 | microprice, 다층 imbalance |
| nyanp/optiver-realized-volatility-prediction | 28 | 21-09 | 📖 | 호가 기반 RV 피처 |
| microsoft/qlib | 50k | 26-11 | 📖 | Alpha158 연산자만 참고 |
| alphagen, DulyHao/AlphaForge, alpha-gfn, AlphaAgent, QuantaAlpha, RD-Agent, gplearn | — | — | ✗ | 과적합 위험 |
| matthias-wyss/crypto-carry, hambalah/spot-vs-funding, andrewlfc7/crypto-factor-model, qlib-crypto 포크들 | — | — | ✗ | 중복, 얕음 |
| ta, TA-Lib, tsfresh | — | — | ✗ | 중복, 피처 폭발 |
| DeepLOB, translob, lob-deep-learning, LOBCAST, LOBFrame | — | — | ✗ | 초 단위 예측(LOBFrame의 "예측 정확도 ≠ 거래 가능성" 논점은 읽을 만함) |
| nimashahbazi/optiver-trading-close, G-Research 참가 노트북들 | — | — | ✗ | 상위 솔루션 코드는 GitHub에서 찾지 못함 |

### 4-4. 전략 구현
| 분류 | 레포 | ★ | 최근 | 판정 | 메모 |
|---|---|---|---|---|---|
| 모멘텀 | ayushk2s/crypto-momentum-survivorship-audit | 0 | 26-11 | 📖(1순위) | 상폐 포함 892종목, 실제 펀딩, 생존편향 효과 |
| 모멘텀 | OctopusTakopi/crypto-trend-following | 35 | 26-08 | ✅(프레임) | 788종목 PIT, 펀딩, `make backtest` 재현 |
| 모멘텀 | Robot-Wealth (carry+momentum 결합) | 103 | 25-10 | 📖 | 메인 롱숏에 carry를 결합하는 설계 |
| 레짐 | tianchen95hk/TideSwitch | 2 | 26-03 | 📖 | 4상태 레짐 알파 전환 |
| 레짐 | hidden-regime/hidden-regime | 9 | 25-11 | 📖 | HMM. hmmlearn을 직접 써도 된다 |
| 펀딩 | AHA-HH/optimising-funding-rate-arbitrage | 7 | 26-11 | 📖 | 데이터 포함, 임계값 비교 |
| 펀딩 | counterfactual5/funding-arb | 12 | 26-11 | 📖 | cross-interval 문서 |
| 펀딩 | hummingbot v2_funding_rate_arb.py | — | 활발 | 📖 | 진입·손절 파라미터 |
| 펀딩 | c9s/bbgo xfunding(v2), xpremium, xgap | 1678 | 26-11 | 📖 | AGPL, 로직만 참고 |
| 펀딩 | crypto-crawler/FundingRate | 11 | 26-11 | ✅(데이터) | 다거래소 펀딩 스냅샷 |
| 펀딩 | jackeycui7/neg-funding-backtest | 0 | 26-10 | 📖(가볍게) | 음수 펀딩 |
| 청산 | rogertan1977/fusetrace | 3 | 26-11 | 📖(우선) | 60초 롤링 캐스케이드 탐지, 재생 |
| 청산 | ChadThackray/binance-liquidations-2022 | 3 | 24-06 | 📖 | 파싱 예시 |
| 통계차익 | hudson-and-thames/arbitragelab + research | 708 / 164 | 24-05 | 📖 | 공적분, OU, Kalman |
| 통계차익 | carlosbarredo/qinvia-...-residual-reversion | 1 | 26-09 | 📖(우선) | 비용 민감도. README 주장: 3.5bp 비용에서 샤프가 음수로 바뀜 |
| 통계차익 | hummingbot stat_arb.py | — | 활발 | 📖 | 실행 템플릿 |
| 마켓메이킹 | nkaz001/hftbacktest | 5090 | 25-12 | ✅ | OBI, GLFT, Basis 노트북 |
| 마켓메이킹 | hummingbot/quants-lab, pmm_dynamic, dman_maker_v2 | 307 | 25-11 | 📖 | 하밍봇으로 실매매할 때만 |
| 마켓메이킹 | fedecaccia/avellaneda-stoikov, mm-toolbox | 742 / 264 | — | 📖 | AS 공식, 실시간 유틸 |
| 이벤트 | EthanMartinez11/binance-new-listings-short | 0 | 26-03 | 📖 | onboardDate 기반 상장 숏 |
| 이벤트 | tokenomist-ai/tokenomist-cli | 25 | 26-11 | 📖 | 언락 일정 |
| 차익 | hummingbot arbitrage_controller, xemm | — | 활발 | 📖 | 두 다리 동시 체결 |
| 패스 | aoki-h-jp/funding-rate-arbitrage, R1cK-ChaN, 50shadesofgwei(개인키), pendle crossex, 스크리너류, DEX 델타중립 봇들, hgnx(무라이선스), liquidation-hunter, Varshan0(DeFi), CryptoGnome(레퍼럴), mammuth 차익봇, 김프 대시보드류, DuarteAbracos 외 stat-arb 개인 레포, lamres(catalyst), Avellaneda 재현(무라이선스), market-maker-rs, HFTFramework, alpacahq/example-hftish, 상장 스나이핑 봇, NostalgiaForInfinity, freqtrade-strategies, 전략 덤프 | | | ✗ | |

### 4-5. 국내 거래소·운영
| 분류 | 레포 | ★ | 최근 | 판정 | 메모 |
|---|---|---|---|---|---|
| 업비트 | upbit-official/upbit-sdk-python | 91 | 26-10 | ✅ | 공식 SDK, REST·WS, async |
| 업비트 | sharebook-kr/pyupbit | 571 | 24-06 | ✅(데이터만) | get_ohlcv |
| 업비트 | uJhin/python-upbit-client | 49 | 26-01 | 📖 | Remaining-Req 처리 |
| 업비트 | upbit-official/upbit-agent-skills | 38 | 26-09 | 📖 | 라이선스 없음 |
| 빗썸 | youtube-jocoding/python-bithumb | 14 | 25-06 | ✅ | API 2.0 JWT. 대회에 나가면 1순위 |
| 빗썸 | bithumb-official/bithumb-ai-trade-kit | 6 | 26-06 | 📖⚠️ | 출금 기능 포함 |
| 국내 퀀트 | sharebook-kr/book-cryptocurrency, arbitrage, bybit-bot-vb | 175 / 16 / 15 | 22 | 📖 | 학습용, 김프 수집 뼈대 |
| 김프·공지 | Taekhyang/MultiExchangesArbitrageMonitor, C4NU/KimpBot, kr-crypto-intelligence, danieluhm2004/chaingram | 11 / 7 / 2 / 9 | — | 📖 | 김프 정의 비교, 상장·상폐 공지 이벤트 |
| 운영 | healthchecks/healthchecks | 10.5k | 26-11 | ✅ | 성공할 때마다 핑. 크론이 안 돌면 알림 |
| 운영 | rahiel/telegram-send | 1k | 26-05 | ✅ | 또는 기존 봇에 requests.post |
| 운영 | python-dotenv | 8.9k | 26-11 | ✅ | 또는 기존 env_loader |
| 운영 | apscheduler, uptime-kuma, python-telegram-bot, sops, questdb 템플릿 | — | — | 📖 | 필요해지면 |
| 운영 | Erfaniaa/binance-futures-trading-bot, Melelery/c-binance-future-quant | 411 / 865 | — | 📖 | 텔레그램·주문 루프 / 저비용 구조 |
| 운영 | prefect, dagster, apprise, solie, Hephyrius, binance-public-data-downloader | — | — | ✗ | 과하거나 중복 |
| 패스 | pybithumb(v1), gpt-bitcoin, upbit_bot, upbit-trader, kimchi-premium, kafka-bitcoin-stream, tradingview-webhook-bot(포트 노출) | | | ✗ | |
| 목록 | awesome-quant(wilsonfreitas, thuquant), awesome-systematic-trading, best-of-algorithmic-trading, awesome-crypto-trading-bots, Awesome-Quant-ML-Trading | | | 📖 | 추가 탐색용 |
| 목록에서 추가 | tubexchat/binance_tradingbot_rocky(📖), OctoBot·Superalgos·opentrader·Haehnchen·Krypto·Crypto-Signal·StockSharp·crypto-crawler-rs·zenbot·gekko(✗) | | | | |

---

## 5. 운영 메모

- **스케줄러**: Windows는 작업 스케줄러에 `python collect.py || 텔레그램 전송`을 건다. VPS로 옮기면 cron을 쓴다. Oracle 무료 티어는 ARM 인스턴스라 pip 휠이 호환되는지 먼저 확인한다.
- **알림은 두 겹으로**: 실패하면 텔레그램, 성공하면 healthchecks에 핑을 보낸다. PC가 꺼진 경우는 healthchecks 쪽에서 잡힌다.
- **키 관리**: 출금 권한 끄기, IP 화이트리스트(VPS는 고정 IP 필요), 선물 권한만, `.env` 파일 권한은 600, git 커밋 금지.
- **업비트·빗썸 레이트리밋**: 제3자 블로그 기준이라 미검증이다. 업비트는 시세 약 초당 10회, 주문 초당 8회다. 빗썸 2.0은 주문 약 초당 10회이고 잔여 요청 헤더 규격이 불명확하다. 숫자는 공식 문서로 다시 확인한다.
- **조사 한계**: GitHub 검색 API 분당 한도에 여러 번 걸려 일부 키워드는 웹 검색으로 대신했다. 별이 적은 소형 레포는 일부 빠졌을 수 있다. Kaggle 상위 솔루션 코드는 GitHub에서 확인하지 못했다.
