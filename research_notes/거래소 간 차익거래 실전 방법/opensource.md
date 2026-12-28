# 거래소 간 크립토 차익거래 오픈소스 구현 — 소스코드 수준 조사 (2026-11-29)

> 조사 방법: `gh api`·raw.githubusercontent.com 으로 원본 파일을 스크래치패드에 내려받아 읽음(코드 실행 없음, 사용자 프로젝트에 clone 없음).
> 줄 번호는 조사 시점 HEAD(hummingbot master, 2026-11-27 push) 기준. 별·라이선스·최근 push 는 `gh api repos/...` 값(2026-11-29 조회).
> "코드에서 확인 못 함" = 해당 저장소 코드에서 그 기능을 찾지 못했다는 뜻.

## 1. Hummingbot — XEMM V1, V2 XEMM executor·xemm_multiple_levels·arbitrage_controller·v2_funding_rate_arb 의 정확한 로직

### Takeaway
Hummingbot XEMM은 "테이커 거래소에서 내 주문 수량만큼 호가를 긁었을 때의 VWAP(V1) 또는 quote price(V2)에 min_profitability를 붙여 메이커 가격을 정하고, 메이커가 체결되면 테이커에 시장가로 헤지"하는 구조다. V1은 거래소 수수료를 수익성 계산에 넣지 않고(가스비만) 사용자가 min_profitability에 수수료를 포함해야 하고, V2 executor는 maker+taker 수수료를 tx_cost_pct로 빼지만 **부분 체결은 헤지하지 않고 메이커 주문이 완전히 체결된 뒤에만 테이커 시장가 1회**로 헤지한다. 공개된 실적(라이브 손익·수수료 차감 백테스트)은 저장소에 없다.

### Cited Findings
**저장소 메타**: hummingbot/hummingbot ★21,424, Apache-2.0, 최근 push 2026-11-27. XEMM V1 파일 최근 커밋 2025-11-10, V2 xemm_executor 최근 커밋 2026-08-04 — [repo](https://github.com/hummingbot/hummingbot)

**V1 `cross_exchange_market_making.py` (1,803줄)** — [source](https://github.com/hummingbot/hummingbot/blob/master/hummingbot/strategy/cross_exchange_market_making/cross_exchange_market_making.py)
- 스프레드 정의: 메이커 가격 = 테이커 쪽 **VWAP(내 주문 수량 기준)** 에서 역산. 메이커 매수(테이커 매도)면 `taker_price = get_vwap_for_volume(taker_pair, False, size)` → `maker_price = taker_price / (1 + min_profitability)`, 메이커 매도면 `maker_price = taker_price * (1 + min_profitability)` (L1130–1251, 핵심 L1190·L1235). mid가 아니라 반대편 호가를 수량만큼 걸은 체결가 기준.
- `adjust_order_enabled=True`(기본)이면 메이커 bid를 "현재 최우선 bid + 1틱" 이하로 끌어내리고, ask는 "최우선 ask − 1틱" 이상으로 올림 — 즉 필요 이상으로 공격적인 가격을 내지 않음(L1194–1199, L1238–1243). 가격은 매수 floor·매도 ceil로 틱 반올림해 수익성 보장(L1203, L1249).
- 취소 조건 `check_if_still_profitable` (L1401–1500): 현재 헤지 가격(`calculate_effective_hedging_price`, 남은 수량 기준)으로 다시 계산해 `is_buy and current_hedging_price < order_price*(1+cancel_order_threshold)` 또는 매도 대칭 조건, 또는 `pl < 0` 이면 취소(L1487–1489). active 모드에서 cancel_order_threshold = min_profitability, passive 모드는 별도 `cancel_order_threshold`(기본 5%) 사용(L1423–1425, config L144–185).
- **수수료**: P/L 계산에 들어가는 비용은 게이트웨이(DEX) 거래의 `network_transaction_fee`(가스)뿐이고 CEX 거래 수수료는 수익성 체크에 코드상 들어가지 않음(L1436–1486). → CEX 간 사용 시 min_profitability 자체에 maker+taker 수수료를 포함해야 함(추론, 아래 Inferences).
- 가격 드리프트 재호가: `check_if_price_has_drifted`(L791–826)는 새로 계산한 제안가가 기존 주문가와 **1틱이라도 다르면** 취소 후 재주문. 이를 `anti_hysteresis_duration`(기본 60초) 타이머로 묶어 같은 페어에서 60초에 한 번만 조정(L503–545, config L240).
- 사이즈: `order_amount` 고정값 또는 `order_size_portfolio_ratio_limit`(기본 16.67%) × 메이커 포트폴리오 가치(L1006–1032); 실제 수량은 `min(maker_balance, taker_balance, size)`로 제한하며 테이커 잔고에 `order_size_taker_balance_factor`(기본 99.5%) 곱함(L1065–1126, config L256·L265). `order_size_taker_volume_factor`(기본 25%) — 테이커 호가 물량의 일정 비율 이하로 사이즈 제한(config L247). `top_depth_tolerance`(기본 0)로 최우선 호가의 소량 주문 무시(L1336–1349).
- 헤지: 메이커 체결 이벤트(`did_fill_order`, L627–) → `check_and_hedge_orders`(L827–) 에서 테이커에 헤지. 헤지 가격은 `get_price_for_volume` × (1 ∓ `slippage_buffer`, 기본 5%)의 공격적 지정가(L852–876, L914–958) — 사실상 슬리피지 상한이 있는 테이커 주문. **부분 체결도 헤지** 대상(체결 이벤트마다 누적 처리).
- 리스크: 테이커 주문이 미완료면 새 메이커 주문을 내지 않음(`has_active_taker_order`, L471, L551–552). 재고 상한·시간 스톱·일일 손실 한도는 코드에서 확인 못 함.

**V2 `xemm_executor.py` (351줄) + `data_types.py`** — [source](https://github.com/hummingbot/hummingbot/blob/master/hummingbot/strategy_v2/executors/xemm_executor/xemm_executor.py)
- 설정: `min_profitability ≤ target_profitability ≤ max_profitability` 밴드 강제(data_types 검증기).
- 가격: 테이커 `get_quote_price(pair, is_buy, order_amount)`(호가 걸은 결과가, L190–192) → 테이커 매수(메이커 매도)일 때 `maker_target = taker_price / (1 − target − tx_cost_pct)`, 테이커 매도일 때 `taker_price / (1 + target + tx_cost_pct)` (L130–137).
- 수수료: `tx_cost = taker_fee(MARKET) + maker_fee(LIMIT)` 를 거래소 `get_fee`로 계산, `tx_cost_pct = tx_cost / order_amount` (L139–161) — maker·taker 수수료 모두 반영. 펀딩은 미반영(코드에서 확인 못 함).
- 재호가: 매 tick(`update_interval` 기본 1.0초, L45) 현재 수익성 − tx_cost_pct 가 min 미만이거나 **max 초과**면 취소, 다음 루프에서 target 가격으로 재주문(L210–219). 즉 1초 폴링 기반.
- 헤지: `process_order_completed_event`에서 메이커 주문 **완전 체결 시에만** 테이커 MARKET 주문 1회(L253–269). 부분 체결 중간 헤지 코드는 확인 못 함. 테이커 주문 실패 시 재시도(`place_taker_order` 재호출, L271–279), 메이커 실패는 `_current_retries` 증가.
- PnL: `taker_pnl − maker_pnl − cum_fees_quote`(L315–319).

**`controllers/generic/xemm_multiple_levels.py` (222줄)** — [source](https://github.com/hummingbot/hummingbot/blob/master/controllers/generic/xemm_multiple_levels.py)
- 기본값: maker mexc PEPE-USDT / taker binance, 레벨 `0.003,10-0.006,20-0.009,30`(목표수익률 0.3/0.6/0.9%, 수량), min_profitability 0.003, max_profitability 0.01, max_executors_imbalance 1 (L19–49).
- 레벨마다 executor 1개; 밴드 = `[target − min_profitability, target + max_profitability]` (L181–182). 재고 관리 = 체결 완료된 매수 executor 수 − 매도 executor 수(imbalance)가 `max_executors_imbalance` 이상이면 그 방향 신규 생성 중단(L165–178) — 수량이 아니라 **executor 개수 기반** 재고 제한.

**`controllers/generic/arbitrage_controller.py` + `arbitrage_executor.py`** — [controller](https://github.com/hummingbot/hummingbot/blob/master/controllers/generic/arbitrage_controller.py), [executor](https://github.com/hummingbot/hummingbot/blob/master/hummingbot/strategy_v2/executors/arbitrage_executor/arbitrage_executor.py)
- 테이커-테이커: 매수 거래소 `get_quote_price(is_buy=True)`, 매도 거래소 `get_quote_price(is_buy=False)` 로 수량 기준 체결가 산출(executor L216–228) → `(trade_pnl_pct*amount − tx_cost)/amount > min_profitability` 이면 양쪽 MARKET 동시 주문(L143–149, L175–190). 수수료는 양쪽 taker fee(L195–214).
- 컨트롤러 기본: min_profitability 0.01(1%), `delay_between_executors` 10초, `max_executors_imbalance` 1 (controller L20–22, L117–119). 실패 누적이 `max_retries`(기본 3) 넘으면 중단(executor L36, L154).

**`scripts/v2_funding_rate_arb.py` (344줄)** — [source](https://github.com/hummingbot/hummingbot/blob/master/scripts/v2_funding_rate_arb.py)
- 기본값: leverage 20, `min_funding_rate_profitability` 0.001(일 0.1%), connectors hyperliquid_perpetual+binance_perpetual, tokens WIF,FET, position_size_quote 100, take-profit 0.01, `funding_rate_diff_stop_loss` −0.001, `trade_profitability_condition_to_enter` False (L18–66).
- 펀딩 정규화: binance 8h, hyperliquid 1h 간격으로 초당 펀딩 환산 후 ×86,400(일) (L84–89, L183, L190–191).
- 진입 가격차: `get_price_for_quote_volume`로 position_size_quote 만큼 걸은 가격 사용, 수수료는 양쪽 `is_maker=False, PositionAction.OPEN` 만 차감(L128–173) — **청산 수수료는 진입 판단에서 빠짐**.
- 청산: (executor PnL + 누적 펀딩 수령액) > take_profit × 포지션 → 종료, 또는 현재 펀딩차 일환산 < stop_loss → 종료(L235–264). 시간 스톱 없음.

**백테스트**: V2에는 `scripts/backtest_*`(bollinger·grid_strike·pmm_mister)만 있고 XEMM/arbitrage 백테스트 스크립트는 scripts 목록에서 확인 못 함(디렉터리 목록 조회). 관련 별도 저장소 hummingbot/quants-lab ★308, Apache-2.0, 최근 push 2025-11-04 — [repo](https://github.com/hummingbot/quants-lab)

### Inferences
- V1 XEMM을 CEX 간에 쓰면 min_profitability = 목표 엣지 + 메이커 수수료 + 테이커 수수료 + 기대 슬리피지로 직접 넣어야 한다(코드상 CEX 수수료 미차감이므로).
- V2 executor의 "완전 체결 후 헤지"는 큰 주문에서 부분 체결 노출 시간을 늘린다. 백테스트에 재사용할 때는 V1식 "체결 이벤트마다 헤지"가 더 보수적이고 현실적이다.
- 두 버전 모두 재호가가 1초 폴링(V2) 또는 60초 anti-hysteresis(V1)라서 0–200ms 레이턴시 연구용 시뮬레이터로는 해상도가 부족하다. 로직(가격식·취소 조건)만 옮겨 쓰는 게 맞다.

### Gaps
- Hummingbot 공식 XEMM 실거래 성과·수수료 후 백테스트 수치는 저장소·문서에서 찾지 못함.
- V1 hedging 가격이 `slippage_buffer` 지정가라 미체결 잔량 처리(재시도 여부)는 L880–1000 이후 전체를 읽지 않아 확정 못 함.

## 2. hftbacktest (nkaz001) — 다거래소 지원, 크로스베뉴 예제, 레이턴시·큐 모델, 공개 결과

### Takeaway
hftbacktest는 "다자산·다거래소 백테스트"를 지원하고 피드 레이턴시(exch_ts vs local_ts)·주문 진입/응답 레이턴시(상수·실측 보간·피드 기반)·큐 포지션 체결 모델을 갖춘, 이 과제에서 가장 쓸 만한 시뮬레이터다. 다만 저장소 예제는 Binance·Bybit 각각의 단일 거래소 마켓메이킹(그리드·GLFT·basis 신호)이며, "한 거래소에서 메이커, 다른 거래소에서 헤지"하는 크로스베뉴 헤지 예제는 없다. 공개 결과는 리베이트(Binance 0.005%, Bybit 0.0025%) 가정 하 교육용 에쿼티 커브뿐이다.

### Cited Findings
- 메타: ★5,151, MIT, 최근 push 2025-12-23(약 11개월 정체) — [repo](https://github.com/nkaz001/hftbacktest)
- README 기능 목록: "Backtest accounting for both feed and order latency", "Order fill simulation that takes into account the order queue position", "Backtesting of multi-asset and multi-exchange models", 라이브 봇은 "Binance Futures and Bybit (Rust-only)" (README.rst L18–21) — [README](https://github.com/nkaz001/hftbacktest/blob/master/README.rst)
- 레이턴시 3종: feed latency(거래소 타임스탬프와 로컬 수신 타임스탬프 두 개로 처리), order entry latency, order response latency. 모델: `ConstantLatency`, `IntpOrderLatency`(req_ts/exch_ts/resp_ts 실측 데이터 보간, "체결 안 되는 주문을 주기적으로 넣어 수집"), `FeedLatency`(실측 없을 때 피드 레이턴시로 인공 생성), 사용자 정의 가능 — [docs/latency_models.rst](https://github.com/nkaz001/hftbacktest/blob/master/docs/latency_models.rst)
- 큐 모델: 예제 노트북 `Probability Queue Models.ipynb`, `Queue-Based Market Making in Large Tick Size Assets.ipynb`, `Level-3 Backtesting.ipynb` 존재(파일 트리) — [examples](https://github.com/nkaz001/hftbacktest/tree/master/examples)
- 라이브 커넥터 소스: `connector/src/` 에 `binancefutures`, `binancespot`, `bybit` 만 존재 — OKX·Bitget 없음 — [connector/src](https://github.com/nkaz001/hftbacktest/tree/master/connector/src)
- 데이터 변환 유틸: binancefutures, binancehistmktdata, databento, tardis 등(docs/reference 파일명) — Tardis 변환기가 있어 OKX/Bitget/Bybit 과거 L2를 Tardis로 받아 넣는 경로가 있음 — [docs/reference](https://github.com/nkaz001/hftbacktest/tree/master/docs/reference)
- "High-Frequency Grid Trading - Comparison Across Other Exchanges" 노트북: 같은 그리드 전략·파라미터를 Binance(2025-04-01~05-19 실측 order latency npz 사용)와 Bybit에 각각 돌려 비교. 크로스베뉴 헤지가 아니라 거래소별 단독 실행. 결과는 Binance 0.005%, Bybit 0.0025% 메이커 리베이트 가정, "educational purposes only" 명시 — [notebook](https://github.com/nkaz001/hftbacktest/blob/master/examples/High-Frequency%20Grid%20Trading%20-%20Comparison%20Across%20Other%20Exchanges.ipynb)
- "Market Making with Alpha - Basis" 노트북: 현물 L1(book ticker)로 현물-선물 베이시스를 미리 계산해 이동평균 회귀 신호로만 쓰고, 실제 주문은 BTCUSDT 선물(asset_no=0) 한 자산에서만 냄 — [notebook](https://github.com/nkaz001/hftbacktest/blob/master/examples/Market%20Making%20with%20Alpha%20-%20Basis.ipynb)
- 다자산 예제: `Making Multiple Markets - Introduction`, `Making Multiple Markets` — [README L187–194](https://github.com/nkaz001/hftbacktest/blob/master/README.rst)

### Inferences
- "Bybit/OKX/Bitget 메이커 + Binance 헤지, 레이턴시 0–200ms" 백테스트에는 hftbacktest가 가장 가까운 기반이다: `BacktestAsset` 두 개(메이커 거래소 자산 = 큐 모델+레이턴시 모델, 헤지 거래소 자산 = 다른 레이턴시 모델)를 하나의 다자산 백테스트로 묶고, 전략 함수에서 asset 0 체결 감지 → asset 1에 테이커 주문을 내는 식으로 직접 짜야 한다. 레이턴시 스윕은 ConstantLatency 값을 0/50/100/200ms로 바꾸면 된다.
- 단, 두 거래소 피드의 로컬 타임스탬프를 같은 시계로 맞춘 데이터가 필요하다(동일 서버에서 동시 수집하거나 Tardis의 local timestamp 사용).

### Gaps
- 크로스베뉴 헤지 예제·결과는 저장소에서 확인 못 함.
- 다자산 백테스트에서 자산별로 다른 레이턴시 모델을 줄 수 있는지는 API 문서(BacktestAsset 단위 설정)로 보아 가능해 보이나 코드로 확인하지 않음.

## 3. barter-rs, nautilus_trader, algos.org 계열 스캐너

### Takeaway
barter-rs와 nautilus_trader는 다거래소 데이터·실행 프레임워크일 뿐, 크로스거래소 차익·XEMM 전략 예제는 없다. nautilus는 Bybit·OKX·Binance·Hyperliquid 어댑터와 Tardis 어댑터가 있어 "멀티 베뉴 이벤트 드리븐 백테스트" 골격으로는 쓸 수 있지만 큐 포지션 모델은 hftbacktest만큼 특화돼 있지 않다(코드 미확인). algos.org 관련 공개 Rust 스캐너는 GitHub 검색으로 찾지 못했다.

### Cited Findings
- barter-rs: ★2,380, MIT, 최근 push 2026-08-24 — [repo](https://github.com/barter-rs/barter-rs)
- barter-data 거래소 모듈: binance, bitfinex, bitmex, bybit, coinbase, gateio, kraken, okx (Bitget 없음) — [barter-data/src/exchange](https://github.com/barter-rs/barter-rs/tree/main/barter-data/src/exchange)
- barter 예제: `order_books_l1_streams_multi_exchange.rs`, `multi_stream_multi_exchange.rs`, `backtests_concurrent.rs`, `engine_sync_with_risk_manager_open_order_checks.rs` 등 — 차익 전략 예제 파일명은 없음 — [barter examples](https://github.com/barter-rs/barter-rs/tree/main/barter/examples)
- nautilus_trader: ★31,892, LGPL-3.0, 최근 push 2026-11-29 — [repo](https://github.com/nautechsystems/nautilus_trader)
- nautilus Rust 어댑터(`crates/adapters`): binance, bybit, okx, hyperliquid, lighter, deribit, dydx, kraken, coinbase, tardis, databento 등 — Bitget 없음 — [crates/adapters](https://github.com/nautechsystems/nautilus_trader/tree/develop/crates/adapters)
- nautilus 저장소 트리에서 arb/hedge/xemm 이름의 예제·전략은 IB `spread_example.py` 외 없음(트리 grep) — [examples](https://github.com/nautechsystems/nautilus_trader/tree/develop/examples)
- `gh search repos "algos.org"` 결과에 관련 저장소 없음.

### Inferences
- barter-data의 L1 멀티거래소 스트림은 "Bybit/OKX/Binance 동시 BBO 수집기"로 재사용 가능(Bitget은 직접 추가).

### Gaps
- algos.org 연계 스캐너는 공개 저장소를 찾지 못함(비공개 또는 다른 이름일 가능성).
- nautilus 체결 모델(큐 포지션·레이턴시) 세부는 이번 조사에서 코드로 확인하지 않음.

## 4. 개별 크로스거래소 perp 차익 봇·백테스트 (blackbird, liurenchang62, AlexSilka, djienne, entropy-arb, HFtrade, yoho369 등)와 측정 통계 공개 여부

### Takeaway
설계가 가장 꼼꼼한 것은 liurenchang62(바이낸스·OKX·Gate·Bitget, 오더북 기반 비용 모델·단일 체결 복구), AlexSilka(Rust, VWAP 스프레드·signal_delay 백테스트·피드 지연 실측), djienne(XEMM, 날짜별 라이브 캘리브레이션 표 공개)다. **실측 결과를 증거와 함께 공개한 곳은 djienne(소액 라이브: 메이커 체결 시간당 1.3~9.4건, 거래당 평균 총수익 −2.6~+0.8bps, 실행 순손익 전부 음수)와 AlexSilka(피드 지연·슬리피지 사례)뿐**이고, 수익을 주장하는 yoho369는 1분 BBO 백테스트(테이커-테이커)라 실행 현실성이 낮다. butor/blackbird는 404(삭제/이전).

### Cited Findings
**butor/blackbird**: `gh api repos/butor/blackbird` → 404. 남은 포크로 Buanderie/blackbird ★32, 최근 push 2015-06-08 — [Buanderie/blackbird](https://github.com/Buanderie/blackbird). (현물 시대 C++ 봇, 유지보수 종료)

**liurenchang62/cross-exchange-perpetual-swap-spread-arbitrage-system** — ★3, MIT, 최근 push 2026-10-14. `spread_hunter_python_` 은 이 저장소로 리다이렉트됨(gh api가 같은 full_name 반환) — [repo](https://github.com/liurenchang62/cross-exchange-perpetual-swap-spread-arbitrage-system)
- 스프레드: Tick에 bid1/ask1/mid 저장(`tracker/models.py` L14–22). 신호는 리더 거래소 L·팔로워 F의 `S_t = 1e4·(P_L − P_F)/P_F` bps, 롤링 중앙값 B_t 대비 잔차 `A_t = S_t − B_t`; 리더가 `LEADER_WINDOW_MS`(1,000ms) 안에 0.3% 이상 움직이고 잔차 ≥ 0.5%, 방향 일치, 워밍업(60초/2,000틱)·쿨다운 통과 시 이벤트 (README "Research model", "Default configuration").
- 비용 모델 `trader/cost_model.py`: 실행가는 소형 거래소 long이면 small_ask·대형 거래소 big_bid(반대도 대칭, L67–74). 수수료 = 양쪽 taker fee × 진입, 청산 수수료 = 진입과 동일 가정(L108–112). 슬리피지 = 오더북 있으면 `walk_slippage`로 레벨을 걸어 계산, 없으면 BBO 스프레드 × `SLIPPAGE_MULTIPLIER`(0.5)(L122–136). 펀딩 = 양쪽 펀딩률 × 예상 보유 `HOLD_ESTIMATE_S`(60초)(L142–150). `net_roi < MIN_NET_ROI`(0.1%)면 거절(L155) — [cost_model.py](https://github.com/liurenchang62/cross-exchange-perpetual-swap-spread-arbitrage-system/blob/main/trader/cost_model.py)
- 리스크 `trader/config.py`: 페어당 자본 = 각 거래소 최소 잔고의 1%(양 다리 합), 최소 주문 6 USDT, 페어당 포지션 1·심볼당 3, 심볼 명목 ≤ 총자산 30%, 익절 0.20%, 손절 8%, 최대 보유 28,800초(8h), 불리한 펀딩이면 정산 300초 전 청산, 레버리지 1, 일일 잔고 95% 이하면 정지, 연속 실패 3회→300초 쿨다운, 분당 주문 10 — [config.py](https://github.com/liurenchang62/cross-exchange-perpetual-swap-spread-arbitrage-system/blob/main/trader/config.py)
- 두 다리 실행: `asyncio.gather`로 동시 주문(`trader/trader.py` L363·L382), 진입 시 한쪽만 체결되면 즉시 반대매매, 청산 시 한쪽 실패는 재시도 불가로 보고 critical 알림(L515–520; README "Two-leg execution").
- 성과: "does not … claim that the strategy is profitable", 소규모 라이브 검증은 했으나 잔고·거래 기록 비공개(README).
- 백테스터: 저장소 트리에 백테스트 모듈 없음(`tracker/spread_logger.py`로 스프레드 기록만).

**AlexSilka/arbitrage-bot** — ★3, 라이선스 없음(SPDX null), 최근 커밋 2026-07-27, Rust 약 67k줄+테스트 30k줄(README) — [repo](https://github.com/AlexSilka/arbitrage-bot)
- 대상: Extended·Lighter·Hyperliquid·Bybit·Zero1 등 5개 베뉴(트리의 tests/exchanges, docs). 모든 C(N,2) 쌍 스캔(README).
- 스프레드: "executable spread as a VWAP through the top levels — not just best bid/ask"(README L49); detector는 거래소별 top 5 레벨 보관(`spread_detector.rs` L94–97), `round_trip_fee_bps = 2·(fee_1+fee_2)·1e4` taker 기준(L62–67), 수신시각 기준 staleness(`max_recv_staleness_ns`)와 tick age 필터(L40–42, L159–164) — [spread_detector.rs](https://github.com/AlexSilka/arbitrage-bot/blob/master/bot/src/strategy/spread_detector.rs)
- 백테스터 `common/src/backtest.rs`: 라이브가 기록한 틱 Parquet 재생, `signal_delay_ms` 파라미터(L282)로 탐지 틱 이후 가격으로 체결, 레그별 Tick→Recv·Recv→Sig 레이턴시 기록(L85–92), 양 다리 누적 펀딩 반영(L97–104), 진입·청산 수수료 USD(L137–141), `maker_close_timeout_ms`(L284), `daily_loss_limit_usd`(L303), 기본 take_profit 0.1%·stop_loss_buffer 1.0%·심볼당 포지션 1(L347–352) — [backtest.rs](https://github.com/AlexSilka/arbitrage-bot/blob/master/common/src/backtest.rs)
- 손절: 청산가 기준 앵커 손절, 거래소별 자본 한도, 일일 손실 킬스위치(README L24).
- **측정 통계 공개**(docs/STRATEGY_OPTIMIZE.md): Extended 풀 depth 피드 Tick→Recv 평균 9,291ms·p99 54,836ms vs `?depth=1` BBO 평균 126ms·p99 180ms; 한 DOT 거래에서 Extended 다리 진입 슬리피지 459bps; 10건 세션 중 5건이 한쪽 다리 >50bps 슬리피지(최대 +274bps); Lighter `ticker` 채널이 `order_book`보다 91.1% 확률로 먼저 도착 — [STRATEGY_OPTIMIZE.md](https://github.com/AlexSilka/arbitrage-bot/blob/master/docs/STRATEGY_OPTIMIZE.md). 수익률·샤프 같은 전략 성과는 공개 안 함.

**djienne/CROSS_EXCHANGE_MARKET_MAKING_RUST** — ★12, 라이선스 없음, 최근 push 2026-11-17 — [repo](https://github.com/djienne/CROSS_EXCHANGE_MARKET_MAKING_RUST)
- 구조: XEMM(Aster에서 호가, Lighter/Hyperliquid에서 헤지)과 테이커-테이커 차익을 한 프로세스에서 돌리고, 차익 신호가 진입 게이트를 넘으면 XEMM 호가를 내리고 실행권을 테이커 엔진에 넘김, 엔진 공통 손실 스톱(README L6–12). `run --mode dry-run`은 라이브 시세로 시뮬레이션 베뉴를 돌리는 "twin"(README L14).
- **라이브 측정치 공개** (CALIBRATION.md, 2026-09-30 시험, $13 클립·$40 한도·$3 손실 스톱): HYPE live 38.22분 메이커 체결 6건(시간당 9.42), HYPE-HL live 44.97분 2건(시간당 2.67); 첫 헤지 체결 p50 562ms(HYPE)·943ms(HYPE-HL); amend 왕복 p50 345ms(live)·105ms(twin); 거래당 평균 총수익 −1.764bps(HYPE live)·+0.809bps(HYPE-HL live)·twin −2.609/−2.310bps; 실행 순손익 USD 4개 열 모두 음수(−0.0114, −0.0135, −0.0096, −0.0088) — [CALIBRATION.md](https://github.com/djienne/CROSS_EXCHANGE_MARKET_MAKING_RUST/blob/main/LIGHTER_ASTER_BOT/CALIBRATION.md)
- 같은 문서의 레이턴시 실측: Windows 호스트 기준 Aster 주문 호출 약 100ms(post-only ~360ms, cancel ~340ms, 따라서 cancel+place 재호가 ~700ms), Hyperliquid 테이커 수수료 4.5bps·Aster 4.0bps·Lighter 0; 시뮬레이터 `hyperliquid_rtt_ms`를 [200,500]→[200,900]로 재보정; 시뮬레이션 헤지 IOC 약 15%가 no-match로 실패(2026-10-12)해 "더 나쁜 호가 상태로 체결" 수정; 2026-10-27 갭이 500ms 유지돼야 주문(`confirm_ms`), 2026-11-09 직전 40bps 이상 움직임이면 보류(`max_prior_move_bps`) — [CALIBRATION.md](https://github.com/djienne/CROSS_EXCHANGE_MARKET_MAKING_RUST/blob/main/LIGHTER_ASTER_BOT/CALIBRATION.md)
- README 자체 경고: "Neither unit tests nor the dry run prove live venue acceptance, latency or profitability" (README L26).

**djienne/XEMM_CROSS_EXCHANGE_MARKET_MAKING_PACIFICA_HYPERLIQUID** — ★21, 라이선스 없음, 최근 push 2026-09-30 — [repo](https://github.com/djienne/XEMM_CROSS_EXCHANGE_MARKET_MAKING_PACIFICA_HYPERLIQUID)
- Pacifica 메이커 / Hyperliquid 테이커. `profit_rate_bps`는 "이론상 수익인 maker-taker 거래 위에 얹는 안전 마진(수수료·슬리피지·레이턴시 보상)"(README L16). 체결 감지 3중화: WS 체결, REST 주문 폴링 500ms, 포지션 모니터 500ms, HashSet 중복 제거로 체결당 헤지 1회(L47–51). 헤지 큐: bounded mpsc(256), 가득 차면 JSONL에 기록하고 메이커 주문 중단(L76–78). 헤지는 Hyperliquid WS `post`로 서명 주문 전송, REST 폴백(L70, L85–87). "Run on AWS Tokyo"(L13).

**your-quantguy/entropy-arb** — ★136, MIT, 최근 push 2026-08-26 — [repo](https://github.com/your-quantguy/entropy-arb)
- 테이커-테이커, Hyperliquid 빌더 dex 한쪽 + Lighter/trade.xyz 헤지. `premium_bps = (entropy/hedge − 1)·1e4`, `midline_bps` 중심선 ± `upper_bps/lower_bps` 밴드, 실행가(entropy bid vs hedge ask) 기준이며 양쪽 taker fee를 밴드에 더함 → 왕복 ≥ upper+lower bps 보장(README L37–57). 베뉴별 재고 래더(포지션이 한도의 floor_frac 넘으면 그 방향 임계값 가산)·포지션 캡·주문 예산·피드 staleness(`engine.py` L5–9, L194, L226–262) — [engine.py](https://github.com/your-quantguy/entropy-arb/blob/main/entropy_arb/engine.py). `--record-only` 로 기록 후 검증 권장, 성과 미공개.

**mmletgo/HFtrade** — ★7, 라이선스 없음, 최근 push 2026-04-14 — [repo](https://github.com/mmletgo/HFtrade)
- 거래 거래소(예: Gate)에서 메이커 호가, 참조 거래소(Binance) 가격으로 프라이싱: `bias = ref_mid − trade_mid`, `avg_spread = mean(bias, window)`, `ref_price = ref_ticker − avg_spread`; ref가 없거나 mid와 10% 이상 괴리면 mid 사용 (docs/strategy.md §3) — [strategy.md](https://github.com/mmletgo/HFtrade/blob/main/docs/strategy.md)
- 백테스트: Binance aggTrades·Gate 체결로 100ms 간격 BBO를 **체결에서 역추정**(`reconstructor.py`), 두 거래소 `merge_asof(direction='backward', 1초 허용)` 정렬, 신호 `(ref_price − trade_mid)/trade_mid`, 매수는 ask·매도는 bid로 체결하는 벡터화 스크리너, 기본 maker 0.02%·taker 0.05% (docs/backtest_logic.md §2–3, README L572–573) — [backtest_logic.md](https://github.com/mmletgo/HFtrade/blob/main/docs/backtest_logic.md). 큐·레이턴시 모델 없음.

**yoho369/crypto-perpetual-arbitrage** — ★4, MIT, 최근 push 2026-08-19 — [repo](https://github.com/yoho369/crypto-perpetual-arbitrage)
- 1분 BBO, 1440분 롤링 AR(1)로 OU s-score, |s|≥4 진입, `Net EV = Gross EV − 왕복 수수료 − 예상 스프레드` 게이트, 5/10/20bps 비드-애스크 비유동성 가드, 테이커-테이커 상태머신(README L5–30).
- 주장 결과(README, 백테스트·저자 보고): BTC에서 OU가 naive 대비 MDD 약 60% 감소·Gain-to-Pain 2.53, KAITO에서 10% 가드가 누적손실 −1,896bps→−120bps, BERA 순수익 336bps·승률 78.3%, AVAX 승률 100%(README L133–145). 1분 해상도·레이턴시 무시라 실행 가능성 근거 약함.

**기타 검색 결과(코드 미정독)**: Jesseliverse01/perpetual-arbitrage-skill(★3, 2026-11-21, "Paper and backtest first"), Firstyjps/spread-dashboard(★2, 바이빗·라이터·바이낸스·OKX 등 금 perp 스프레드 퍼센타일 모니터+킬스위치), Gajesh2007/funding-arb-bot(★30, Hyperliquid+Lighter 펀딩), kir1l/Funding-Arbitrage-Screener(★19, Binance·OKX·Bybit·MEXC 펀딩 스크리너, 2024-09 정체) — [gh search 결과](https://github.com/search?q=funding+arbitrage&type=repositories)

### Inferences
- 공개 실측 데이터가 일관되게 말하는 것: 소액 XEMM도 헤지 체결까지 0.3~1초, 재호가 0.35~0.7초가 걸리고(djienne), 피드 채널 선택만으로 지연이 수십 배 달라진다(AlexSilka). "0–200ms" 가정은 코로케이션(도쿄 AWS 등) 기준이고 일반 환경에선 더 길다.
- djienne 라이브 표에서 거래당 총수익이 대체로 음수 = 메이커 체결 직후 역선택(adverse selection)이 엣지를 먹는다는 신호. 백테스트에서 메이커 체결 후 마크아웃(체결 후 N ms 가격 변화)을 꼭 따로 측정해야 한다.
- liurenchang62의 비용 모델(BBO 실행가 + 오더북 walk 슬리피지 + 보유기간 펀딩 + 최소 순 ROI)이 이 프로젝트 `backtest/` 쪽에 옮기기 가장 쉬운 형태(파이썬, 바이낸스·OKX·Bitget 포함).

### Gaps
- 바이낸스 헤지 + Bybit/OKX/Bitget 메이커 조합으로 수수료 후 성과를 공개한 오픈소스는 찾지 못함.
- AlexSilka·djienne·HFtrade는 라이선스가 없어 코드 재사용은 법적으로 불가(참고만 가능).
- yoho369 PDF 리포트(`arbitrage report.pdf`)는 읽지 않음.

## 5. 소규모 팀이 "Bybit/OKX/Bitget 메이커 호가 + Binance 헤지, 레이턴시 0–200ms" 백테스트에 재사용할 수 있는 부품

### Takeaway
엔진은 hftbacktest(MIT, 큐·레이턴시 모델, Tardis 변환기)를 쓰고, 그 위에 Hummingbot V1 XEMM의 가격식·취소 규칙(Apache-2.0)과 liurenchang62의 비용 모델·리스크 파라미터(MIT)를 얹는 조합이 라이선스·기능 면에서 가장 현실적이다. 데이터 수집은 barter-data(MIT) 또는 기존 ccxt WS로 충분하다.

### Cited Findings
- hftbacktest: 다자산·다거래소 백테스트, 피드/주문 레이턴시(Constant·Intp·Feed), 큐 포지션 체결 모델, Tardis 변환 유틸, MIT — [README](https://github.com/nkaz001/hftbacktest/blob/master/README.rst), [latency_models.rst](https://github.com/nkaz001/hftbacktest/blob/master/docs/latency_models.rst)
- Hummingbot V1 XEMM 가격식 `maker = taker_VWAP/(1+min_prof)`(매수)·`×(1+min_prof)`(매도), 1틱 개선 상한, 수익성 이탈 시 취소, 체결 이벤트마다 헤지 + slippage_buffer 지정가, Apache-2.0 — [V1 source](https://github.com/hummingbot/hummingbot/blob/master/hummingbot/strategy/cross_exchange_market_making/cross_exchange_market_making.py)
- Hummingbot V2 XEMM: maker+taker 수수료를 `tx_cost_pct`로 가격식에 포함, [min,max] 밴드 재호가 — [V2 executor](https://github.com/hummingbot/hummingbot/blob/master/hummingbot/strategy_v2/executors/xemm_executor/xemm_executor.py)
- liurenchang62 비용 모델(BBO 실행가·walk_slippage·펀딩·MIN_NET_ROI)과 리스크 상한(심볼 30%·8h 시간 스톱·펀딩 정산 전 청산·일일 5% 정지), MIT, Binance/OKX/Gate/Bitget WS 정규화(`tracker/ws_feed.py`의 OKX books5, Bitget books1 파서) — [cost_model.py](https://github.com/liurenchang62/cross-exchange-perpetual-swap-spread-arbitrage-system/blob/main/trader/cost_model.py), [ws_feed.py](https://github.com/liurenchang62/cross-exchange-perpetual-swap-spread-arbitrage-system/blob/main/tracker/ws_feed.py)
- AlexSilka 백테스터의 `signal_delay_ms`·레그별 지연 기록·펀딩 누적 설계(라이선스 없음 → 설계 참고만) — [backtest.rs](https://github.com/AlexSilka/arbitrage-bot/blob/master/common/src/backtest.rs)
- djienne의 라이브-트윈 캘리브레이션 방식(같은 시세로 라이브와 시뮬을 동시에 돌려 체결률·헤지 지연·총 bps 비교)과 실측치(헤지 p50 0.3~0.9초) — [CALIBRATION.md](https://github.com/djienne/CROSS_EXCHANGE_MARKET_MAKING_RUST/blob/main/LIGHTER_ASTER_BOT/CALIBRATION.md)
- barter-data: binance·bybit·okx·gateio 등 L1/L2 멀티거래소 스트림 예제(Bitget 없음), MIT — [barter-data](https://github.com/barter-rs/barter-rs/tree/main/barter-data)

### Inferences
- 최소 구성안: (1) Tardis 또는 자체 WS 수집으로 Binance·Bybit(또는 OKX/Bitget) L2+체결을 같은 시계로 저장 → (2) hftbacktest 자산 2개(메이커 자산: 큐 모델 + ConstantLatency 0/50/100/200ms, 헤지 자산: 테이커만) → (3) 전략 함수는 Hummingbot V1 가격식에 V2처럼 maker+taker 수수료를 명시적으로 더한 형태, 체결마다 헤지 → (4) 결과는 수수료·펀딩 차감 손익 + 메이커 체결 후 마크아웃 + 헤지 지연 분포로 보고.
- Bitget은 hftbacktest·barter·nautilus 어느 것도 네이티브 커넥터가 없어(확인한 목록 기준) 데이터 변환은 Tardis나 liurenchang62의 Bitget 파서를 써야 한다.
- 이 프로젝트에는 이미 1초 원본 호가(20개 알트) 수집과 L1 틱 실행 백테스트가 있으므로(git log 7631270, 3cd8188), 새 엔진을 들이기 전에 기존 엔진에 "메이커 큐 모델 + 고정 레이턴시"만 추가하는 것도 대안이다.

### Gaps
- 0–200ms 구간에서 메이커 체결률·역선택이 어떻게 변하는지 공개 수치는 찾지 못함(hftbacktest "Impact of Order Latency" 노트북은 단일 거래소, 내용 미정독).
- Bybit/OKX/Bitget의 실제 메이커 수수료·리베이트 등급별 수치는 이 조사 범위 밖(코드 기본값만 확인: Hummingbot은 거래소 `get_fee`, HFtrade 기본 maker 0.02%·taker 0.05%).
