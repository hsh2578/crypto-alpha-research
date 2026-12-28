# 거래소 간 무기한선물 차익거래 — 거래소 구조 팩트 시트 (2025~2026)

> 조사일 2026-11-29. 툴 호출 약 16회 범위 안에서 확인한 것만 적었다. 거래소 공식 수수료 페이지 상당수가 JS 렌더라 직접 열리지 않아, **2차 출처(블로그·비교 사이트)로 확인한 수치는 [2차] 표시**, 확인 못 한 것은 Gaps 로 보냈다. 공식 문서로 확인한 것은 [공식].
> 범위: Binance USDⓈ-M, Bybit, OKX, Bitget, Gate, MEXC, KuCoin Futures, HTX, BingX, Hyperliquid.

## Q1. 자본 $100k~$1M 팀이 현실적으로 받을 수 있는 수수료 등급과 리베이트 등급까지의 거리

### Takeaway
현실적인 등급은 VIP0~VIP1(메이커 0.016~0.02%, 테이커 0.04~0.06%)이고, 마이너스 메이커 수수료(리베이트)는 VIP 사다리 끝이 아니라 **별도 마켓메이커 프로그램의 "메이커 점유율"(Bybit ≥0.1%, Hyperliquid >0.5%)** 조건이라 소규모 팀에게는 사실상 닿지 않는다. 양 다리 테이커 왕복이면 VIP0 기준 약 0.2%(20bp)가 나가므로, 차익 스프레드가 이보다 커야 한다.

### Cited Findings
**VIP0 무기한(USDT) 메이커/테이커**
- Binance USDⓈ-M VIP0 0.020%/0.050%, VIP1 0.018%/0.050% (선물 수수료표, 2026-11-12 열람) [2차] — [coinpopbit 2026 비교](https://coinpopbit.com/en/cryptocurrency-futures-exchange-fee-comparison-2026/)
- Binance USDⓈ-M 상위 등급: VIP2 0.016%/0.040%, VIP3 0.012%/0.032%, VIP5 0.008%/0.027%, VIP9 0.000%/0.017%. USDⓈ-M 은 VIP1 에서 메이커만 내려가고 테이커는 VIP2 부터 내려감 [2차, 여러 출처 일치] — [GitHub jack0752168/crypto-exchange-fee-data](https://github.com/jack0752168/crypto-exchange-fee-data), [BitDegree](https://www.bitdegree.org/crypto/tutorials/binance-fees)
- Binance 30일 선물 거래량 기준: VIP1 약 $5M([bimence](https://bimence.com/binance-vip-levels/)), VIP2 $10M·VIP3 $50M·VIP5 $1B·VIP9 $25B(위 GitHub 데이터셋은 **2026-09-18 하위 등급 문턱 대폭 인하**를 주장). 다른 출처는 더 높은 문턱(예: VIP4 $600M)을 인용 → **충돌, 미검증**. VIP9 은 BNB 5,500개 보유도 필요 — [jacktrader](https://www.jacktrader.xyz/en/blog/binance-vip-fee-tiers-2026.html)
- Binance 선물 수수료 BNB 납부 시 10% 할인 [2차] — [TradersUnion](https://tradersunion.com/brokers/crypto/view/binance/futures-fees/)
- OKX VIP0 0.020%/0.050%, VIP1 0.016%/0.045%; VIP1 조건 = 자산 ≥$100k **또는** 30일 선물 거래량 ≥$5M (okx.com/fees, 2026-11-14 확인) [2차] — [coinpopbit](https://coinpopbit.com/en/cryptocurrency-futures-exchange-fee-comparison-2026/), [AZ Big Media](https://azbigmedia.com/blogs/cheapest-crypto-exchange-fees-in-2026-six-vip-programs-ranked-by-entry-rates-and-perks/)
- Bybit VIP0 0.020%/0.055%, VIP1 0.018%/0.040% (Trading Fee Structure 2026-11-20 갱신본) [2차]; VIP1 은 자산 $100k 로도 가능 — [coinpopbit](https://coinpopbit.com/en/cryptocurrency-futures-exchange-fee-comparison-2026/), [Bitbase](https://www.bitbase.com/news/maker-and-taker-fees-compared-across-8-crypto-exchanges)
- Bitget USDT-M VIP0 0.020%/0.060%, VIP1 0.019%/0.060%(bitget.com/fee 2026-11-25 열람) [2차]. 다른 출처는 VIP1 테이커 0.050% → **충돌** — [coinpopbit](https://coinpopbit.com/en/cryptocurrency-futures-exchange-fee-comparison-2026/); [Rebellion Research](https://www.rebellionresearch.com/lowest-crypto-exchange-fees-in-2026-base-maker-taker-rates-adjusted-for-the-first-vip-step). VIP1 조건: 30일 현물 50만 USDT / 선물 500만 USDT / 자산 3만 USDT 중 하나 — [Cointiply](https://cointiply.com/blog/which-crypto-exchange-has-the-lowest-fees-six-platforms-ranked-by-30-day-volume-vip-tiers-2026/)
- MEXC BTCUSDT 0.000%/0.040%(한국 접속 기준 표시), ETHUSDT 0.000%/0.020%. **계약·국가별로 다름**; 2026-10-23 공지는 일부 국가 BTCUSDT 0.010%/0.040% [2차] — [coinpopbit](https://coinpopbit.com/en/cryptocurrency-futures-exchange-fee-comparison-2026/)
- Hyperliquid [공식]: 14일 가중 거래량 기준(현물은 2배 가산). Tier0 테이커 0.045%/메이커 0.015%, >$5M 0.040/0.012, >$25M 0.035/0.008, >$100M 0.030/0.004, >$500M 0.028/0.000, >$2B 0.026/0, >$7B 0.024/0. HYPE 스테이킹 할인 5%(>10개)~40%(>50만 개) — [Hyperliquid Docs: Fees](https://hyperliquid.gitbook.io/hyperliquid-docs/trading/fees)

**마켓메이커·유동성 프로그램(리베이트)**
- Hyperliquid 메이커 리베이트 [공식]: 14일 가중 **메이커 거래량 점유율** >0.5% → −0.001%, >1.5% → −0.002%, >3.0% → −0.003% — [Hyperliquid Docs](https://hyperliquid.gitbook.io/hyperliquid-docs/trading/fees)
- Binance Liquidity Program(VIP 사다리와 별개): USDⓈ-M 상위 참가자 리베이트 0.003~0.005% [2차 요약, 공식 페이지는 JS] — [Binance Liquidity Hub](https://www.binance.com/en/vip-portal/liquidity-hub)
- Bybit Market Maker Incentive Program [공식]: 현물 MM2 −0.005% 메이커 리베이트 = 메이커 점유율 ≥0.1%. 파생은 심볼 그룹별 1~20배 가중 메이커 점유율, 월별 심사, 기준 변경 가능 — [Bybit Help Center](https://www.bybit.com/en/help-center/article/Introduction-to-the-Market-Maker-Incentive-Program). 스폰서 기사의 "최대 −0.015%"는 공식과 불일치 — [collegian.com(스폰서)](https://collegian.com/sponsored/2026/09/best-crypto-solutions-for-market-makers-in-2026/)
- OKX Global Liquidity Program(2026-09-25 갱신) [공식 PDF]: 메이커 점유율을 마스터 계정 단위로 **주간** 계산, Program B·만기선물 등급은 매주 상하 조정, Program A 는 3주 연속 미달 시 퇴출. 구체 리베이트율은 미확인 — [OKX GLP PDF](https://www.okx.com/cdn/assets/files/269/D729D0E004C090C3.pdf)

### Inferences
- 자본 $500k, 양 거래소에 반씩, 1배 명목으로 하루 1회 회전 가정 시 거래소당 월 약 $7.5M 명목 → Binance·OKX·Bitget VIP1(선물 $5M) 정도가 상한. 레버리지 3배·하루 수회 회전이면 VIP2~3($10~50M, 문턱 충돌 있음)까지는 가능하나 VIP5($1B)는 불가능. (가정 기반 추산, 미검증)
- 등급 혜택은 대부분 **메이커** 쪽. 테이커 수수료는 VIP3 까지 가도 0.032% 수준이라, 양 다리 테이커 차익은 왕복 4회 × 0.03~0.06% = 0.13~0.24% 비용 구조. 한쪽을 메이커로 걸고 체결되면 반대쪽 테이커 헤지하는 방식이 비용상 유일한 현실적 선택.
- 리베이트 조건이 "점유율"이라 거래소 전체 거래량에 비례한다. Hyperliquid 0.5% 점유율·Bybit 0.1% 점유율은 월 수십억 달러 규모 메이커 거래로 추정 → 소규모 팀과 거리 매우 멂(거래소 총거래량 데이터 미확보로 정량은 Gap).
- OKX·Bybit 는 자산 $100k 만으로 VIP1 이 되므로, 자본 하한($100k)이면 거래량 없이도 VIP1 확보 가능.

### Gaps
- Gate, KuCoin Futures, HTX, BingX 의 VIP 수수료표·문턱: 공식 페이지 JS 렌더, 2차 비교 출처에도 없음 → 미확인.
- Binance USDⓈ-M VIP 문턱의 2026-09 변경 여부: 공식 페이지(binance.com/en/fee/futureFee) 직접 확인 필요.
- Bybit·OKX·Bitget VIP2 이상 등급표 원문 미확인.
- Binance Liquidity Program 의 정확한 자격(메이커 점유율 기준) 원문 미확인.

## Q2. 매칭엔진 위치와 도쿄(AWS ap-northeast-1)에서의 왕복 지연, 피드·레이트리밋·펀딩 주기

### Takeaway
Binance·Gate·HTX(+KuCoin·MEXC 추정)는 도쿄, Bybit 는 싱가포르, OKX 는 홍콩 클러스터로 보고된다. 공개 측정에서 최근접 리전 HTTP 왕복은 4~11ms 수준이고, 따라서 **도쿄 한 곳에서 Bybit·OKX 를 동시에 붙이면 한쪽 다리는 수십 ms가 추가**된다(도쿄-싱가포르 구간 수치는 미확보). 소규모 팀이 지연 경쟁을 할 수는 없고, 지연 비민감한(분·시간 단위) 펀딩 스프레드형이 맞다.

### Cited Findings
**위치·지연**
- ChainBrain 측정(2026-03, 9개 클라우드 143개 위치, 공개 API HTTP 왕복, 워밍업 1회 후 20회): Gate 4.2ms(AWS 도쿄), Binance 5.9ms(Linode 도쿄), HTX 5.9ms(Linode 도쿄), Bybit 6.4ms(AWS 싱가포르), OKX 11.1ms(AWS 홍콩). 위치: Binance·HTX·Gate·KuCoin·MEXC = 도쿄, Bybit = 싱가포르, OKX = 홍콩. Bitget·BingX·Hyperliquid 수치 없음. 공개 엔드포인트 지연이 실제 주문 지연과 1~3% 안에서 일치한다고 주장(CDN 앞단 거래소 제외) — [GitHub ChainBrainOfficial/crypto-exchange-latency](https://github.com/ChainBrainOfficial/crypto-exchange-latency)
- Binance 도쿄 AWS 8.4ms vs Linode 5.9ms; Binance 왕복 도쿄 약 20~25ms·유럽 약 270ms라는 다른 블로그 수치도 있음 → 측정 방식 따라 다름 [2차] — [papaproxy](https://papaproxy.net/blog/binance-api-latency.php), [arbitron](https://arbitron.app/learn/crypto-exchange-server-locations)
- Bybit 위치는 출처 충돌: AWS 싱가포르(헬프센터 인용) vs 도쿄·런던 매칭엔진 주장. OKX 는 홍콩·싱가포르(AWS ap-southeast-1)로 엇갈림 — [arbitron](https://arbitron.app/learn/crypto-exchange-server-locations), [progeofde VPS 가이드](https://progeofde.tech/2026/10/13/best-vps-crypto-trading-bots-2026/)
- API 앞단이 CDN 이면 ICMP ping 은 엔진이 아니라 가까운 엣지까지 시간만 잰다 → 실제 주문 경로로 측정해야 함 — [arbitron](https://arbitron.app/learn/crypto-exchange-server-locations)

**WebSocket 피드 (Binance USDⓈ-M) [공식]**
- 개별 심볼 bookTicker = **실시간**, 전체 bookTicker = 5초. 부분 호가 `@depth{5|10|20}@{speed}`·차분 호가 `@depth@{speed}` = 100ms/250ms/500ms(문서 요약은 3종, 파라미터 enum 은 100ms·500ms 만 표기 → 문서 내부 불일치). RPI 차분 호가 500ms. 기본 URL `wss://fstream.binance.com`, 경로 `/public/ws/<stream>`·`/public/stream` — [Binance USDⓈ-M WebSocket Market Streams](https://developers.binance.com/docs/derivatives/usds-margined-futures/websocket-market-streams)

**레이트리밋**
- Binance 선물 [공식 FAQ, 약 4년 전 작성]: IP당 분당 2,400 요청, 계정(서브계정)당 분당 1,200 주문, VIP 등급 따라 상향 — [Binance FAQ: Rate Limits on Binance Futures](https://www.binance.com/en/support/faq/rate-limits-on-binance-futures-281596e222414cdd9051664ea621cdc3). REST bookTicker 가중치 단일 심볼 2 / 전체 5 — [Binance Derivatives Change Log](https://developers.binance.com/docs/derivatives/change-log). "초당 10주문·일 20만" 은 [2차] 미검증 — [VoiceOfChain](https://voiceofchain.com/academy/binance-api-rate-limits)
- Bybit V5 [공식]: IP당 5초 600 요청, 거래 엔드포인트는 UID 단위 초당 롤링 윈도 — [Bybit Rate Limit Rules](https://bybit-exchange.github.io/docs/v5/rate-limit). 주문 생성 현물 20/s·선형 10/s 는 [2차] — [bjftradinggroup](https://bjftradinggroup.com/crypto-exchange-api-arbitrage/)

**펀딩 주기**
- Binance [공식]: 기본 8시간, 2023-10-12 일부 4시간 전환; 2025-05-02부터 직전 정산이 상·하한에 닿으면 1시간으로 전환; 2026-01-02부터 1시간 정산이 16회 연속 |rate|≤0.025% 이면 17회차부터 4시간 복귀 — [Binance 공지(2025-05-02)](https://www.binance.info/en/support/announcement/detail/3243c81a35bd4f0c86a37315c3dc96cc), [Binance FAQ: Funding Rates](https://www.binance.com/en/support/faq/introduction-to-binance-futures-funding-rates-360033525031), [U.Today](https://u.today/binance-releases-important-funding-update)
- 거래소별 비교(Kevin Wu, 규칙 확인 2026-10-12, API 실측) [2차]: Binance 8h(4h 비중 80%), BTC 상한 ±0.3% / Bybit 페어별, 상한 도달 시 1h, ±0.333%, 4h 48% / OKX 8h(1·2·4h 일부), 상한 도달 시 8→4→2→1 단계 축소, 12시간 ±0.20% 안이면 복귀, ±0.375%, 4h 44% / Bitget 8h(2·4h 일부), 공지로 변경, ±0.3%, 46% / Gate 8 또는 4h, Binance 와 같은 1h 전환·16회 복귀 규칙, ±0.3%, 40% / MEXC 8h 계약별, ±0.18%, 49% / KuCoin 주요 8h·대부분 4h, 괴리 클 때 1h, ±0.3%, 63% / HTX 8·4·1h 페어별 동적, ±0.375%, 25% / BingX 8h, 공지 없이 변경 가능, 도움말 ±0.3% 이나 API 상 소형 코인 ±2%·±0.5% — [kevin-wu.org](https://kevin-wu.org/en/funding-rate-explained-en/)

### Inferences
- 펀딩 주기가 거래소·종목별로 다르고(8h vs 4h vs 1h) **동적으로 바뀌므로**, 두 거래소 펀딩 차이를 먹는 전략은 "정산 시각 불일치"로 한쪽만 지급하는 구간이 생긴다. 종목별 주기를 매 신호 전에 API 로 조회해야 한다(정적 설정 금지).
- 도쿄 단일 서버로 Binance·Gate·HTX 는 ~5ms, Bybit(싱가포르)·OKX(홍콩)는 리전 간 왕복이 추가된다(도쿄-싱가포르 약 70ms 대로 알려져 있으나 **이번 조사에서 출처 미확보**). 지연 차익(가격 괴리 수 ms)은 소규모 팀 영역이 아님.
- Binance 개별 bookTicker 가 실시간이라 최우선호가 기반 괴리 감시는 bookTicker, 깊이 필요 시 depth20@100ms 조합이 표준.

### Gaps
- 서울에서의 측정치: 어느 출처에도 없음.
- Bitget·BingX·MEXC·KuCoin·Hyperliquid 의 매칭엔진 리전과 실측 지연: 미확보(Hyperliquid 는 검증자 위치 기반이라 별도 조사 필요).
- Glassnode latency monitor(latency.glassnode.com), CCXT 블로그 "How far is your exchange?": 이번 호출 예산 안에서 열지 못함.
- Bybit·OKX·기타 거래소의 WS 호가 푸시 주기(예: Bybit orderbook 레벨별 10/20/100ms), 주문 레이트리밋 표: 공식 표 미확인.
- 크로스/포트폴리오 마진 가용 여부(Binance Portfolio Margin, Bybit UTA, OKX 포트폴리오 모드 등): 이번 조사에서 출처 미확보.
- 거래소 간 USDT 출금·이체 소요 시간(체인별 TRC20/ERC20/Arbitrum 등, 내부 심사 시간): 출처 미확보.

## Q3. 2025-10-10 폭락 때 거래소 간 가격 괴리·ADL·청산

### Takeaway
2025-10-10(UTC 저녁 21시대)에는 호가 매수 쪽이 여러 거래소에서 거의 사라지고, 이더리움 가스 급등으로 거래소 간 이체가 막혀 괴리가 벌어졌으며, 보험기금 소진으로 **여러 거래소가 동시에 ADL** 을 발동했다. Hyperliquid 에서만 12분간 약 $2.1B 포지션이 ADL 로 닫혔다. 헤지된 차익 포지션도 수익 다리가 ADL 로 강제 청산될 수 있어 "시장중립 = 무위험"이 깨진 날이다.

### Cited Findings
- 하루 청산 $19B+(CoinGlass) — [CoinGecko](https://www.coingecko.com/learn/october-10-crypto-crash-explained), [datawallet](https://www.datawallet.com/crypto/october-10-crypto-crash-explained)
- Binance 사후 보고(2026-01-31 CoinDesk 보도): 원인은 거시 리스크오프+고레버리지+얇은 유동성, 핵심 시스템 실패 아님(자기변호 성격 주의). 이벤트 전 BTC 선물·옵션 OI $100B 초과. 당일 청산의 약 75%가 USDe·WBETH·BNSOL 지수 괴리 이전에 발생. 마켓메이커들이 자동 리스크 통제로 유동성 철수, Kaiko 데이터상 정점에서 여러 대형 거래소 매수 호가 깊이가 거의 소멸. 이더리움 가스 >100 gwei 로 이체 지연 → 차익 제한·괴리 확대. — [CoinDesk](https://www.coindesk.com/markets/2026/01/31/binance-pins-crypto-s-worst-ever-liquidation-day-on-macro-risks-not-exchange-failure)
- Binance 장애 2건(같은 기사): ① 21:18~21:51 UTC 현물·Earn·선물 계정 간 **자산 이체 지연**, 일부 사용자 잔고 0 표시(DB 성능 회귀) ② 21:36~22:15 UTC USDe·WBETH·BNSOL **지수 괴리**(얇은 유동성·교차 거래소 리밸런싱 지연). 보상 총 $328M 이상 — [CoinDesk](https://www.coindesk.com/markets/2026/01/31/binance-pins-crypto-s-worst-ever-liquidation-day-on-macro-risks-not-exchange-failure)
- Kaiko 인용: BTC 4% 범위 유동성이 여러 거래소에서 거의 0, Binance·Crypto.com·Kraken 만 의미 있는 매수 호가 유지; BTC 가격이 몇 분 사이 주요 거래소 간 $4,000 넘게 차이 [2차 재인용, Kaiko 원문 미확인] — [Neutralis](https://neutralis.finance/insights/october-10-2025-crypto-crash-spot-futures), [insights4vc](https://insights4vc.substack.com/p/inside-the-19b-flash-crash), [Benzinga](https://www.benzinga.com/Opinion/25/11/48586856/octobers-crypto-flash-crash-did-market-makers-make-it-worse)
- Hyperliquid ADL(arXiv 2512.01112, 온체인 체결 로그 재현): ADL 체결 34,983건·지갑 19,337개·티커 162개, 40개 큐 웨이브, 12분간 포지션 약 $2.1B 종료, 승자 PnL 약 $705M ADL, 음(−)자본 부족분 약 $304M, 실제 부족분 초과 헤어컷 약 $630M(최적 정책 대비 약 8배 과사용). Binance 도 ADL 을 "훨씬 더" 과사용했다고 주장하나 Binance 계정 단위 ADL 데이터는 비공개라 수치 없음. 10/10~11 에 여러 거래소 보험기금이 소진돼 동시 ADL — [arXiv 2512.01112](https://arxiv.org/html/2512.01112v1)
- ADL 순위: BitMEX 가 2016년 "수익 × 레버리지" 순위 도입, Binance 2019년 채택, Hyperliquid 도 사용(Huobi 2015 큐의 변형). Drift·Paradex 는 비례(pro-rata) ADL — [arXiv 2512.01112](https://arxiv.org/html/2512.01112v1)
- 별도 온체인 분석: 21:15~21:27 UTC 창에 ADL 4,619건·청산 3,088건(집계 단위가 달라 arXiv 와 불일치) — [GitHub ConejoCapital/HyperMultiAssetedADL](https://github.com/ConejoCapital/HyperMultiAssetedADL)
- 시각 충돌 주의: arXiv 요약에서 "10:21 UTC 시작"으로 읽혔으나 Binance 장애(21:18~)·ConejoCapital(21:15~21:27) 시각과 맞지 않음 → 21:21 UTC 의 오독일 가능성(원문 재확인 필요).
- 위험 기반 ADL 대안 논문(arXiv 2603.15963): 같은 사건에서 Hyperliquid 실제 배분보다 기대손실(ES) 낮음 — [arXiv 2603.15963](https://arxiv.org/abs/2603.15963)

### Inferences
- 차익 포지션에서 이익 다리(예: 숏)는 "수익×레버리지" 큐 상위라 **ADL 1순위 후보**다. 레버리지를 낮게 유지해야 큐 순위가 내려간다. 한쪽만 ADL 되면 다른 쪽이 노출된 채 남는다 → 다리 불일치 감지 즉시 반대쪽 청산 로직 필수.
- 괴리가 가장 컸던 순간에 이체(가스 급등)·거래소 내부 이체(Binance 33분 지연)·지수 산출이 모두 막혔다 → 괴리 확대는 "기회"가 아니라 증거금 재배치 불가 구간. 양쪽 거래소에 각자 독립 증거금을 충분히 두는 것이 전제.
- 지수 괴리(USDe 등 담보 자산 가격)로 담보 가치가 깎일 수 있어, 증거금은 USDT/USDC 원본만 쓰는 것이 안전.

### Gaps
- Kaiko 원문 보고서, BitMEX Research, FTI Consulting 보고서: 이번 조사에서 직접 열지 못함(재인용만).
- Bybit·OKX·Bitget 등의 10/10 ADL 건수·금액·사후 보고: 출처 미확보.
- 차익 계좌(헤지 포지션)가 실제로 한쪽만 ADL 당한 사례 집계: 없음.
