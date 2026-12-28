# 실무자들은 거래소 간 차익거래로 어떻게 돈을 버는가 (USDT 무기한, CEX·Hyperliquid, 2024~2026)

> 조사일 2026-11-29. 실제로 연 출처만 인용했다. 공개 자료에 **감사받은 P&L은 없었다.** 출처 등급:
> [1차 측정] 직접 데이터·방법론 공개 / [실무자 전언] 실무자 발언(증빙 없음) / [업체·홍보] 자사 제품과 이해관계 / [2차] 기사·요약.

## 1. 경험 많은 실무자들은 거래소 간 가격 차익이 아직 수익이 난다고 보는가, 누구에게 나는가

### Takeaway
공개 자료가 대체로 가리키는 방향은 같다. 테이커/테이커 "가격차 줍기"는 2023년 무렵 인프라 없는 참여자에게는 끝났다. 지금 남은 형태는 메이커가 끼는 구조(XEMM), 사전에 넣어 둔 재고, 수 bp 수준의 통계적 수렴 베팅, 그리고 작은 거래소의 리베이트다. 다만 이 결론을 받쳐 주는 공개 수치 증거는 얇고, 대부분 정성적 증언이다.

### Cited Findings
- B2C2 창업자 Max Boonen은 속도 우위가 있으면 "can make more money than others"라고 하면서도 "Speed only matters to a handful of players"라고 했다. 가격 괴리는 속도 말고 김치 프리미엄 같은 구조적 비효율에서도 생긴다고 덧붙였다. [2차·실무자 인터뷰, 2023-12, 맥락용] — [The Block](https://www.theblock.co/post/267317/a-need-for-speed-how-major-traders-and-venues-think-about-latency-in-todays-crypto-market)
- 같은 기사에서 Selini Capital의 Alexander는 "most of the price discovery is happening in large hubs, especially Tokyo AWS"라고 했다. Auros의 Hingston은 트레이더와 거래소가 AWS EC2 Cluster Placement Group을 공유해 물리적으로 붙어 있을 수 있다고 언급했다. — [The Block](https://www.theblock.co/post/267317/a-need-for-speed-how-major-traders-and-venues-think-about-latency-in-todays-crypto-market)
- Quant Arb(algos.org, 2024-07)는 거래소 간 무기한 차익이 "not even technically a pure arbitrage"라고 썼다. 두 무기한의 스프레드에 진입 임계를 두고 평균에서 청산하는, 페어트레이딩형 수렴 베팅이라는 뜻이다. 예시로 OKX SOL 무기한이 바이낸스보다 꾸준히 높게 거래된다는 점을 들었다. 단순 버전은 "don't work so well in the modern market", 비용을 빼면 마진은 수 bp, 알파의 상당 부분은 지연에 달렸다고 했다. 메이커/테이커 실행 파트(Part 3)는 유료 구간이라 확인하지 못했다. [실무자 블로그·부분 열람] — [algos.org Small Trader Alpha #6](https://www.algos.org/p/small-trader-alpha-6-perpetual-arbitrage)
- Quant Arb "Ultimate Crypto Latency Guide"(2026-02) 미리보기: 차익거래에는 경쟁자가 거의 항상 있고 "having even a mild latency edge is often enough to thrash the competition"이라고 했다. 최적화 대부분은 클라우드 네트워크 엔지니어링이다. 목차에 WS Rotate, FIX feed, Machine Gun Orders가 있으나 본문은 유료다. — [algos.org](https://www.algos.org/p/ultimate-crypto-latency-guide)
- 익명 실무자 여럿의 대화를 정리한 글(2025-08)은 바이낸스 최유동 페어(BTC·ETH·XRP)에서 순수 HFT 마켓메이킹이 "very, very difficult"하다고 했다. 경쟁자로 Jump와 Tower를 지목했고, 바이낸스 체결은 역선택을 당하기 일쑤라고 했다. 대안으로 작은 거래소 분산, 거래소 간 차익, 수 초 단위의 "sub-HFT"를 꼽았다. [실무자 전언·증빙 없음] — [mlquants Substack, Empirical Notes #3](https://mlquants.substack.com/p/empirical-notes-3-market-making-in)
- HTX에 올라온 실무 칼럼: 차익거래자는 주로 테이커로 거래소 간 가격차·펀딩차를 먹고, 마켓메이커는 메이커 호가로 스프레드를 먹는다. 테이커형 차익은 양쪽에 증거금을 둬야 해서 명목 자본 효율이 절반이 되고, 테이커 수수료가 높다. 남은 작은 미헤지 조각은 그냥 들고 가는 편이 낫다고 한다. 테이커로 억지로 정리하면 슬리피지가 그 위험보다 크기 때문이다. [거래소 게시 칼럼·저자 미확인, 원문 본문 로드 실패로 검색 스니펫 기준] — [HTX](https://www.htx.com/news/two-survival-structures-of-market-makers-and-arbitrageurs-8BcFpx1G/)
- Base58Labs(2026)는 "circa 2023"에 기관 인프라 없는 단순 차익이 끝났다고 주장한다. 살아남는 용량은 주요 페어 기준 겹치는 호가 깊이 "first $100K to $500K" 정도이고, $500K를 넘으면 순 엣지가 "Often negative"라고 한다. 비용표(스프레드 3~12bp, VIP 양쪽 테이커 2~10bp, 슬리피지 1~8bp, 실행 위험 1~3bp)에는 데이터 출처나 방법론이 없다. [업체·홍보, 예시 수치] — [Base58Labs](https://base58labs.com/research/who-eats-the-spread-the-microstructure-of-cross-exchange-arbitrage-in-2026)
- 옥스퍼드 계열 연구(Albers·Cucuringu·Howison·Shestopaloff, 2025-02, v2 2025-11)는 바이낸스 BTC 선형 무기한에서 실제 라이브 주문 실험을 했다. 메이커 체결 확률이 직후 단기 수익률과 "negatively correlated"(역선택)였고, 테이커 전략은 "the main hurdle"이 테이커 수수료였다. 흔히 거론되는 자연 전략들은 "highly unprofitable"이었다. [1차 측정·학술, 초록만 열람] — [arXiv 2502.18625](https://arxiv.org/abs/2502.18625v1)
- 개인 오픈소스 실험: 바이낸스·바이빗 BTC/ETH 옵션이 Deribit에 뒤처지는지 지연 반영 페이퍼트레이딩으로 시험한 결과 "Verdict: no edge"였고, 23.6만 건 중 승자는 4건이었다. 옵션이라 대상은 다르지만 테이커 지연 차익이 비용을 못 넘는다는 같은 패턴이다. [1차·개인, 저장소 설명만 열람] — [GitHub ayushk2s](https://github.com/ayushk2s/CRYPTO-OPTIONS-LATENCY-ARB)
- 한 거래소의 측정에서는 두 다리 테이커 왕복 비용 14bp가 관측된 최대 괴리(SOL 5.16bp)보다 컸다. 같은 거래소들까지의 RTT는 9~291ms(중앙값 약 110ms)로 흩어져 있었다. [개인 블로그·1차 측정] — [DEV Community](https://dev.to/baobabfieldpress/cross-exchange-arbitrage-is-a-clock-problem-until-you-price-the-fee-7em)
- "2026년에도 수익 난다"는 류의 가이드(BJF Trading Group 등)는 봇 판매 홍보물이라 근거로 쓰지 않았다. — [BJF](https://bjftradinggroup.com/crypto-arbitrage/)

### Inferences
- 증언들이 그리는 구조는 이렇다. 상위 페어의 지연 경쟁은 소수 HFT(Jump·Tower·Wintermute 급) 몫이다. 소형 팀은 ① 작은 거래소에서 리베이트를 받으며 메이킹하고 큰 거래소에서 헤지하거나, ② 수 초~분 단위 수렴·리드래그로 가거나, ③ 펀딩·베이시스 같은 느린 차익으로 간다.
- "누구에게 수익이 나는가"에 대한 공통 답은 메이커 수수료가 0 이하이고, 재고를 미리 넣어 두고, 도쿄 AWS에 있는 팀이다.

### Gaps
- Wintermute·GSR·Keyrock·Flowdesk·Amber의 거래소 간 차익 실행 방식을 수치로 밝힌 공개 글은 찾지 못했다. 이들의 공개물은 대체로 마켓메이킹 서비스 홍보다.
- Reddit r/algotrading·r/quant의 1차 체험담은 검색에 걸리지 않았다(검색 도구가 Reddit을 거의 반환하지 않음).
- 팟캐스트(Flirting with Models, Chat With Traders) 녹취는 이번 범위에서 열지 못했다.

## 2. 실행 방식: 테이커/테이커 vs XEMM(메이커/테이커) vs 메이커/메이커, 호가 폭·취소 로직

### Takeaway
공개된 표준 구현(Hummingbot)을 보면 XEMM은 "얇은 거래소에 메이커 호가 → 체결 즉시 깊은 거래소에서 시장가 헤지"다. 호가 폭은 헤지 거래소 가격 대비 min_profitability로 정하고, 수익성이 [min, max] 밖으로 나가면 취소·재호가한다. 메이커/메이커 실행을 수치로 공개한 자료는 찾지 못했다.

### Cited Findings
- Hummingbot XEMM v1: 메이커 호가는 테이커 거래소 가격보다 min_profitability만큼 넓게 놓는다(입력 1 = 1%). 메이커 체결은 "regardless of how profitable the hedge is at the moment" 테이커 쪽에서 시장가로 즉시 헤지한다. 즉 헤지가 손실일 수 있다는 점을 문서가 스스로 경고한다. 기본값은 order_size_taker_volume_factor 25%(헤지 가능 물량의 25%만 호가), anti_hysteresis_duration 60초(호가 수정 최소 간격), slippage_buffer 5다. 취소 순서는 수익성 → 잔고 → 테이커 가격·깊이 대비 적정가 확인이다. — [Hummingbot XEMM v1 docs](https://hummingbot.org/strategies/v1-strategies/cross-exchange-market-making/)
- Hummingbot XEMM Executor(v2): 메이커 거래소에 지정가 1개를 둔다. 주문이 떠 있는 동안 순수익성을 다시 계산하고, min_profitability 아래나 max_profitability 위로 벗어나면 취소하고 target으로 다시 낸다(min ≤ target ≤ max). Condor 예시는 min_profitability 0.2%다. — [Hummingbot 검색 결과·Condor 문서](https://condor.hummingbot.org/executors/xemm-executor) / [XEMM Executor 개요](https://hummingbot.org/strategies/v2-strategies/executors/xemm-executor/)
- DWF Labs는 거래소 간 헤지를 "exchange arbitrage" 또는 "liquidity mirroring"이라 부른다. 얇은 거래소에서 체결되면 깊은 거래소에서 즉시 두 번째 다리를 실행하는 봇이 필요하다고 설명한다. [업체·홍보, 검색 스니펫] — [DWF Labs](https://www.dwf-labs.com/news/understanding-market-maker-hedging)
- 거래소 간 무기한 차익 자체는 진입 임계·평균 청산의 통계적 수렴 방식으로 설명된다(1절 Quant Arb).

### Inferences
- Hummingbot 기본 min_profitability 0.2%(20bp)는 여러분 측정의 θ 15~20bp와 같은 대역이다. 공개 툴의 기본 설계가 "넓게 걸고 체결되면 헤지"이고, 이는 θ를 크게 잡는 방향과 맞는다.
- anti_hysteresis 60초 같은 느린 재호가는 프로 수준(ms 재호가)과 거리가 멀다. 공개 툴 그대로 쓰면 역선택에 노출될 것으로 보인다(추론).

### Gaps
- 실무자가 실제로 쓰는 호가 폭(bp), 재호가 주기(ms), 메이커/메이커 실행 사례는 공개 자료에서 못 찾았다.

## 3. 필요한 지연(ms), 매칭엔진 위치, 아시아 리테일 지연

### Takeaway
"바이낸스 = AWS 도쿄(ap-northeast-1)"는 여러 자료가 일치하지만 공식 문서로 확인한 것은 아니다. 도쿄에 콜로케이션하면 바이낸스까지 네트워크 RTT는 1ms 안팎이고, 실무자 전언상 경쟁 구간은 전체 사이클 <20ms, 최상위는 <5ms다. 바이빗·OKX·비트겟의 엔진 위치는 공개 자료에서 확정되지 않았다.

### Cited Findings
- Glassnode Latency Monitor는 도쿄(다중 AZ)·서울·홍콩·싱가포르 등에서 바이낸스·비트겟·바이빗·OKX·업비트 등을 측정한다. 도쿄 콜로 프로브 기준 WebSocket ping 평균 약 0.7ms, FIX 요청 약 4.6ms이고, 차이는 주로 서버 측 처리다. 바이빗의 원 서버는 "probably" 아시아라고만 적혀 있다. 측정치는 네트워크 접근 지연이지 주문 체결 지연이 아니다. [1차 측정] — [Glassnode Latency Monitor about](https://latency.glassnode.com/cex/about)
- 실무자 전언(2025-08): 시세 수신 약 10ms면 빠른 편이다. 개인 단순 구성은 전체 왕복 <100ms, 최적화된 마켓메이킹은 전체 사이클 <20ms, 고급 클라우드 서버 콜로+최적화 코드는 <5ms다. [실무자 전언] — [mlquants](https://mlquants.substack.com/p/empirical-notes-3-market-making-in)
- Quant Arb는 바이낸스 실시간 호가 업데이트가 약 30ms 단위로 묶여 온다고 했다. 그래서 sub-100ms·sub-30ms 데이터 빈도를 논의한다. — [algos.org #6](https://www.algos.org/p/small-trader-alpha-6-perpetual-arbitrage)
- Quant Arb "Analysing Real Fills"(2026-05): 바이낸스 선형 선물 상위 50에서 4일간 실체결 약 3.5만 건을 수집했다. "AWS Tokyo near the Binance server"에 콜로한 저지연 코드로 호가를 갱신했지만 이것은 "only a reasonable job of latency optimisation"이라고 했다. 통계는 유료라 못 봤다. — [algos.org](https://www.algos.org/p/analysing-real-fills)
- 도쿄 베어메탈에서 AWS 도쿄 엔진까지 약 2ms라는 주장은 Zenlayer 자사 블로그다 [업체·홍보] — [Zenlayer](https://cloud.zenlayer.com/blog/crypto-trading-latency-tokyo). 0.6ms·5~12ms 같은 수치는 AI 생성 블로그라 신뢰도가 낮다 — [lzwjava](https://lzwjava.github.io/binance-aws-japan-trading-en).
- 2021년 Avelacom 자료(맥락용·구식)는 Bybit을 싱가포르 Global Switch, OKEx를 홍콩 Mega-i로 표기했다. 2024~26년 현재 위치는 확인하지 못했다. 바이빗이 Equinix TY11 도쿄라는 블로그 주장도 출처가 없다. — [STAC/Avelacom 2021](https://stacresearch.com/system/files/resource/files/GSL-Spring2021-Avelacom.pdf)
- 한 개인 측정에서는 같은 거래소군 RTT가 9~291ms(중앙값 약 110ms)였다. 측정 위치에 따라 지연이 크게 달라진다. — [DEV Community](https://dev.to/baobabfieldpress/cross-exchange-arbitrage-is-a-clock-problem-until-you-price-the-fee-7em)

### Inferences
- 한국 가정·사무실 회선에서 도쿄 AWS까지는 보통 수십 ms다(측정 근거 없음, 일반적 추정이라 Gaps 성격). 여러분 측정의 "30ms에서 손실, 0ms 근처에서만 +3~10bp"는 실무자 전언의 경쟁 구간(<20ms, 최상위 <5ms)과 일치한다. 도쿄 콜로 없이는 메이커-온-스포크 전략도 어렵다는 쪽을 지지한다.

### Gaps
- 바이빗·OKX·비트겟 매칭엔진의 정확한 리전·AZ를 밝힌 공식 문서는 못 찾았다(Glassnode 지도 페이지를 직접 보면 확인 가능할 수 있다).
- 서울 → 도쿄 실측 RTT는 Glassnode 서울 프로브 값을 직접 조회해야 한다.

## 4. CEX–Hyperliquid: 리드래그와 지연

### Takeaway
Hyperliquid는 바이낸스에 약 700~800ms 뒤처지고(16일, 29종목 전부), 원인은 블록 합의 구조다. 이 창은 바이낸스를 보고 HL의 낡은 메이커 호가를 테이커로 치는 쪽과, 그걸 막으려 호가를 취소·재호가하는 메이커 사이의 경쟁이다. HL의 주문→체결 중앙값은 도쿄에서도 884ms다.

### Cited Findings
- Arrakis(Arihant Nayyar, 2026): 2026-02-26까지 16일, 29개 무기한, 수정 Hayashi-Yoshida 추정, 100ms 격자. 바이낸스→HL은 29/29 선행, 약 700ms(BTC 약 800ms). Lighter→HL은 27/29 선행, 약 700ms. 바이낸스→Lighter는 23/29 선행, 약 100ms(격자 하한이라 상한값). 원인은 HyperBFT 블록 약 200ms 안에서의 매칭과, 메이커 낡은 호가의 취소·재호가가 두 블록에 걸치는 구조다. [1차 측정·업체 블로그] — [Arrakis](https://arrakis.finance/blog/crypto-price-discovery)
- Glassnode Hyperlatency: HL 검증인 24개가 도쿄에 몰려 있다. 2026-03 AWS 도쿄에서 주문→체결 중앙값 884ms(120샘플)로 HL 문서상 0.2초보다 훨씬 길었고, 대부분 서버 측 처리다. 버지니아 Ashburn은 약 1,079ms였다. [1차 측정 + 2차 기사] — [Glassnode Hyperlatency about](https://hyperlatency.glassnode.com/about), [Invezz 요약](https://invezz.com/en-ae/news/2026/03/30/hyperliquid-traders-in-tokyo-gain-200ms-edge-over-global-rivals/)
- 개인 리서치 메모(2026-05): HL ETH 무기한 vs 바이낸스 ETH 현물의 3.8bp 할인은 무기한-현물 베이시스이지 오가격이 아니라고 스스로 정정했다. 10초 해상도 리드래그는 바이낸스→HL 상관 0.28, HL→바이낸스 0.22로 차이가 작았다. 수수료 후 수익은 미보고다. [개인·미완성] — [jthorvaldur](https://jthorvaldur.github.io/hyperliquid/research.html)

### Inferences
- HL은 지연 창이 수백 ms로 길다. 그래서 서울에서 도쿄 AWS로 가는 팀에게 CEX 간(수 ms 경쟁)보다 상대적으로 열려 있을 수 있다. 다만 체결 자체가 약 0.9초 걸리므로 헤지 다리 위험이 커진다(추론, 수익성 증거 없음).

### Gaps
- CEX 헤지를 낀 HL 메이킹·테이킹의 실현 bp는 공개 자료가 없다.

## 5. 수수료·리베이트·자본 규모, 남은 엣지(롱테일·소형 거래소·변동성)

### Takeaway
리베이트 수치로 확인된 것은 Gate.io 상위 MM 3.5~5.5bp(전언) 하나뿐이다. 자본 규모나 공개 P&L은 없다. 엣지가 남은 곳으로는 작은 거래소, 변동성·디페그 이벤트, 페어트레이딩형 수렴이 반복해 언급된다.

### Cited Findings
- Gate.io는 상위 마켓메이커에게 3.5~5.5bp 리베이트를 준다고 하고, KuCoin은 더 후할 수 있다고 한다(수치 없음). 작은 거래소의 대가는 유동성 부족에 따른 자본 상한, 거래소마다 드는 통합 비용, 거래상대방 위험(잔고를 밤새 크게 두지 않는 전략이면 완화)이다. [실무자 전언] — [mlquants](https://mlquants.substack.com/p/empirical-notes-3-market-making-in)
- Quant Arb 예시처럼 거래소 간에는 지속적인 프리미엄(OKX > 바이낸스)이 있고, 2023년 USDC 디페그 때 Coinbase·KuCoin 괴리처럼 이벤트성 괴리도 있다. — [algos.org #6](https://www.algos.org/p/small-trader-alpha-6-perpetual-arbitrage)
- 용량: 주요 페어 BTC 괴리는 대략 $20만 깊이에서만 존재하고 $5M이면 소멸한다는 주장 [업체·예시] — [Base58Labs](https://base58labs.com/research/who-eats-the-spread-the-microstructure-of-cross-exchange-arbitrage-in-2026)

### Inferences
- 여러분 측정의 "메이커-온-스포크(바이빗·OKX·게이트) + 바이낸스 테이커 헤지"는 실무자들이 말하는 소형 거래소 리베이트 메이킹 + 대형 거래소 헤지 구조와 정확히 같은 꼴이다. 차이는 그들이 VIP·MM 리베이트(음의 메이커 수수료)와 도쿄 콜로를 전제로 한다는 점이다. 리테일 수수료(메이커 +1~2bp)와 30ms를 넣으면 손실이라는 결과는 이 전제와 모순되지 않는다.

### Gaps
- 실제 자본 규모, 월·연 수익, 감사 결과를 공개한 거래소 간 차익 팀은 없었다.
- 신규 상장 직후 괴리의 수익성을 정량화한 2024~26 공개 자료는 찾지 못했다.

## 6. 실패 모드: 역선택, 다리 위험, ADL, 거래소 마비

### Takeaway
2025-10-10 폭락이 대표 사례다. 다리 헤지가 거래소 리스크(ADL·담보 디페그·호가 소멸)로 깨질 수 있다는 것을 보여 줬다. 바이낸스 한 곳에서만 USDe가 $0.65, wBETH가 80% 넘게 디페그했다.

### Cited Findings
- Galaxy Research: 약 24시간에 청산 $190억 이상, 그중 약 75%가 Hyperliquid·Bybit이었다. ADL이 여러 거래소에서 발동해 "ADL trims winners" 식으로 이익 포지션(헤지 다리 포함 가능)을 강제 축소했다. 바이낸스에서만 USDe가 21:20 UTC부터 떨어져 약 $0.65까지 갔고(다른 거래소는 액면 유지), wBETH는 2분 안에 약 80%, BNSOL은 약 80% 하락했다. 바이낸스는 약 $3억을 보상하고 MM용 $1억 저리 대출을 시행했다. MM들은 노출을 줄이며 호가를 뺐다. [1차 리서치] — [Galaxy](https://www.galaxy.com/insights/research/cryptos-flash-crash-liquidation-binance-adl-auto-deleveraging)
- 바이낸스는 이 일을 거래소 실패가 아닌 매크로 탓으로 설명했다. — [Yahoo/CoinDesk 계열](https://finance.yahoo.com/news/binance-pins-cryptos-worst-ever-085054129.html)
- 역선택: 바이낸스 BTC 무기한에서 메이커 체결 확률과 이후 수익률이 음의 상관이다 — [arXiv 2502.18625](https://arxiv.org/abs/2502.18625v1). 바이낸스 체결은 대체로 역선택이다 — [mlquants](https://mlquants.substack.com/p/empirical-notes-3-market-making-in)
- 다리 위험: 한 다리만 체결되면 방향성 노출이 생기는 것이 주된 운영 위험이다 — [Liquidview 블로그, 업체](https://www.liquidview.app/blog/cross-exchange-arbitrage-dex). XEMM은 헤지를 손익과 무관하게 즉시 실행한다 — [Hummingbot](https://hummingbot.org/strategies/v1-strategies/cross-exchange-market-making/)

### Inferences
- 거래소 간 헤지 북은 한쪽 거래소 담보 가치가 따로 붕괴하면 증거금이 분리돼 있어서 이익 다리로 손실 다리를 받칠 수 없다. 백테스트에 이벤트일 정지·ADL 시나리오를 넣어야 한다.

### Gaps
- 10/10에 MM·차익 팀이 실제로 얼마를 잃었는지 확인된 수치는 없다(2차 기사는 추측성).

## 7. (부록) 한국 김프 차익 2024~2026 제약

### Takeaway
개인이 자기 돈으로 하는 차익거래 자체를 처벌할 근거는 모호하다는 견해가 있다. 하지만 허위 증빙 송금이나 반복적 대리 송금은 외국환거래법 위반·환치기로 적발되고 있다. 송금 한도는 2021년 기사 기준만 확인했다.

### Cited Findings
- 관세청은 5년간 김프 관련 환치기 28건, 약 1.2조 원을 적발했고 허위 인보이스 수법을 경고했다(2026-06 보도). — [뉴스토마토](https://newstomato.com/ReadNews.aspx?no=1305654)
- 외국환거래법 제8조(등록)·제27조의2(처벌)에 따른 무등록 외국환업무가 쟁점이다. 은행을 통한 본인 송금은 업무에 해당하지 않는다는 1심 판단 사례가 있다. [법률 칼럼] — [로톡](https://www.lawtalk.co.kr/posts/201582)
- 2026 국회 세미나에서는 디지털자산이 '외화'가 아니어서 제재 공백이 있다는 지적이 나왔고, 개정안이 계류 중이다. — [블록미디어](https://www.blockmedia.co.kr/archives/1042100)
- 송금 한도: 증빙 없이 건당 $5,000, 연 $50,000(2021 기사, 현재 기준 미확인). — [블루밍비트](https://bloomingbit.io/feed/news/8464)

### Gaps
- 트래블룰이 김프 차익 속도에 준 영향을 다룬 2024~26 실무 자료는 못 찾았다.

## 8. 우리 측정과의 대조 (바이낸스 허브 vs 바이빗·OKX·게이트, 2025~26)

### Takeaway
공개 증거 중 우리 측정과 어긋나는 것은 찾지 못했다. 방향은 모두 일치한다. 테이커/테이커는 비용을 넘지 못하고(개인 측정 14bp > 5bp, arXiv "taker fee가 주 장벽", 옵션 23.6만 건 중 4건), 메이커-온-스포크는 도쿄 콜로(<5~20ms)와 리베이트를 전제로 한다.

### Cited Findings
- 위 1·3·5절 출처 참조.

### Inferences
- 우리 결과 "200ms 테이커/테이커 손실, 메이커-스포크 θ15~20bp는 0ms 근처에서만 +3~10bp/체결, 30ms 손실"은 실무자 지연 기준(최적화 MM <20ms, 최상위 <5ms)과 Hummingbot 기본 폭(20bp)에 정합적이다.
- 반대 방향 증거(소형 팀이 리테일 지연으로 거래소 간 차익에서 꾸준히 수익을 냈다는 검증 가능한 공개 자료)는 없었다. 단, 이는 "없음의 증거"가 아니라 공개 자료의 부재다.

### Gaps
- 도쿄 콜로 + VIP/MM 수수료에서 실제 체결 markout을 공개한 자료(algos.org "Analysing Real Fills" 본문)는 유료라 수치를 대조하지 못했다.
