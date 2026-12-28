# 학술 문헌 보강(2차): 미확보 논문 본문·초록, Semantic Scholar 피인용 추적, Makarov & Schoar 본문 수치

작성 2026-11-29. `academic.md`(1차)에 이미 있는 내용은 반복하지 않는다.

**확인 수준**
- 본문 전체를 읽은 것:
  - Makarov & Schoar JFE 2020, LSE 저자 수락본 57쪽(PDF→텍스트, 4.2·4.4·7·8.2절 직접 확인)
  - John·Li·Liu 발표 슬라이드 28쪽(2025-01 박사 구술시험판. 논문 본문은 아님)
- 초록만 확인한 것:
  - Semantic Scholar API: Zhivkov 2편, Hu & Zhang
  - OpenAlex API: Schwertfeger & Vogt, Henker 외, Flowerday 외, Nemmi 외, Pindza 2편, Zhang 외, Rajendran & Singaravelu, Shu 외, Morin & Moore
- 메타데이터만 확인한 것(초록·본문 못 구함): Dai Min 외, Cosenza & Stalder, Alexander·Heck·Kaeck·Riordan(JBF 2026), Easley·O'Hara·Yang·Zhang(JFM 2026)
- 접근 실패:
  - SSRN 페이지는 curl과 WebFetch 모두 HTTP 403이었다.
  - MDPI 본문(PDF·HTML)도 403이었다. 그래서 Zhivkov 두 편은 초록 이상 확인하지 못했다.
  - Semantic Scholar는 4회 조회 뒤 429(요청 제한)로 막혀 일괄 초록 조회는 OpenAlex로 대신했다.

## 1. 1차에서 못 구한 논문: John·Li·Liu, Dai Min 외, Hu & Zhang, Cosenza & Stalder, Zhivkov 2편

### Takeaway
John·Li·Liu는 **80개 거래소(CEX+DEX) 일봉 종가** 기준으로 BTC 거래소 간 괴리가 크다고 보고한다. 그런데 일봉 종가 대 중앙값 방식이라 체결 가능한 차익과는 다른 측정이다. Hu & Zhang은 SSRN 판 제목이 바뀌었다. 차익 자체보다 "작은 거래소는 큰 거래소와의 차익거래에 유동성을 기댄다"는 산업조직 논문이다. Dai Min 외와 Cosenza & Stalder는 이번에도 초록을 확보하지 못했다. Zhivkov 두 편은 1차 내용 외에 IJFS 초록의 세부 문장 하나("스프레드는 정산 약 2시간 뒤 정점")만 더 확인했다.

### Cited Findings
- **John, Li, Liu, "Pricing and Arbitrage Across 80 Cryptocurrency Exchanges"(SSRN 4816710, 2024)**. 저자 공개 슬라이드(2025-01-07)를 읽었다.
  - 데이터: Kaiko API 일봉 OHLCV, 80개 거래소(CEX+DEX), 200개 이상 코인.
  - 측정 방식: 거래소 j의 USD 스테이블 기준 종가와 전 거래소 중앙값의 차이(%)를 일 단위로 잰다.
  - 괴리 크기: BTC의 "일별 최대 거래소 간 차익"이 8.67%에서 15.69% 사이였다. 시장은 점점 효율화되고 있다.
  - 수수료 대비: 대부분 거래소 수수료는 0.1~0.2%인데, 가격의 10% 이상에서 중앙값 대비 차익 기회가 있다.
  - 지역별: 아시아·태평양 거래소의 괴리 95분위수는 2019년 1.51%에서 2023년 0.29%로 좁아졌다. 유럽 거래소는 여전히 높다.
  - 괴리가 큰 곳: 비미국 거래소, DEX, 신뢰도 낮은 거래소.
  - 괴리를 키우거나 줄이는 요인(설명변수): 블록체인 지연·혼잡(가스비)은 괴리를 키운다. 무기한선물 제공 여부는 공매도·헤지 수단이 있느냐를 나타낸다. 입금 확인 블록 수는 다리 위험(leg risk)의 대리변수로 썼다.
  - — [저자 슬라이드 PDF](https://ronming1303.github.io/documents/CryptoExchangeArbitrage.pdf), [SSRN DOI](https://doi.org/10.2139/ssrn.4816710)
- **Hu & Zhang(SSRN 4472475)**. Semantic Scholar에 현재 제목 **"Competition in the Cryptocurrency Exchange Market"**으로 등록돼 있다(1차의 "Endogenous Arbitrage Networks..."와 같은 SSRN 번호). 초록 내용:
  - 작은 거래소와 큰 거래소는 대체재가 아니라 보완재다.
  - 큰 거래소가 신규 토큰을 상장하면 작은 거래소의 거래량이 늘고, 작은 거래소도 그 토큰을 상장할 가능성이 커진다.
  - 모형: 작은 거래소는 고정 고객층을 갖고, 유동성 공급은 큰 거래소와의 차익거래에 기댄다.
  - 저자는 Junyi Hu(Fudan)와 Anthony Zhang(Chicago Booth)이다.
  - — [Semantic Scholar](https://api.semanticscholar.org/graph/v1/paper/DOI:10.2139/ssrn.4472475), [SSRN DOI](https://doi.org/10.2139/ssrn.4472475)
- **Dai Min, Linfeng Li, Yang Chen, "Arbitrage in Perpetual Contracts"(SSRN 5262988, 2025)**: OpenAlex에 초록이 없고, Semantic Scholar에는 등록돼 있지 않다. SSRN은 403이었다. 간접 근거는 웹검색 요약 하나다. 이에 따르면 arXiv 2601.10812("Optimal Liquidation of Perpetual Contracts")가 이 논문을 "무기한 가격의 무차익 한계를 도출하고 펀딩의 clamp 함수를 반영한" 연구로 인용한다. 원문에서 직접 확인한 것은 아니다. 즉 **거래소 간이 아니라 같은 거래소 안의 무기한–현물 무차익 한계 이론 논문일 가능성이 크다.** — [OpenAlex](https://api.openalex.org/works?filter=doi:10.2139/ssrn.5262988), [arXiv 2601.10812](https://arxiv.org/pdf/2601.10812)
- **Cosenza & Stalder, "Where is the Price of Bitcoin Determined? Price Discovery in a Fragmented Market"(SSRN 4983566, 2024. 같은 제목으로 SSRN 5070964 판도 있다)**: OpenAlex·Semantic Scholar 모두 초록이 없고 SSRN은 403이었다. 내용은 확인하지 못했다. — [OpenAlex](https://api.openalex.org/works?search=Where%20is%20the%20Price%20of%20Bitcoin%20Determined)
- **Zhivkov, Todorov, Georgiev(IJFS 2026)**: 초록 전문에서 1차에 없던 내용만 적는다.
  - 방법: 7일 롤링 윈도 53개.
  - IGARCH형 변동성 지속은 윈도의 24.5%에서만 나타났다.
  - **장중 스프레드는 표준 펀딩 정산 시각 약 2시간 뒤에 정점을 찍는다.**
  - 시사점: 가장 큰 거래소만 감시하면 중간 규모 거래소에서 시작된 가격발견 신호를 놓친다.
  - MDPI 오픈액세스(CC-BY)이지만 본문은 403으로 받지 못했다.
  - — [Semantic Scholar 초록](https://api.semanticscholar.org/graph/v1/paper/DOI:10.3390/ijfs14050103), [MDPI PDF](https://www.mdpi.com/2227-7072/14/5/103/pdf?version=1776917608)
- **Zhivkov(Mathematics 2026)**: 1차에 없던 내용은 두 가지다. 무기한이 크립토 선물 거래량의 약 93%를 차지한다. 그리고 "성공적인 차익에는 높은 스프레드와, 피할 수 없는 역전 전까지 충분한 지속시간이 모두 필요하다"고 썼다(델타중립 포트폴리오 시뮬레이션). 수수료 가정(bp)과 지속시간 분포는 본문 접근이 막혀 확인하지 못했다. — [Semantic Scholar 초록](https://api.semanticscholar.org/graph/v1/paper/DOI:10.3390/math14020346), [MDPI PDF](https://www.mdpi.com/2227-7390/14/2/346/pdf?version=1768916036)

### Inferences
- John·Li·Liu의 "8.67~15.69%"는 일봉 종가를 쓰고, 80개 거래소에 저유동 거래소와 DEX까지 포함한 **최대값** 지표다. 상위 무기한 거래소 사이의 체결 가능한 괴리와 직접 비교하면 안 된다. 같은 슬라이드의 아태 95분위 0.29%(2023)가 상위 거래소 현실에 더 가깝다.
- Hu & Zhang의 메커니즘("작은 거래소의 유동성은 큰 거래소와의 차익거래가 공급한다")은 사용자 구조(Binance 허브, Bybit/OKX/Gate 스포크 maker)와 같은 그림을 산업조직 관점에서 뒷받침한다.

### Gaps
- Dai Min 외와 Cosenza & Stalder는 초록조차 확보하지 못했다(SSRN 403, 색인에 초록 없음). 브라우저로 SSRN을 직접 열거나 저자에게 받아야 한다.
- Zhivkov 두 편의 비용 가정, 스프레드 지속시간, 거래소 목록은 본문 접근 실패로 확인하지 못했다.

## 2. Semantic Scholar 피인용 추적(2023–2026): 1차 OpenAlex 목록에 없던 관련 논문

### Takeaway
Semantic Scholar 피인용 목록은 Makarov & Schoar 775건, Crépellière 외 37건, He 외(arXiv) 32건, Albers 외(AMF) 11건이다. 여기서 1차에 없던 관련 논문이 여럿 새로 나왔다. 가장 중요한 건 **Alexander·Heck·Kaeck·Riordan "High-frequency price discovery in fragmented crypto markets"(JBF 2026)**인데, 초록은 확보하지 못했다. 실거래 기반 근거로는 세 편이 있다.
- Henker 외(ICBC 2026): 상용 저지연 엔진으로 8개 거래소에서 43만 건을 거래했고, 월 평균 순이익은 2.00%였다.
- Schwertfeger & Vogt(JBF 2026): CEX–DEX 실거래 봇 4개를 운용했다.
- Flowerday 외(QFE 2026): 양(+) 괴리 구간의 평균 지속시간은 11.1분이었고, Bitfinex를 빼면 3.6분이었다.

### Cited Findings
- **피인용 수(Semantic Scholar, 2026-11-29)**: Makarov & Schoar 775 · Crépellière 외 37 · He 외 arXiv 2212.06888 32 · Albers 외 AMF 11. 참고로 1차 OpenAlex 수치는 1,157·54·66(SSRN판)·17이었다. — [S2 API citations](https://api.semanticscholar.org/graph/v1/paper/DOI:10.1016/j.jfineco.2019.07.001/citations)
- **Alexander, Heck, Kaeck, Riordan, "High-frequency price discovery in fragmented crypto markets"(Journal of Banking & Finance 2026, 10.1016/j.jbankfin.2026.107849)**: Albers 외 AMF를 인용한다. 초록은 OpenAlex·웹검색 모두 확보하지 못했다. 같은 저자군의 선행 연구로는 "The Role of Binance in Bitcoin Volatility Transmission"(arXiv 2107.00298)이 있다. — [DOI](https://doi.org/10.1016/j.jbankfin.2026.107849), [arXiv 2107.00298](https://arxiv.org/abs/2107.00298)
- **Easley, O'Hara, Yang, Zhang, "Microstructure and Market Dynamics in Crypto Markets"(Journal of Financial Markets 2026, 10.1016/j.finmar.2026.101071, SSRN 4814346)**: Crépellière 외를 인용한다. 초록은 확보하지 못했다. — [DOI](https://doi.org/10.1016/j.finmar.2026.101071)
- **Henker, Atzberger, Vollmer, Scheibel, Döllner, "Executing Arbitrage at Scale: Empirical Evidence on Crypto Spot Market Efficiency"(IEEE ICBC 2026)**, 초록만 확인했다.
  - 2021년에 퀀트 회사가 실자본으로 상용 저지연 엔진을 가동했다.
  - **8개 거래소·32개 페어에서 현물 거래 43만 건 이상**을 체결했다.
  - 거래대금은 3.43억 USD와 1.2억 EUR이고, **월 평균 순이익은 2.00%**였다.
  - 2021–2024년에 감지된 기회로 효율성 변화를 분석했다.
  - 대상은 현물이다(무기한 아님). 데이터를 공개했다(Google Drive).
  - — [DOI](https://doi.org/10.1109/icbc67748.2026.11575495)
- **Schwertfeger & Vogt, "Arbitrage trading between decentral and central cryptocurrency exchanges"(JBF 2026, 10.1016/j.jbankfin.2026.107721)**, 초록만 확인했다.
  - 백테스트가 아니라 HFT 시스템의 **실현 차익 거래**를 분석했다. 두 블록체인에서 Uniswap·Balancer형 AMM과 CEX 사이를 거래했다.
  - 봇 4개의 월 수익률은 24.91%·33.35%·17.39%(2023-11-27~12-31)와 6.15%(2024-09-12~10-08)였다.
  - 총이익은 **20,237.48 USD**로 소규모다.
  - 차익을 막는 요인: 운영비, 유동성 제약, 체인별 실행위험. 특히 멤풀의 거래 순서 불확실성 때문에 확정 전 DEX 가격을 알 수 없다.
  - — [DOI](https://doi.org/10.1016/j.jbankfin.2026.107721)
- **Flowerday, Gandal, Hałaburda, Olson, Ardel, "Bitcoin arbitrage: The role of an exchange"(Quantitative Finance and Economics 2026)**, 초록만 확인했다.
  - 데이터: Bitfinex·Bitstamp·Coinbase·Kraken 틱 데이터(2017-01~2021-06).
  - 가격 괴리가 측정된 시간의 약 80%에 Bitfinex가 끼어 있었다.
  - Bitfinex를 빼면 괴리와 변동성의 상관이 0.86에서 0.59로 떨어진다.
  - **양(+) 괴리 구간의 제한 평균 지속시간이 11.1분에서 3.6분으로 줄어든다**(1분 단위 수명 분석).
  - 해석: 괴리는 법정화폐 상환 위험에서 나온다.
  - — [DOI](https://doi.org/10.3934/qfe.2026024), [PDF](http://www.aimspress.com/aimspress-data/qfe/2026/3/PDF/QFE-10-03-024.pdf)
- **Nemmi, Lauinger, Grimberg, La Morgia, McCoy, "A Truckload of Satoshis: Detecting and Measuring One-Way Arbitrage in the Wild"(arXiv 2607.09491, 2026)**, 초록만 확인했다.
  - 대상은 같은 거래소 안의 일방향(삼각형 계열) 차익이다.
  - Binance 5년 동안 4억 200만 시퀀스(거래량의 0.94%), Kraken 9년 동안 약 200만 시퀀스(0.13%)를 찾았다.
  - 총이익은 Binance 3,120만 USD, Kraken 97.5만 USD로 추정된다.
  - **시퀀스당 평균 이익은 수수료 후 1달러 미만**이다. 점점 빨라지고 있고, 건당 수익성은 떨어지고 있다.
  - — [arXiv](https://arxiv.org/abs/2607.09491)
- **Zhang, Zhu, Ji, Cao, Wang, "Intraday return predictability in cryptocurrency perpetual futures"(J. Chinese Economic and Business Studies 2026)**, 초록만 확인했다.
  - 대상: 무기한의 1·4·8시간 수익률 예측.
  - 표본 외 R²는 전부 음(−)이다.
  - 현실적 비용을 넣으면 거의 모든 능동 전략의 위험조정수익률이 음(−)이다.
  - 결론: 무기한은 장중 빈도에서 정보 효율적이다.
  - — [DOI](https://doi.org/10.1080/14765284.2026.2753973)
- **Rajendran & Singaravelu, "Order-flow toxicity in cryptocurrency perpetual futures"(IREF 2026)**, 초록만 확인했다.
  - 데이터: Bybit BTC/USDT·ETH/USDT의 초 단위 관측치 각 약 3,108만 개.
  - 방법: 워크포워드 GBM으로 독성 주문흐름을 감지했다. 변동성은 빼고 호가·체결흐름 신호만 썼다.
  - 결과: 1% 문턱에서 회피 손실 추정치가 0과 통계적으로 구분됐다. 다만 저자 스스로 이를 "실현 전략 수익이 아니다"라고 명시한다.
  - — [DOI](https://doi.org/10.1016/j.iref.2026.105876)
- **Pindza, "CEX–DEX funding rate arbitrage as a basis trade"(Digital Finance 2026)**, 초록만 확인했다.
  - 데이터: Binance 펀딩(BTC·ETH·SOL, 2021-01~2024-12). DEX 펀딩은 **합성**했고, dYdX v4 실제 펀딩으로 강건성을 점검했다.
  - 결론 1: 순연환산수익은 주로 펀딩 캐리에서 나온다. 그런데 가정에 매우 민감해서 "마찰 없는 차익 수익으로 해석하면 안 된다".
  - 결론 2: 거래상대방 위험 사건이 순수한 방향성 폭락보다 더 큰 피해를 준다.
  - — [DOI](https://doi.org/10.1007/s42521-026-00213-3)
- **Shi & Lin, "Time-frequency volatility connectedness across exchanges and between Bitcoin-Ethereum spot-perpetual instruments: a TVP-VAR approach"(FRL 2026, SSRN 6732758)**: He 외를 인용한다. 초록은 확보하지 못했다. — [DOI](https://doi.org/10.1016/j.frl.2026.110724)
- **기타(관련성 중간, 초록 확인)**
  - Shu 외(Accounting & Finance 2023): Coinbase–Binance BTC 괴리(2019–21)를 이벤트별 투자자층 반응으로 설명했다. 차익 전략이 보유보다 수익이 높다고 하는데, 비용 처리가 불명확하다. — [DOI](https://doi.org/10.1111/acfi.13102)
  - Morin & Moore(IEEE EuroS&PW 2023): Bitfinex 장애 41건이 차익 기회와 동시에 발생하는 경우가 많았다. — [DOI](https://doi.org/10.1109/eurospw59978.2023.00028)
  - 메타데이터만 확인: Wang·Lu·Lin·Ren·Härdle "Cross-exchange crypto risk: A high-frequency dynamic network perspective"(IRFA 2024) — [DOI](https://doi.org/10.1016/j.irfa.2024.103246)
- **Albers 외 AMF를 인용한 lead-lag 방법론 논문**:
  - Zhang 외 "Robust Detection of Lead-Lag Relationships in Lagged Multi-Factor Models"는 AMF에 출판됐다(10.1080/1350486X.2025.2544272).
  - 같은 저자군의 "Dynamic Time Warping for Lead-Lag Relationships"(SSRN 4572554)도 있다.
  - "Lead-Lag Relationships in Financial Markets: A Comparison of Multiple Clustering Algorithms"(ACM ICAIF 2026)도 있다.
  - — [S2 citations of AMF](https://api.semanticscholar.org/graph/v1/paper/DOI:10.1080/1350486x.2022.2080083/citations)

### Inferences
- 실자본 운용 기록 두 편(Henker 외 월 2%, Schwertfeger & Vogt 총 2만 USD)은 모두 **현물 또는 CEX–DEX**가 대상이다. 무기한 CEX–CEX 실거래 성과를 다룬 동료심사 논문은 이번에도 찾지 못했다.
- Zhang 외(무기한 장중 예측 불가)와 Nemmi 외(건당 1달러 미만)는 "공개 신호 기반 taker 전략은 비용을 넘지 못한다"는 1차 결론과 같은 방향이다.

### Gaps
- Alexander·Heck·Kaeck·Riordan(JBF 2026)과 Easley 외(JFM 2026)는 이 주제의 가장 중요한 최신 동료심사 논문일 가능성이 크다. 그런데 초록조차 확보하지 못했다. ScienceDirect에서 직접 열어 확인해야 한다.
- Google Scholar의 "cited by"는 조회하지 않았다(자동 조회가 막힘). Semantic Scholar도 요청 제한 때문에 피인용 목록 1페이지(최대 1,000건)만 받았다.

## 3. 괴리 반감기·ms 단위 lead-lag·거래소 간 마켓메이킹 비용 후 수익성

### Takeaway
**무기한선물의 거래소 간 괴리 반감기를 초나 ms 단위로 보고한 논문은 이번에도 찾지 못했다.** 가장 가까운 수치는 세 가지다.
- 현물 BTC 미국 4개 거래소에서 양(+) 괴리 구간의 평균 지속시간: 11.1분, Bitfinex 제외 시 3.6분(Flowerday 외).
- Makarov & Schoar의 5분 AR 계수: "3개 시차 합이 1에 가깝다", 즉 수렴이 느리다.
- Zhivkov: 펀딩 스프레드의 95%가 강제 청산으로 끝난다.

Binance·Bybit·OKX의 ms 단위 lead-lag 실측은 1차의 Albers 외(500ms 창, 2ms 지터)를 넘어서는 새 문헌이 없다.

### Cited Findings
- 현물 BTC/USD 4개 거래소(2017–2021)에서 양(+) 괴리 구간의 제한 평균 지속시간은 11.1분, Bitfinex를 빼면 3.6분이다. — [Flowerday 외 QFE 2026](https://doi.org/10.3934/qfe.2026024)
- Makarov & Schoar 5분 빈도 식 (8), Table 10:
  - 거래소별 가격 괴리는 "매우 지속적인 평균회귀 과정"이다.
  - 3개 시차 계수가 모두 양(+)이고, 합은 1 미만이지만 모든 거래소에서 1에 가깝다.
  - 수렴은 느리고, Bitflyer·Bithumb 같은 일본·한국 거래소에서 특히 느리다.
  - — [Makarov & Schoar 저자 수락본 §7](https://researchonline.lse.ac.uk/id/eprint/100409/1/Cryptocurrency_Markets_JFE_final_v4.pdf)
- 무기한 장중(1h 이상) 수익률 예측은 표본 외 R²가 음(−)이고, 비용 후 능동 전략은 대부분 음(−)이다. — [Zhang 외 2026](https://doi.org/10.1080/14765284.2026.2753973)
- 펀딩 스프레드 차익의 95%가 강제 청산되고, 상위 기회 중 비용 후 양(+)은 40%다. — [Zhivkov 2026](https://doi.org/10.3390/math14020346)

### Inferences
- 5분 AR(3) 계수 합이 1에 가깝다는 것은 반감기가 수십 분 이상이라는 뜻이다. 다만 이건 2017–18년 현물 기준이다. Makarov & Schoar는 반감기를 직접 계산하지 않았고, 이 추론은 계수 서술에서 나온 것이다. 오늘날 무기한 주력 거래소는 1차에서 정리한 Albers 수 bp·500ms 수준이 현실에 가깝다.

### Gaps
- 거래소 간 마켓메이킹(스포크 maker + 허브 taker 헤지)의 비용 후 실측 수익을 보고한 논문은 찾지 못했다. Zeng & Liu(arXiv 2607.11888, 1차)는 이론 논문이다.
- Bybit·OKX 대 Binance의 ms 단위 lead-lag 분포를 2024–26 데이터로 측정한 논문도 찾지 못했다. Alexander 외 JBF 2026이 후보지만 초록을 확보하지 못했다.

## 4. Makarov & Schoar(JFE 2020) 본문 수치: 같은 지역 안의 차익

### Takeaway
LSE 저자 수락본 전문을 확인했다. **같은 나라나 지역 안의 거래소 간 괴리는 평균 1%를 넘지 않는다**(지역별 차익지수 평균 1.02~1.03, 국면에 따라 1.04~1.06). 반면 지역 간 괴리는 미국–한국 15~40%, 미국–일본 약 10%, 미국–유럽 약 3%였다. 저자들은 대형 참가자의 왕복 비용을 50~75bp로 보고, 비용으로는 괴리를 설명할 수 없다고 결론 내렸다.

### Cited Findings
- 데이터와 지수 정의: 주 분석은 Kaiko의 유동성 높은 거래소이고, 확장 분석은 34개 거래소다. 차익지수는 분 단위로 거래소별 거래량가중가격의 최대/최소 비율을 구한 뒤 일 평균한 값이다. — [Makarov & Schoar](https://researchonline.lse.ac.uk/id/eprint/100409/1/Cryptocurrency_Markets_JFE_final_v4.pdf)
- 같은 나라 안의 거래소 간 괴리는 "평균적으로 대체로 1%를 넘지 않는다". 지역 간 괴리는 다음과 같다.
  - 미국–한국: 일평균 가격비가 2017-12부터 2018-02 초까지 15%를 넘었고, 최대 40%였다.
  - 미국–일본: 약 10%.
  - 미국–유럽: 약 3%.
  - — [같은 문서 서론](https://researchonline.lse.ac.uk/id/eprint/100409/1/Cryptocurrency_Markets_JFE_final_v4.pdf)
- 4.2절 지역별 차익지수(2017-01~2018-02):
  - **미국(Bitstamp·Coinbase·Gemini·Kraken)**: 평균 가격 분산 2% 미만. 3월·6월·12월 몇 주는 약 1.04.
  - **유럽**: 평균 1.02. 2017-05와 2017-12~2018-01에는 약 6%.
  - **일본**: 평균 1.02 미만. 2017-01과 2017-12에는 1.05.
  - **한국(Bithumb·Korbit, 2017-09~)**: 대부분 1.03 미만. 2017-12 말~2018-01 말에는 1.05.
  - 저자 평가: 지역 안 괴리는 전체 지수보다 작지만 "전통 금융시장에 비하면 여전히 크다".
  - — [§4.2](https://researchonline.lse.ac.uk/id/eprint/100409/1/Cryptocurrency_Markets_JFE_final_v4.pdf)
- 4.4절 차익 이익 추정(2017-11~2018-02, 초 단위). 가격차 2% 이상인 초만, 매도주도 거래량과 매수주도 거래량 중 작은 쪽을 체결 가능량으로 잡았다.
  - **미국–한국**: 4개월 총 9.3억 USD, 거래량 보정 시 12.75억 USD.
  - **미국–일본**: 3.22억 USD, 보정 시 6.75억 USD.
  - **미국–유럽**: 2,500만 USD. 일 최대 200~300만 USD, 최빈일 약 50만 USD.
  - — [§4.4](https://researchonline.lse.ac.uk/id/eprint/100409/1/Cryptocurrency_Markets_JFE_final_v4.pdf)
- 유동성 지표: 매수–매도 스프레드는 평균 약 10bp, 가장 유동적인 거래소에서 2~3bp였다. 5분 수익률의 거래소 간 평균 상관은 57%, 시간봉 83%, 일봉 95%였다. — [§3](https://researchonline.lse.ac.uk/id/eprint/100409/1/Cryptocurrency_Markets_JFE_final_v4.pdf)
- 8절 차익의 제약:
  - 거래 수수료: 0.1~0.25%. 대부분 maker 수수료는 0이다.
  - 출금 수수료: 10~50bp.
  - 대형 참가자 왕복 비용: **50~75bp**.
  - 한국·일본 거래소는 공매도를 허용하지 않았다.
  - 차익 기회의 지속: 어느 시장이든 평균 2일 미만, 극단적인 경우에도 한 달을 넘지 않았다.
  - 자본 이동: 거래소에 따라 며칠이 걸렸다.
  - 대안 전략: 양쪽 거래소에 잔고를 두고 동시에 매수·매도하는 방식. 수렴위험은 없지만 가격위험에 노출된다.
  - — [§8](https://researchonline.lse.ac.uk/id/eprint/100409/1/Cryptocurrency_Markets_JFE_final_v4.pdf)
- 지역 안 괴리 설명: 지역 안 거래소들의 유동성 차이가 크다. 그런데도 지역 안 차익 스프레드는 작다. 그래서 저자들은 거래소 위험보다 자본통제·자본 이동 제약이 주원인이라고 본다. — [§8](https://researchonline.lse.ac.uk/id/eprint/100409/1/Cryptocurrency_Markets_JFE_final_v4.pdf)

### Inferences
- 사용자 구조(Binance·Bybit·OKX·Gate, 모두 USDT 무기한, 법정화폐 출입구가 없는 해외 거래소)는 Makarov & Schoar 분류로 보면 "같은 지역 안"에 가깝다. 이 논문이 보여주는 지역 안 괴리(2017–18 현물에서도 평균 1% 미만, 평상시 수 bp~수십 bp)와 John 외의 아태 95분위 0.29%(2023)를 합치면, 오늘날 무기한 거래소 간 차익은 지연·수수료 경쟁의 문제이지 자본통제 프리미엄 문제가 아니다.

### Gaps
- 출판본(JFE)과 저자 수락본 사이에 수치 차이가 있는지는 확인하지 않았다(수락본에 "출판본과 다를 수 있다"는 고지가 있다).
- 서론 문장 "같은 나라 안 1% 이내"는 수락본 기준이다. 표 수치(Table 10의 개별 계수)는 PDF 텍스트 추출에서 표가 깨져 읽지 못했다.
