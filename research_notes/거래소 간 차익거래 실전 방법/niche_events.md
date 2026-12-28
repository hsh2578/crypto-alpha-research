# 틈새·이벤트형 거래소 간 차익거래 (2024~2026) — 소규모·비코로케이션 팀 관점

> 조사일 2026-11-29. 직접 연 출처만 "Cited"에 넣었고, 검색 스니펫으로만 본 것은 [스니펫]으로 표시했다. 업체·거래소 자체 자료는 [업체]로 표시.
> 전체 결론 미리보기: 메이저 거래소 간 가격차는 초 단위로 닫히지만, (1) 신규 상장 시차, (2) 단일 거래소 내부 가격 붕괴(10/10 USDe·wBETH), (3) 한국 원화 시장은 **수 %~수십 % 가격차가 분~일 단위로 남는다**. 다만 거의 모든 사례에서 "가격차가 큰 이유 = 차익 경로(입출금·공매도·이체)가 막혀 있어서"였고, 실제 수익을 냈다는 검증 가능한 보고는 찾지 못했다.

## Q1. 상장 시점 거래소 간 가격차와 소멸에 관한 연구가 있나 (Kaiko·CoinGecko·학계)

### Takeaway
분 단위 "상장 직후 가격차 소멸" 연구는 찾지 못했다. 대신 IOSG의 2026년 상장 추적(207건)이 **후발 거래소 상장가가 선발 거래소 대비 업비트 +27.4%, 빗썸 +19.4%, 바이낸스 무기한 +11.5%** 높게 시작하고 이후 7~30일 하락한다는 일 단위 근거를 준다. 한국 거래소는 평균 약 28일 늦게 상장한다 — 차익 기회가 있다면 "가격차"보다 "상장 시차 이벤트 트레이드"에 가깝다.

### Cited Findings
- IOSG(Xinyang·Ethan) 2026-01~5월 중순, 상장 207건·고유 토큰 92개, 대상 Coinbase·Binance 현물·Binance 무기한·Bybit·OKX·Bithumb·Upbit (Odaily 2026-06-02 게재) — [Odaily/IOSG](https://www.odaily.news/en/post/5211125)
  - 최초 상장(pioneer) 비율: Coinbase 67%, OKX 55%, Binance 무기한 48%, Bybit 39%, Binance 현물 28%. 빗썸 상장의 85%는 후발. 업비트 평균 상장 순위 4.44.
  - 한국 거래소는 선발 거래소 대비 평균 약 28일 늦음. Binance 무기한은 현물 상장 후 평균 4.9일(후발 17건 중 10건은 0~2일 내).
  - 후발 상장 시 시초가(선발 거래소 가격 대비): Binance 무기한 +11.5%, Binance 현물 약 −10%, 빗썸 +19.4%, 업비트 +27.4%.
  - 상장 후 평균 수익률: 어떤 거래소도 30일 평균 양수 없음. 업비트 7일 −13.5%, 30일 −25.7%. 무기한만 상장된 토큰 7일 −9.4%, 14일 −21.0%.
  - 사례 ROBO: Binance 무기한 2/27 $0.022 시작, 첫날 +80% 이상, Binance 현물 $0.0493(3/5), 빗썸 상장일 $0.0303(3/18).
- Four Pillars: 2025년 업비트·빗썸·바이낸스 신규 상장 첫날 매수 시 평균 약 −70% (업비트 −69.5%, 빗썸 −69.1%) [스니펫] — [Four Pillars](https://research.4pillars.io/en/research/2025-korean-cex-listings-post-mortem)
- MOVE(2024-12-10): 업비트 약 $2.60 vs 바이낸스 약 $1.20 vs OKX 약 $1.05(약 117% 차이, 헤드라인 "150%"는 이 가격으로 재현되지 않음). 코인원이 먼저 상장하자 업비트·빗썸이 상장 시각을 늦췄고, OKX·Bitget이 MOVE 출금을 막아 차익 경로가 잠김. 이후 업비트 약 $0.9로 반락해 바이낸스($1.05)보다 낮아짐 [스니펫, TechFlow 기사 요약] — [TechFlow](https://www.techflowpost.com/en-US/article/22180), [뉴시스](https://www.newsis.com/view/NISX20241210_0002991535)

### Inferences
- 후발 상장 프리미엄(+11~27%)은 "선발 거래소에서 사서 후발 거래소로 보내 판다"는 이체 차익의 크기다. 하지만 상장 직후 입금 지원·트래블룰 화이트리스트·네트워크 혼잡 때문에 이체가 늦고, 그 사이 가격이 7일 −13% 수준으로 빠지므로 **헤지 없이 이체하면 손실 가능성이 크다**. 헤지 수단(바이낸스 무기한 숏)이 이미 있는 토큰만 후보가 된다.
- 바이낸스 무기한이 선발(48%)이라 "무기한 먼저·현물 나중" 패턴에서 현물 상장 전 무기한 숏 + 상장 후 청산은 펀딩·스퀴즈 위험을 지는 방향성 거래에 가깝다(이 프로젝트 M2에서 본 숏다리 +100% 스퀴즈 16건과 같은 위험).

### Gaps
- Kaiko·Amberdata·CoinGecko의 "상장 후 수 분 내 거래소 간 가격차·반감기" 정량 연구는 찾지 못했다. 직접 측정하려면 각 거래소 상장 공지 시각 + 1분봉/체결 데이터가 필요(이 프로젝트의 바이낸스 1분봉·업비트 API로 가능).
- 프리마켓 무기한(Hyperliquid·Aevo·Binance pre-market) 가격이 실제 상장가와 얼마나 차이났는지의 체계적 자료는 찾지 못했다.

## Q2. 2025-10-10 폭락과 유사 이벤트 때 거래소 간 가격차 — ADL·출금 중단을 감안하면 실제로 거래 가능했나

### Takeaway
10/10에는 **단일 거래소 내부 가격만 붕괴**했다: 바이낸스에서 USDe $0.65(타 거래소·온체인은 거의 $1), wBETH·BNSOL은 기초자산 대비 80~90% 할인, 약 40분 지속. 크기는 컸지만 원인이 그 거래소의 호가 증발·자체 마크가격이었고, 기존 포지션이 같은 가격으로 청산되던 시점이라 **사전에 양쪽 거래소에 담보와 재고가 있는 팀만** 잡을 수 있었다. 차익 수익을 검증 가능한 형태로 보고한 출처는 없다.

### Cited Findings
- Galaxy Research(2025-10-15): 24시간 청산 190억 달러 이상(사상 최대, 이전 최대 2021-04-17 약 100억 달러), 청산의 약 75%가 Hyperliquid·Bybit. BTC 장중 약 −10%, ETH 약 −13% — [Galaxy](https://www.galaxy.com/insights/research/cryptos-flash-crash-liquidation-binance-adl-auto-deleveraging)
- 같은 글: 바이낸스 USDe 약 $0.65, 다른 대부분 거래소에서는 액면가. Ethena 민트/상환은 정상 작동. wBETH 저점 약 $430(ETH 대비 80~90% 할인, 2분 안에 약 80% 하락), BNSOL 저점 약 $34.90(7분에 걸쳐 약 80% 하락). 시간대(UTC): 21:20~21:42 USDe 하락 시작, 21:42~21:51 저점, 이후 USDe가 먼저 페그 회복 — [Galaxy](https://www.galaxy.com/insights/research/cryptos-flash-crash-liquidation-binance-adl-auto-deleveraging)
- 같은 글: 바이낸스는 가격 기반 → 상환가치 기반 담보 평가로 전환 중이었으나 완료 전이었다고 설명. 보상 약 3억 달러, 시장조성자용 1억 달러 저리 대출. 입출금·API 장애나 차익 가능 여부는 다루지 않음 — [Galaxy](https://www.galaxy.com/insights/research/cryptos-flash-crash-liquidation-binance-adl-auto-deleveraging)
- 21Shares(2025-10-20): 바이낸스 USDe 괴리 약 40분 지속. 원인: 시장조성자 유동성 철수, 바이낸스 마진 시스템이 자체 현물가로 담보 평가 → 자동 청산이 매도 압력 추가, 거래소 고유 마크가격(DeFi는 다중 출처 TWAP 오라클). USDe 시총 148억 → 126억 달러(10/10→10/12). 차익 수익 수치는 없음 — [21Shares](https://www.21shares.com//research/why-did-ethenas-stablecoin-remain-stable-onchain-but-depegged-on-binance)
- Curve·Uniswap에서 USDe 괴리는 0.3% 미만이었다는 보도 [스니펫] — [Payment Expert](https://paymentexpert.com/2025/10/13/when-stablecoins-lose-their-pegs/); 바이낸스 보상 2.83억 달러 [스니펫] — [CryptoBriefing](https://cryptobriefing.com/ethena-usde-drops-binance-recovery/)
- Kaiko: Kraken BTC-USD가 21:27경 호가가 비면서 $100,000까지 하락(Kaiko 기준가는 그보다 높음), 여러 거래소에서 중간가 근처 매수호가가 거의 사라지고 4%·10% 바깥에 유의미한 매수호가 [스니펫, Kaiko 원문은 앱 리다이렉트로 열지 못함] — [Kaiko](https://research.kaiko.com/insights/cryptos-pricing-problem-laid-bare); 6개월 뒤에도 BTC·ETH·XRP·SOL 유동성 미회복 [스니펫] — [Whale Alert/Kaiko](https://whale-alert.io/stories/b3a4016c6bb5b0/Kaiko-Liquidity-for-BTC-ETH-XRP-and-SOL-still-impaired-six-months-after-Oct-10-flash-crash-XRP-liquidity-has-not-recovered-to-pre-crash-levels)
- Hyperliquid ADL: 10/10에 ADL로 21억 달러 규모 포지션 종료, 공개 데이터 재현 시 정책상 과잉 청산 약 4,500만~5,170만 달러 추정(arXiv 2602.15182) [스니펫]; Gauntlet 보고서는 약 6.5억 달러 초과 손실 주장, Hyperliquid 측은 반박 [스니펫] — [arXiv](https://arxiv.org/pdf/2602.15182.pdf), [Protos](https://protos.com/outdated-algorithm-caused-650m-excess-losses-on-hyperliquid-report)

### Inferences
- 실행 가능 조건: USDe를 $0.65에 사서 다른 곳에서 $1에 팔려면 (a) 바이낸스에 USDT 잔고, (b) 다른 거래소/온체인에 USDe 재고 또는 바이낸스 출금→Ethena 상환 경로가 필요. 40분 안에 출금·상환까지 끝내기는 어렵고, 대신 "바이낸스 매수 + 타 거래소 매도(사전 재고)"만 현실적. 소규모 팀이 이벤트용으로 양쪽에 놀리는 재고를 두는 비용(기회비용·거래소 위험)이 문제.
- 더 큰 위험은 반대편: 같은 시각 무기한 헤지 다리가 ADL로 강제 종료되면 헤지가 사라진다. Hyperliquid·바이낸스 모두 ADL이 걸렸으므로 "양 거래소 반대 포지션" 형태 차익은 10/10 같은 날 한쪽 다리를 잃을 수 있다.
- 이 사건의 교훈은 "단일 거래소 자체 가격으로 담보를 평가하는 래핑 토큰·스테이블"이 이벤트 시 가장 크게 벌어진다는 점. 감시 대상 후보: 거래소 발행 LST(wBETH·BNSOL 등), 합성 달러(USDe) 의 거래소별 호가.

### Gaps
- 10/10 동안 바이낸스 출금이 실제로 가능했는지, 어느 거래소 API가 멈췄는지 1차 자료를 찾지 못했다.
- 이벤트 중 차익으로 수익을 냈다는 검증 가능한 보고(팀·금액)는 없음. 트위터 일화 수준만 존재(미확인이라 제외).
- 2024~2026 다른 이벤트(2024-08-05 엔캐리 청산 등)의 거래소 간 가격차 정량 자료는 이번 조사에서 확보하지 못했다.

## Q3. 스테이블코인 베이시스·디페그 (USDT/USDC/USDe 거래소별 견적 차이)

### Takeaway
평상시 USDT/USDC 거래소 간 차이 자료는 찾지 못했다. 확인된 큰 괴리는 10/10 바이낸스 USDe(−35%, 약 40분)와 그 이후 바이낸스 USDe $0.92 순간 괴리 정도이며, 모두 **바이낸스 단일 호가에 국한**됐다.

### Cited Findings
- 10/10 USDe: 바이낸스 $0.65, 온체인·다른 거래소 거의 액면, 약 40분 — [21Shares](https://www.21shares.com//research/why-did-ethenas-stablecoin-remain-stable-onchain-but-depegged-on-binance), [Galaxy](https://www.galaxy.com/insights/research/cryptos-flash-crash-liquidation-binance-adl-auto-deleveraging)
- 별도 사건으로 바이낸스 USDe $0.92 순간 괴리 보도(10/10과 다른 시점) [스니펫, KuCoin 블로그 = 거래소 자료] — [KuCoin](https://www.kucoin.com/blog/usde-depeg-binance-0-92-1011-contagion-risk)
- Ethena 창업자: "단일 거래소가 가장 깊은 유동성 풀과 어긋난 것이지 디페그가 아니다" [스니펫] — [CryptoSlate](https://cryptoslate.com/usdes-price-glitch-on-binance-raises-structural-stability-concerns/)

### Inferences
- 합성 달러 괴리 차익은 "민트/상환 권한(화이트리스트·KYC)이 있는 주체"가 가장 유리. 개인·소규모 팀은 상환 경로가 없거나 느려 거래소 간 재고 이동에 의존해야 한다.
- 메이저 스테이블 간(USDT↔USDC) 평상시 차이는 bp 수준일 것으로 보이나 출처 미확보 → 단정 금지.

### Gaps
- Kaiko·Amberdata의 2024~2026 거래소별 USDT/USDC 프리미엄 시계열을 열어 확인하지 못함.
- Hyperliquid(USDC 담보) vs 바이낸스(USDT 담보) 가격 차이 중 USDT/USDC 환율 몫을 분리한 자료 없음.

## Q4. 롱테일 알트·소형 거래소(MEXC·Gate·LBank·BingX) — 입출금 중단 포함

### Takeaway
입출금 중단은 흔하고(MEXC 공지가 수천 건 수준으로 쌓임), 중단 시 가격차가 생기는 구조는 MOVE 사례로 확인되지만, **소형 거래소 롱테일 가격차의 크기·지속 시간을 정량화한 자료는 찾지 못했다.**

### Cited Findings
- MEXC는 프로젝트 요청·네트워크 업그레이드·지갑 점검으로 입출금을 일시 중단하며(예: ARC 2025-08, MEMESAI 2025-10), 점검 중 입금은 자산 유실 위험이 있다고 안내 [업체] [스니펫] — [MEXC 공지](https://www.mexc.com/en-TH/announcements/article/suspension-of-arc-deposits-and-withdrawals-17827791528044), [MEXC 도움말](https://www.mexc.com/support/article/what-to-do-when-deposits-withdrawals-are-paused-due-to-wallet-maintenance-17827791526229)
- MEXC는 토큰별 입출금 상태 페이지를 공개 [업체] — [MEXC 상태](https://www.mexc.com/assets/status)
- MOVE: 가격차 발생 직후 OKX·Bitget이 출금을 닫아 차익 경로 봉쇄 [스니펫] — [TechFlow](https://www.techflowpost.com/en-US/article/22180)

### Inferences
- "입출금 중단 → 가격차 확대"는 원인-결과가 겹친다: 가격차가 큰 종목은 대개 이체가 막힌 종목이다. 실행 가능한 형태는 이체가 아니라 **두 거래소에 미리 깔아둔 재고로 동시 매수·매도**(재고 재조정은 나중) 뿐이고, 그 재고는 소형 거래소 신용위험에 노출된다.
- 상태 페이지 API(MEXC 등) + 바이낸스 무기한 가격을 함께 보는 "중단 감지 → 가격차 기록" 수집기는 데이터가 없으니 직접 만들어야 하는 영역(이 프로젝트의 수집기 패턴 재사용 가능).

### Gaps
- LBank·BingX·Gate 관련 정량 자료 없음.
- 소형 거래소 가격이 메이저 대비 얼마나 자주 몇 % 벌어지는지, 호가 깊이로 실제 체결 가능한 금액이 얼마인지 자료 없음.

## Q5. CEX–무기한 DEX 가격차 (Hyperliquid·Aster·Lighter·dYdX), 오라클·마크가격, 펀딩 주기 차이

### Takeaway
Hyperliquid ETH 무기한은 바이낸스 대비 평균 약 −3.8bp(개인 분석, 비검증) 수준으로 메이저 코인 가격차는 수수료 이하다. 구조적 차이는 **펀딩 주기(Hyperliquid 1시간 지급, 8시간 기준 금리 / 바이낸스 대부분 8시간)** 와 오라클(CEX 현물 가중 중앙값)이다. 의미 있는 가격차는 기초시장이 닫힌 주말의 금·은 등 HIP-3 상품에서 보고됨(중앙값 75~78bp).

### Cited Findings
- Hyperliquid 공식 문서: 펀딩은 매시간 지급, 8시간 기준으로 계산해 시간당 1/8 지급. F = 평균 프리미엄 + clamp(금리 − 프리미엄, −0.05%, +0.05%). 금리 8시간 0.01% 고정(연 11.6%, 숏에 지급 방향). 프리미엄은 5초마다 샘플링해 1시간 평균. 상한 시간당 0.5%(4%/8h 상당). 오라클 = 각 검증자가 계산한 CEX 현물가의 유동성 가중 중앙값(거래소·가중치는 문서에 미기재) — [Hyperliquid Docs](https://hyperliquid.gitbook.io/hyperliquid-docs/trading/funding)
- 개인 연구 페이지(비동료심사): HL ETH-PERP vs 바이낸스 ETHUSDT 현물 평균 −3.8bp(무기한 vs 현물 혼합 비교라 "오가격 아님"이라고 저자 스스로 표기), 10초 시차 교차상관 바이낸스→HL 0.28, HL→바이낸스 0.22. 기간·최대값·반감기·수수료 차감 결과는 미제시 — [jthorvaldur](https://jthorvaldur.github.io/hyperliquid/research.html)
- 주말 금·은 무기한: Hyperliquid가 바이낸스 대비 중앙값 약 75bp(금)·78bp(은) 프리미엄, 평일엔 0 근처 [스니펫, TechFlow/CryptoSlate] — [CryptoRank](https://cryptorank.io/news/feed/3a1d8-hyperliquid-gold-perps-front-ran-cme-after-iran-strikes-and-the-monday-gap-exposed-a-new-weekend-leader)
- 30일 평균 일 누적 펀딩 바이낸스 3.5bp/일 vs Hyperliquid 1.4bp/일 [스니펫, CoinEx = 거래소 자료] — [CoinEx](https://www.coinex.com/en/insight/report/the-web3-perpetual-pivot-part-2-the-liquidity-mirage-and-institutional-friction-in-onchain-tradf-69ca74086870450a8733a03d)
- 10/10 청산의 약 75%가 Hyperliquid·Bybit — [Galaxy](https://www.galaxy.com/insights/research/cryptos-flash-crash-liquidation-binance-adl-auto-deleveraging)

### Inferences
- 메이저 코인 HL–바이낸스 가격차(수 bp)는 왕복 수수료(테이커 기준 양쪽 합 약 8~10bp)보다 작아 가격 차익은 안 된다. 남는 것은 **펀딩 차익**: 같은 코인 HL 롱/바이낸스 숏(또는 반대)으로 두 거래소 펀딩 차이를 받는 구조. 이 프로젝트 M0 펀딩 캐리와 같은 비용 구조(진입·청산 수수료가 수익의 상당 부분)를 그대로 적용해 검증해야 한다.
- 시간 단위 펀딩 vs 8시간 펀딩 차이는 정산 직전 포지션 조정으로 잡을 수 있다는 주장이 많지만, 위 출처들 중 수수료 차감 수익을 보인 곳은 없다.
- 주말 금·은처럼 "기초시장 휴장 중 한쪽만 거래되는 상품"에서 bp 수십 단위 괴리가 생기지만, 이는 차익이 아니라 월요일 개장가 방향성 위험이다.

### Gaps
- Aster·Lighter·dYdX vs 바이낸스 가격차·펀딩차 정량 자료를 찾지 못했다.
- Hyperliquid 오라클에 포함되는 CEX 목록·가중치 1차 자료 미확인.
- HL–바이낸스 펀딩 차익의 수수료 후 실측 수익률 출처 없음 → 이 프로젝트 데이터(바이낸스 펀딩 보유 + HL 공개 API 펀딩 이력)로 직접 계산 필요.

## Q6. 김치 프리미엄 2024~2026 수준과 한국 개인의 법·운영 제약

### Takeaway
김프는 2025년 2월 +7.9%를 정점으로 줄었고, **2026년은 221일 중 123일이 역프리미엄**(CryptoQuant 집계 이래 처음)으로 바뀌었다. 법적으로 개인이 자기 돈으로 하는 차익거래는 처벌이 어렵다는 게 현재 해석이지만, 원화↔외화 이동(해외 송금 한도·증빙)과 트래블룰상 출금 가능 해외 거래소 제한이 실제 병목이다.

### Cited Findings
- 아시아경제(2026-08-11, CryptoQuant 지수): 2026년 최고 +4.05(1/30), 2025년 최고 +7.92(2025-02-04), 2026-06-08 −3.70, 2025-07-22 −2.02, 2026-08-01~09 평균 −0.48. 2026년 221일 중 123일 역프리미엄 — 2020-07 집계 시작 이래 처음 역프 일수가 더 많음. 최장 역프 연속: 2026-06-20~07-24 35일, 2026-05-20~06-18 30일(이전 기록 2025-07-08~30 23일) — [아시아경제](https://view.asiae.co.kr/en/article/2026081108355576502)
- 같은 기사: 원인으로 디지털자산기본법 지연, 내년 가상자산 과세 예정, 주식시장 이동(코스피 6,299.66, 전년 대비 +96.4%), 토큰화 주식·SK하이닉스 ADR 연동 무기한을 제공하는 해외 거래소로의 이동. 2026년 2분기 국내 5대 거래소 거래대금 전년 대비 −49.5%(1,464.3억 달러, CoinGecko) — [아시아경제](https://view.asiae.co.kr/en/article/2026081108355576502)
- 2025년 초 미국 관세 위협 시기 김프 10개월 최고 약 9% [스니펫, 날짜는 원문 미확인] — [The Block](https://theblock.co/post/338432/south-koreas-bitcoin-kimchi-premium-soars-to-10-month-high-amid-trump-led-tariff-war-concerns); 2025년 11월 말 약 1~2% [스니펫, CryptoQuant 인용] — [KuCoin News](https://www.kucoin.com/news/flash/korea-s-crypto-market-volatility-key-insights-for-traders)
- Kaiko: 한국 시장 BTC 프리미엄 평균 2~3%, 차익 규제 장벽 때문, 업비트 2025년 점유율 약 70% [스니펫, 보고서 날짜 미확인] — [Kaiko](https://www.kaiko.com/resources/the-state-of-the-korean-crypto-market)
- 헤럴드경제(2026-08-27): 현행 외국환거래법상 비트코인 같은 일반 가상자산은 '외국환'이 아니어서 단순 이전은 규제 밖일 여지. 타인 자금 모집·의뢰 거래는 무등록 외국환업무로 처벌 가능하나 **개인 자기자금 차익거래는 규제 적용이 어렵다**. 기준 금액 이하로 나눈 거래는 형사처벌이 어려워 무죄 판례 존재. 유죄 사례: 3,239회·약 385억원(2016~17), 944회·약 36.5억원(수수료 약 3,600만원), 보이스피싱 연계 1,327만 USDT(약 175억원, 대법 2025도4431) — [헤럴드경제](https://www.heraldk.com/article/2026082722291439122)
- 외국환거래법 개정으로 가상자산이전업무 등록 의무·무등록 시 징역 3년 신설 보도, 적용 범위(스테이블코인·DEX 포함 여부)는 대통령령에 달림 [스니펫] — [로타임즈](https://www.lawtimes.co.kr/news/articleViewAmp.html?idxno=228190)
- 해외 송금: 2021년 기준 증빙 없이 건당 5,000달러·연 5만 달러, 일부 은행 비대면 월 1만 달러 [스니펫, 2021년 자료 — 현행 확인 필요] — [이코노미스트](https://economist.co.kr/article/view/ecn202104140030)
- 관세청 5년간 김프 환치기 28건·1.2조원 적발 [스니펫] — [뉴스토마토](https://newstomato.com/ReadNews.aspx?no=1305654)
- 트래블룰(2022-03-25 시행): 100만원 이상 이전 시 송·수신인 정보 제공. 업비트 등 DAXA 회원사는 출금 가능 해외 VASP 명단을 따로 관리, 연동 전까지 바이낸스 등으로 출금 불가였음. 등록된 개인 지갑 출금은 허용 [스니펫, 2022년 자료] — [블록미디어](https://www.blockmedia.co.kr/archives/415576), [토큰포스트](https://www.tokenpost.kr/article-88025)

### Inferences
- 2026년 김프 −0.5%~+4% 범위면, 왕복(국내 매수·해외 매도 + 원화↔USDT 환전 + 출금 수수료 + 시간 위험)을 빼고 남는 게 거의 없다. 김프 차익은 "상시 전략"이 아니라 신규 상장(MOVE형 +100% 이상, IOSG 업비트 상장 시초 +27%)이나 거시 이벤트 시기 일시 확대에만 남는다.
- 실제 병목은 법이 아니라 원화 반출입: 해외에서 산 코인을 국내에 팔아 생긴 원화를 다시 해외로 보내려면 은행 송금(한도·증빙)이 필요하다. 그래서 개인 김프 차익은 회전이 막혀 1회성이 된다. 역프 국면에서는 반대로 국내 매수·해외 매도 후 USDT를 국내로 가져오는 방향이라 원화 송금 제약을 덜 받는다.
- 무기한 헤지(바이낸스 숏) + 국내 현물 매수로 가격 위험을 없애고 "김프 수렴"에만 베팅하는 구조가 이론상 가능하지만, 수렴 시점이 불확실(역프 35일 연속 사례)해 펀딩·자본 묶임 비용이 든다.
- 이 내용은 기사 기반 요약이며 법률 판단이 아니다.

### Gaps
- 2025~2026 현행 개인 해외송금 한도·증빙 기준 1차 자료(기재부·은행) 미확인.
- 2025년 법인 가상자산 계좌 허용 로드맵, 디지털자산기본법 진행 상황이 차익에 주는 영향은 이번 조사 범위에서 확인하지 못했다.
- 김프 차익으로 개인·팀이 수익을 냈다는 검증 가능한 보고는 찾지 못했다(유죄 판례는 수수료 1~1.5%를 받은 대행업 사례뿐).
