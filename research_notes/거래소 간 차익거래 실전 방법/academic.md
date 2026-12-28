# 학술 문헌 지도: 크립토 거래소 간 가격 차익거래 (CEX 무기한선물 간, CEX–DEX), 2019–2026

작성 2026-11-29. 이번 세션에서 확인한 범위는 이렇다.
- **본문 전체를 읽은 것(PDF→텍스트, 해당 절과 표 직접 확인):** Albers 외 2025 QF "The good, the bad, and latency", Albers 외 arXiv 2108.09750(Fragmentation), Albers 외 arXiv 2502.18625(Market Maker's Dilemma), He·Manela·Ross·von Wachter arXiv 2212.06888 v7(2026-09판, 서론과 2·3절), Wu·Sui·Thiery·Pai arXiv 2507.13023(CEX-DEX).
- **초록만 확인한 것(OpenAlex·arXiv API):** 나머지 전부. 본문 수치는 확인하지 못했다.
- **피인용 추적:** OpenAlex `cites:` 필터(2022-01 이후 출판분)로 했다. Google Scholar와 Semantic Scholar는 이번에 조회하지 않았다. OpenAlex 피인용 수(2026-11-29 기준): Makarov & Schoar 1,157 · He 외(SSRN) 66 · Crépellière 외 54 · Hautsch 외 50 · Albers 외(AMF) 17.
- research-desk reference-lookup MCP는 연결에 실패해서 쓰지 못했다.

## 1. 핵심 논문 5편의 피인용 추적: 2022–2026년에 어떤 논문이 인용했나

### Takeaway
기준 논문 5편을 인용하는 2022–26 문헌 가운데 **무기한선물의 거래소 간 차익을 비용·지연까지 넣어 실측한 논문은 Albers 외 연구 묶음(Oxford)뿐이다.** 나머지는 둘 중 하나다. 하나는 현물 BTC 거래소 간 괴리(결제 지연, 거래소 부도위험)를 다룬 연구다. 다른 하나는 펀딩비·CEX/DEX 통합을 다룬 2025–26 MDPI·SSRN·학위논문급 연구다. Albers 외 "Fragmentation"은 **Applied Mathematical Finance에 실렸다**(DOI 10.1080/1350486x.2022.2080083. 2025년 출판이 아니라 2021–22년). 후속작은 **Quantitative Finance 25(6) 2025**로 나왔다.

### Cited Findings
- **Albers, Cucuringu, Howison, Shestopaloff, "Fragmentation, Price Formation and Cross-Impact in Bitcoin Markets"**는 Applied Mathematical Finance(DOI 10.1080/1350486x.2022.2080083)에 실렸다. 출판본 초록은 arXiv판과 같다. 500ms 전방수익률 R² 10~37%, 라이브 maker 실험 거래대금 1.5M USD. — [OpenAlex/DOI](https://doi.org/10.1080/1350486x.2022.2080083), [arXiv 2108.09750](https://arxiv.org/abs/2108.09750)
- 이 논문을 인용한 2022+ 문헌(OpenAlex 8건) 가운데 관련 있는 것: Albers 외 2025 QF "The good, the bad, and latency"(아래 3절) · Zhang, Cucuringu, Shestopaloff, Zohren 2023 "Robust Detection of Lead-Lag Relationships in Lagged Multi-Factor Models"(arXiv 2305.06704) · Cosenza & Stalder 2024 "Where is the Price of Bitcoin Determined? Price Discovery in a Fragmented Market"(SSRN 4983566, 초록 미확보) · Bai 2026 "Herding or Racing? Decomposing Cross-Account Order-Flow Persistence in On-Chain Markets"(arXiv 2611.02616). — [OpenAlex cites:W3193375652](https://api.openalex.org/works?filter=cites:W3193375652)
- **He 외 "Fundamentals of Perpetual Futures"**를 인용한 2022+ 문헌(OpenAlex 45건) 가운데 관련 있는 것: Ackerer, Hugonnier, Jermann "Perpetual Futures Pricing"(Mathematical Finance 2025 · NBER w32936 · arXiv 2310.11771) · Alexander, Chen, Deng, Wang "Arbitrage opportunities and efficiency tests in crypto derivatives"(JFM 2024, 10.1016/j.finmar.2024.100930) · Schmeling, Schrimpf, Todorov "Crypto Carry"(Management Science 2026, 10.1287/mnsc.2024.05069) · Kim & Park "Designing funding rates for perpetual futures"(arXiv 2506.08573) · Chitra "Autodeleveraging"(arXiv 2512.01112) · Chitra 외 "Perpetual Demand Lending Pools"(arXiv 2502.06028, Hyperliquid·GMX·Jupiter 풀 차익을 모형화) · Inan "Predictability of funding rates"(IRFA 2026) · Pennella 외 "A unified framework and comparative study of DeFi derivatives protocols"(Electronic Markets 2026). — [OpenAlex cites:W4312405632](https://api.openalex.org/works?filter=cites:W4312405632)
- **Makarov & Schoar(JFE 2020)**를 인용한 2022+ 문헌 가운데 이 주제와 가까운 것: Barbon & Ranaldo "On the Quality of Cryptocurrency Markets: CEX vs DEX"(Management Science 2026) · Hautsch, Scheuch, Voigt(RoF 2024) · Alexander 외(JFM 2024) · Dai Min, Linfeng Li, Yang Chen "Arbitrage in Perpetual Contracts"(SSRN 5262988, 2025, 초록 미확보) · Werapun 외 "Exploring risk and return profiles of funding rate arbitrage on CEX and DEX"(Blockchain Research and Applications 2025) · Zhivkov "The Two-Tiered Structure of Cryptocurrency Funding Rate Markets"(Mathematics 2026) · Zhivkov, Todorov, Georgiev "Temporal Dynamics of Market Microstructure in Cryptocurrency Perpetual Futures"(IJFS 2026) · Frino 외 "Price Discovery in Bitcoin Spot or Futures? The Jury Is Out"(J. Futures Markets 2025) · Augustin, Rubtsov, Shin(Management Science 2023, 비트코인 선물 도입 효과) · Liu, Makarov, Schoar "Anatomy of a Run: Terra Luna"(NBER w31160). — [OpenAlex cites:W2809373714](https://api.openalex.org/works?filter=cites:W2809373714)
- **Crépellière, Pelster, Zeisberger(JFM 2023, 10.1016/j.finmar.2023.100817)**를 인용한 문헌 가운데 관련 있는 것: Alexander 외(JFM 2024) · Saggese 외 "Arbitrageurs in the Bitcoin ecosystem: Mt. Gox"(JEBO 2023). — [OpenAlex cites:W4319990272](https://api.openalex.org/works?filter=cites:W4319990272)
- **Hautsch, Scheuch, Voigt(RoF 2024, 10.1093/rof/rfae004)**를 인용한 문헌: Guo, Intini, Jahanshahloo "Bitcoin arbitrage and exchange default risk"(FRL 2024) · John, Li, Liu "Pricing and Arbitrage Across 80 Cryptocurrency Exchanges"(SSRN 4816710, 2024, 초록 미확보) · Hu & Zhang "Endogenous Arbitrage Networks in the Cryptocurrency Exchange Market"(SSRN 4472475, 초록 미확보) · Chu, Li, Shen, Urquhart "Price divergence in bitcoin market"(RQFA 2024) · Lin "Blockchain Settlement Latency, Market Liquidity, and Arbitrage"(SSRN 4807552) · du Plessis & Baadstø 2026 "Who Leads and Who Adjusts? Price Discovery in Centralized and Decentralized Perpetual Futures Markets"(노르웨이 석사논문, NVA). — [OpenAlex cites:W4391899077](https://api.openalex.org/works?filter=cites:W4391899077)

### Inferences
- 동료심사를 거친 최상위 저널(JF·JFE·RFS)에서 "CEX 무기한선물 간 밀리초 단위 차익"을 실측한 논문은 찾지 못했다. 이 주제의 가장 가까운 동료심사 근거는 Albers 외(QF 2025, AMF)와 He 외 2절의 Binance–Bybit 비교다.

### Gaps
- Google Scholar의 "cited by"는 조회하지 않았다. 그래서 OpenAlex에 색인되지 않은 학회 논문(FC, AFT 등)은 빠졌을 수 있다.
- John·Li·Liu(80개 거래소), Dai Min 외(Arbitrage in Perpetual Contracts), Hu & Zhang, Cosenza & Stalder는 초록조차 확보하지 못했다. SSRN 페이지는 이번에 열지 않았다.

## 2. 무기한선물의 거래소 간 괴리: 크기, 지속, 선행·후행, 비용 후 수익성

### Takeaway
실측 근거는 일관되게 한 방향을 가리킨다. **Binance(와 과거 Huobi) 무기한선물이 선행하고 Bybit·FTX는 후행했다.** 선행·후행 관계는 거래소 수수료 체계와 맞물려 있다. 그리고 공개 신호로 하는 taker 차익은 **taker 수수료(Bybit 3bp)를 넘지 못한다.** CEX 사이 펀딩비 상관은 0.74로 높지만, 펀딩이 극단적인 시기에는 괴리가 남는다. CEX/DEX 펀딩 스프레드는 20bp 이상인 경우가 17%이지만 **비용·역전 후 수익이 나는 건 상위 기회의 40%뿐**이다.

### Cited Findings
- **Albers 외(AMF, arXiv 2108.09750) 7절 결론**: Binance·Huobi 무기한선물과 분기물은 강한 선행 시장, Bybit·FTX 무기한선물은 강한 후행 시장이었다. 가장 후행하는 시장에서는 500ms 수익률 R²가 36%까지, 가장 선행하는 시장에서도 10% 이상이 나왔다. 그런데 R²가 높아도 PnL이 높지는 않았다. 시장의 선행·후행 성향은 수수료 체계와 맞물린다. taker 수수료가 높고 maker 리베이트가 큰 시장은 후행하고, 둘 다 작은 시장은 선행한다. taker 전략은 "실제 후행 정도가 수수료가 함의하는 후행 정도를 넘을 때만" 크게 양(+)이었다(예: FTX 무기한, taker 수수료가 극히 낮은데도 예측력 높음). Bybit 라이브 maker 실험은 순진한 벤치마크 대비 약 1bp의 알파를 냈고, 약 5일간 양(+) PnL이었다. — [arXiv 2108.09750 §7](https://arxiv.org/abs/2108.09750)
- **Albers 외(QF 2025, 25(6):919–947) 7절 Lead-Lag 전략**: Bybit 인버스 무기한을 Binance 리니어 무기한에 맞춰 거래했다. 진입 조건은 두 가지다. ① 10분 롤링 중앙값 기준선 대비 마이크로프라이스 괴리가 2.5bp 이상, ② Binance 500ms 수익률이 1.5bp 이상. **Table 8**(IOC로 최우선호가를 노리는 모드)의 PnL1(단기 마크아웃, bp)은 Lead-Lag 기준 naive 2.086 → actual 1.455 → simulated 1.773이다. PnL2(왕복)는 naive 3.689 → **actual 0.003bp**다. 저자 결론: "Bybit 3bp taker 수수료가 수익 문턱이며, 두 전략 모두 거래비용을 넣으면 수익이 나지 않는다." 시뮬레이션 기준 PnL 잠식은 PnL1 −15%, PnL2 −41%다. 시장가 주문 모드에서는 Lead-Lag PnL1이 naive 대비 약 −34% 줄었다. — [QF 2025, Oxford ORA 오픈액세스 PDF](https://ora.ox.ac.uk/objects/uuid:cdab1de2-7576-42e2-abae-ab12371eba76)
- 같은 논문 7.3절: 이 lead-lag는 지역 간 데이터 전송(Binance 도쿄 → Bybit 싱가포르)에 기댄다. 저자들은 "마이크로파 망을 깐 회사는 항상 더 빨리 반응해 실패율이 훨씬 낮을 것"이라고 적었다. 싱가포르–도쿄 사이는 대양을 건너야 해서 마이크로파 망이 아직 없다고도 썼다(각주). OKX 서버는 Alicloud HK에 있다. — [QF 2025](https://ora.ox.ac.uk/objects/uuid:cdab1de2-7576-42e2-abae-ab12371eba76)
- **He, Manela, Ross, von Wachter(arXiv 2212.06888 v7, 2026-09) 2절**:
  - 2020–2022년 Binance와 Bybit BTC 무기한 펀딩비 상관은 0.74로, 활발한 거래소 간 차익과 일치한다. 그래도 펀딩 지급이 이례적으로 클 때는 의미 있는 괴리가 남는다.
  - Roll 유효스프레드로 보면 Bybit BTC 무기한이 Binance보다 표본의 **모든 날** 2~10배 넓었다.
  - Binance는 5개 거래소 BTC 무기한 거래량의 약 49%, Bitfinex는 0.2%였다.
  - 남는 괴리의 원인은 두 가지다. 거래소 간 교차증거금이 없어서 다리마다 따로 증거금을 묶어야 한다는 점, 그리고 유동성 차이다. 저자들은 이를 "분절된 거래소 간 차익의 한계(limits of arbitrage)"로 규정하고 향후 연구 과제로 남겼다.
  - FTX 붕괴 때는 FTX 선물이 현물보다 크게 높았고 다른 거래소에서는 반대였다.
  - — [arXiv 2212.06888](https://arxiv.org/abs/2212.06888)
- 같은 논문 서론: 선물–현물 평균 절대괴리는 연 52~90%이고 매년 약 22%p씩 줄어든다. random-maturity 차익전략의 BTC 샤프는 개인 수준 비용에서 3.35, 수수료 없는 maker 기준 11.65다(유효스프레드를 넣으면 3.27과 10.46). 주의: 이는 **거래소 간이 아니라 같은 거래소 안의 선물–현물** 차익이다. — [arXiv 2212.06888 §1](https://arxiv.org/abs/2212.06888)
- **Zhivkov(Mathematics 2026, 10.3390/math14020346)**, 초록만 확인:
  - 표본: 26개 거래소(CEX 11, DEX 15), 749개 심볼, 8일간 1분 관측치 3,570만 개.
  - CEX의 통합도가 DEX보다 61% 높고, 유의한 정보흐름은 모두 CEX→DEX 방향이다(역방향 0).
  - 차익 스프레드가 20bp 이상인 관측치는 17%다. 그런데 상위 기회 중 거래비용과 스프레드 역전 후에도 수익이 나는 건 40%뿐이다. 강제 청산(exit)은 기회의 95%에서 발생했다.
  - — [DOI](https://doi.org/10.3390/math14020346)
- **Zhivkov, Todorov, Georgiev(IJFS 2026, 10.3390/ijfs14050103)**, 초록만 확인: 26개 거래소 812개 심볼을 2025-11부터 2026-01까지 관측했다(시간봉 910만 개). 통합 격차는 −0.041에서 0.222 사이에서 움직였고, 구조적 단절 없이 점진적으로 표류했다. Granger 검정에서는 **중간 규모 거래소가 Binance를 선행하는 경우가 그 반대보다 잦았다**. 장중 스프레드 패턴은 펀딩 정산 시각과 연결돼 있다. — [DOI](https://doi.org/10.3390/ijfs14050103)
- **Alexander, Chen, Deng, Wang(JFM 2024)**, 초록만 확인: BTC·ETH 옵션과 무기한선물을 묶어 효율성을 검정했다. 시장은 점점 효율적으로 변하고 있다. 그래도 보수적인 비용(대량 주문 슬리피지 포함)을 넣어도 거래량이 많거나 블록체인이 혼잡한 시기에는 차익이 크게 수익을 낼 수 있다. — [DOI](https://doi.org/10.1016/j.finmar.2024.100930)
- **현물 거래소 간 맥락**:
  - Crépellière 외(JFM 2023), 초록: 차익 기회는 존재하지만 **2018년 4월부터 크기가 크게 줄었고**, 그 뒤로는 전략적으로 활용하기가 "거의 불가능"하다. 정보거래가 차익 감소와 상관이 있다. — [DOI](https://doi.org/10.1016/j.finmar.2023.100817)
  - Hautsch 외(RoF 2024), 초록: 거래소 간 가격차는 결제 지연이 큰 시기와 겹친다. 부도위험이 낮은 거래소 사이의 가격차가 더 작다. — [DOI](https://doi.org/10.1093/rof/rfae004)
  - Guo, Intini, Jahanshahloo(FRL 2024), 초록: 16개 거래소 1분 데이터(2013-04~2024-04)로 보면, 위험이 큰 거래소의 가격이 높을 때 기회가 더 오래 지속된다. — [DOI](https://doi.org/10.1016/j.frl.2024.106364)

### Inferences
- 무기한선물 거래소 간 괴리의 **bp 크기와 반감기를 직접 표로 보고한 동료심사 논문은 찾지 못했다.** 가장 가까운 실측치는 Albers QF 2025의 진입 문턱(기준선 대비 2.5bp, Binance 500ms 수익률 1.5bp)과 결과(왕복 실현 약 0bp)다. 결국 "BTC 주력 무기한의 거래소 간 괴리는 수 bp 수준이고, taker 수수료(2.5~5bp)가 상한선"이라는 그림이다.
- "Binance 허브 → 다른 거래소 후행" 구조는 2021년(AMF)과 2023년(QF) 연구가 모두 지지한다. 다만 2025–26년 IJFS 초록에는 "중간 규모 거래소가 Binance를 선행하는 경우가 더 잦다"는 반대 증거가 있다(시간봉 펀딩 기준이라 체결 수준의 lead-lag와는 다른 대상).

### Gaps
- 알트코인 무기한(상위 50) 거래소 간 괴리를 체결 단위로 측정한 논문은 찾지 못했다. Albers는 BTC·ETH만, Zhivkov는 펀딩비를 시간·분 단위로만 봤다.
- 괴리의 반감기(초)를 보고한 논문은 찾지 못했다.

## 3. 지연 차익(latency arbitrage), maker 역선택, 크립토 HFT

### Takeaway
Aquilina–Budish–O'Neill은 주식 시장에서 지연 경주가 마이크로초 단위로 끝나고 소수 회사가 가져간다는 것을 정량화했다. 크립토에서는 Albers 외가 같은 메커니즘을 확인했다. **코로케이션 상태에서도 주문 전송 시간이 평균 약 2ms ± 1ms로 무작위**라서 경주는 "복권"이 된다. 수익이 나는 taker 주문일수록 실패하거나 더 나쁜 가격에 체결된다. 그리고 maker 체결 확률과 체결 후 수익률은 음(−)의 상관을 가진다.

### Cited Findings
- **Aquilina, Budish, O'Neill, "Quantifying the High-Frequency Trading 'Arms Race'"(QJE 2022, 10.1093/qje/qjab032)**, 초록: FTSE 100 메시지 데이터에서 지연 경주는 종목당 약 1분에 1회 일어나고, 최빈 지속시간은 5~10마이크로초이며, 전체 거래량의 약 20%를 차지한다. 상위 6개 회사가 경주 승패의 80% 이상을 가져간다. 평균 경주 가치는 약 0.5틱이다. 지연 차익은 거래에 약 0.5bp의 세금을 매기는 셈이고, 이를 없애면 유동성 비용이 17% 줄어든다. 크립토에 직접 적용한 논문은 찾지 못했다. — [DOI](https://doi.org/10.1093/qje/qjab032)
- **Albers 외(QF 2025) 실험 설계(3.2절)**:
  - 2023-04-14 19:43 ~ 04-21 20:10 UTC, Bybit BTC 무기한에 주문 6,277,628건을 보냈다(그중 시장가 3,138,814건). 손실은 약 990 USD.
  - 9개 주요 BTC 시장의 체결을 트리거로 썼다. 이 시장들은 당시 BTC 거래량의 70% 이상을 차지했다.
  - 전체 실패율(슬리피지 < 0)은 1.354%였다.
  - Binance에서는 약 4만 건 규모의 보조 실험을 했다.
  - — [QF 2025](https://ora.ox.ac.uk/objects/uuid:cdab1de2-7576-42e2-abae-ab12371eba76)
- 같은 논문 6절: 코로케이션 서버에서도 메시지 전송 시간이 "평균 약 2ms, 표준편차 약 1ms"로 무작위다. 반면 트레이더 사이 반응시간 차이는 "수 마이크로초"뿐이다. 그래서 누가 먼저 도착하는지는 사실상 복권이 된다. 모형의 예측: taker가 많을수록 실패율이 오른다. — [QF 2025](https://ora.ox.ac.uk/objects/uuid:cdab1de2-7576-42e2-abae-ab12371eba76)
- 같은 논문 8절 결론: taker 주문은 거래소와의 통신 지연 때문에 역선택을 "명백히" 겪는다. 사후에 이익이 났을 주문은 실패하거나 슬리피지가 생기고, 손실 주문은 거의 늘 체결된다. 실패 확률은 변동성·지연·호가 유동성과 강하게 상관된다. — [QF 2025](https://ora.ox.ac.uk/objects/uuid:cdab1de2-7576-42e2-abae-ab12371eba76)
- **Albers 외, "The Market Maker's Dilemma: Navigating the Fill Probability vs. Post-Fill Returns Trade-Off"(arXiv 2502.18625, 2025)**:
  - 수수료와 실험: Binance BTC 무기한 라이브 실험을 했고, 적용한 수수료 등급은 taker 1.5bp, maker −0.5bp(리베이트)다.
  - 역선택 크기: maker 주문은 체결 확률과 이후 5초 수익률이 반대로 움직였다. 체결된 maker 주문의 평균 수익률은 약 −0.8bp, 리베이트를 넣어도 −0.3bp였다.
  - 전략별 결과: 호가 불균형 기반 전략은 maker든 taker든 모두 음(−)이었다. taker 전략은 수수료 전 왕복 약 +1bp였지만 다리마다 내는 taker 수수료가 이를 "완전히" 지웠다.
  - 결론: 수익이 나는 maker 전략은 호가 불균형을 거슬러 거래하는 역추세(contrarian)여야 한다.
  - 한계: 저자들도 지연을 무시했다(각주 14: 결과가 과대평가될 수 있다).
  - — [arXiv 2502.18625](https://arxiv.org/abs/2502.18625)
- **Zeng & Liu, "Optimal Adaptive Market Making ... in Perpetual Futures Markets"(arXiv 2607.11888, 2026)**, 초록만 확인: maker 수수료가 0인 무기한에서 두 거래소에 걸친 헤지를 HJB로 푼 이론 논문이다. PnL을 스프레드, 역선택, 재고 비용, 헤지 마찰, 펀딩으로 분해한다. 실증 수치는 확인하지 못했다. — [arXiv 2607.11888](https://arxiv.org/abs/2607.11888)

### Inferences
- Albers 외의 "코로케이션해도 2ms ± 1ms 지터"는 사용자 실측치("30ms에서 손실")와 같은 방향이다. 다만 Albers의 연구 대상은 한 거래소 안의 주문 실패다. 허브(Binance)와 스포크 사이 전송 지연(도쿄↔싱가포르 약 수십 ms)까지 더하면 경주 조건은 더 나빠진다.

### Gaps
- Budish 방식의 메시지 데이터(실패한 주문 포함)로 크립토 거래소의 경주 빈도와 가치를 측정한 논문은 찾지 못했다. 거래소가 실패 메시지를 공개하지 않는 것이 이유로 보인다(Albers QF 2025 결론도 이 데이터가 L3에도 없다고 지적).

## 4. CEX–DEX 차익(이더리움, Hyperliquid), 펀딩 주기 불일치, 스테이블코인 베이시스

### Takeaway
이더리움 CEX–DEX 차익은 **극소수 탐색자(searcher)가 블록 빌더와 수직 통합한 형태로 독점**하고 있다. 19개월 동안 2억 3,380만 USD였고, 상위 3곳이 약 3/4을 가져갔다. Hyperliquid에 대해서는 2026년 SSRN·학위논문급 연구가 처음 나오고 있다. 이들은 공통적으로 "Binance가 선행하고 Hyperliquid는 대체로 따라간다"고 보고한다. 펀딩 주기 불일치(1h 대 8h)를 직접 다룬 논문은 찾지 못했다.

### Cited Findings
- **Wu, Sui, Thiery, Pai, "Measuring CEX-DEX Extracted Value and Searcher Profitability"(arXiv 2507.13023, 2025)**, 본문 확인:
  - 규모: 2023-08부터 2025-03까지 이더리움 CEX–DEX 차익 7,203,560건을 식별했고, 19개 주요 탐색자가 총 2억 3,380만 USD를 추출했다.
  - 집중도: Wintermute·SCP·Kayle 세 곳이 1억 7,080만 USD를 가져갔다.
  - 수익률 분포: 한 유형의 탐색자는 거래의 약 90%에서 총수익이 20bp 미만이었다. 다른 유형은 거래당 20~120bp를 냈고, 그중 50%가 40bp를 넘었다.
  - 이익률: 중립 탐색자의 중앙 이익률은 30~70%, 독점 탐색자는 20~40%다. 시장 선두 업체의 이익률은 오히려 가장 낮은 축에 속한다.
  - 계산 가정: CEX 쪽 가격은 Binance USDT 페어(Tardis)를 썼고, 최상위 수수료 등급을 가정했다.
  - — [arXiv 2507.13023](https://arxiv.org/abs/2507.13023)
- **Adadurov 외, "Second Thoughts: How 1-second subslots transform CEX-DEX Arbitrage on Ethereum"(arXiv 2601.00738, 2026)**, 초록: Binance와 Uniswap v3 데이터(2025-07~09)로 보정한 시뮬레이션이다. 슬롯을 12초에서 1초 서브슬롯으로 줄이면 차익 거래 건수가 +535%, 거래량이 +203% 늘어난다. — [arXiv 2601.00738](https://arxiv.org/abs/2601.00738)
- **Gogol 외, "Cross-Rollup MEV: Non-Atomic Arbitrage Across L2 Blockchains"(arXiv 2406.02172, 2024)**, 초록: 차익 기회는 평균 10~20블록 지속된다. 거래량 대비 비중은 Arbitrum·Base·Optimism이 0.03~0.05%, ZKsync가 약 0.25%다. — [arXiv 2406.02172](https://arxiv.org/abs/2406.02172)
- **Barbon & Ranaldo(Management Science 2026)**, 초록: DEX의 가스비(고정비)는 소액 거래에 큰 부담이 되고 지속적인 무차익 괴리를 만든다. 대신 대량 거래에서는 DEX가 비용 경쟁력이 있다. — [DOI](https://doi.org/10.1287/mnsc.2024.07703)
- **Lim, "Binance Leads, but Some Wallets Anticipate: Wallet-Level Cross-Venue Informed Flow in BTC Perpetual Futures"(SSRN 6993378, 2026)**, 초록: 2026-05-25부터 06-22까지 Binance와 Hyperliquid BTC 무기한 호가를 이벤트 시간으로 정렬했다. **모든 가격발견 구간에서 Binance가 Hyperliquid를 선행**했다. Hyperliquid의 정보거래 집단도 평균적으로는 Binance를 따라갔다(2·5·10초 기준). 그래도 일부 지갑은 Binance를 앞서는 패턴을 보였고, 이 패턴은 표본 밖에서도 지속됐다. 워킹페이퍼다. — [DOI](https://doi.org/10.2139/ssrn.6993378)
- **du Plessis & Baadstø, "Who Leads and Who Adjusts? Price Discovery in Centralized and Decentralized Perpetual Futures Markets"(NVA 석사논문, 2026)**, 초록(노르웨이어): 2023-11부터 2026-04까지 BTC·ETH 무기한 5분 데이터에 VECM을 적용하고, 6개 레짐(ETF 승인, Bybit 해킹, JELLY 사건 등)으로 나눴다. 대부분의 레짐에서 CEX(Binance·Bybit)가 가격발견을 주도했지만, Hyperliquid의 기여가 큰 레짐도 있었다. 학위논문이라 동료심사는 거치지 않았다. — [OpenAlex](https://api.openalex.org/works?search=Who%20Leads%20and%20Who%20Adjusts%20perpetual)
- **Werapun 외(Blockchain Research and Applications 2025)**, 초록: Binance·BitMEX와 ApolloX·Drift 사이 펀딩 차익 60개 시나리오에서 6개월 최대 115.9% 수익이 났고, HODL과의 상관은 없었다. 제목이 "최대" 수치를 앞세우는 연구라서 인용할 때 주의해야 한다. — [DOI](https://doi.org/10.1016/j.bcra.2025.100354)
- **Chitra 외, "Perpetual Demand Lending Pools"(arXiv 2502.06028)**: Hyperliquid·GMX·Jupiter 같은 풀 구조에서 차익거래자와 LP의 기대 수익을 정식화했다. 이론 논문이다. — [arXiv 2502.06028](https://arxiv.org/abs/2502.06028)

### Inferences
- CEX–DEX 차익의 승자는 "빌더와 통합한 소수"다. 이는 CEX–CEX에서 "인프라(코로케이션·전용망)를 가진 소수"가 이긴다는 그림과 구조가 같다.

### Gaps
- **펀딩 주기 불일치(예: Hyperliquid 1h 대 Binance 8h/4h)가 만드는 가격 스프레드**를 직접 측정한 논문은 찾지 못했다. Zhivkov IJFS 2026 초록의 "장중 스프레드 패턴이 펀딩 정산 시각과 연결"이 가장 가까운 근거다.
- **거래소별 스테이블코인 베이시스**(USDT/USDC 마진 무기한 사이 괴리)를 다룬 무기한 특화 논문은 찾지 못했다. 스테이블코인 일반론으로는 Lyons & Viswanath-Natraj(JIMF 2022), Eichengreen 외(EJF 2025)가 있지만 본문은 보지 않았다. Willeboordse(Digital Finance 2026) "Fiat versus stablecoin price integration on Kraken"은 제목만 확인했다.

## 5. 사용자 실측 결과와의 대조
사용자 실측: Binance 허브 대 Bybit/OKX/Gate, 2025–26 체결 기준. taker–taker는 200ms에서 손실이다. 스포크 maker + Binance taker 헤지는 지연이 거의 0일 때만 θ 15~20bp에서 체결당 +3~10bp이고, 30ms에서는 손실이다.

### Takeaway
**대체로 지지한다.** taker–taker의 손실은 Albers QF 2025(Bybit taker 3bp 문턱, 왕복 실현 약 0bp)와 Albers MMD 2025(수수료 전 +1bp가 수수료 후 소멸)가 직접 지지한다. "maker 다리만 살아남는다"는 결과는 Albers AMF(Bybit maker 실험 약 1bp 알파)와 같은 방향이다. 다만 maker 체결의 역선택(−0.8bp)과 2ms 지터 결과를 보면, 30ms에서 이익이 사라지는 것은 예상 가능한 결과다. θ 15~20bp라는 큰 문턱은 BTC 연구의 수 bp 괴리보다 크다. 대상이 알트코인이라서일 수도 있지만, 이를 직접 확인할 문헌은 없다.

### Cited Findings
- 후행 거래소(Bybit)의 높은 taker 수수료와 maker 리베이트 때문에 후행 성향과 taker 손실이 나타난다는 점: [Albers 외 AMF §7](https://arxiv.org/abs/2108.09750)
- Lead-Lag 전략(Binance 신호 → Bybit 체결) 왕복 실현 PnL은 0.003bp로, 비용을 넣으면 수익이 없다: [Albers 외 QF 2025 Table 8](https://ora.ox.ac.uk/objects/uuid:cdab1de2-7576-42e2-abae-ab12371eba76)
- maker 체결 후 수익률은 −0.8bp(리베이트 넣어도 −0.3bp), 이 결과도 지연을 무시하고 낸 것: [Albers 외 arXiv 2502.18625](https://arxiv.org/abs/2502.18625)
- Bybit 유효스프레드는 Binance의 2~10배다. 스포크 maker가 넓은 스프레드를 먹을 여지가 있다는 근거다: [He 외 §2](https://arxiv.org/abs/2212.06888)
- 무기한 펀딩 기준으로는 중간 규모 거래소가 Binance를 선행하는 경우가 더 잦다는 반대 근거(시간봉 펀딩, 초록만 확인): [Zhivkov 외 IJFS 2026](https://doi.org/10.3390/ijfs14050103)

### Inferences
- "지연이 거의 0일 때만 수익"이라는 사용자 결과는 학계 결론과 맞는다. 학계 결론은 마이크로파망 등 인프라 우위를 가진 소수만 지연 차익을 가져간다는 것이다(Aquilina 외: 상위 6곳이 80% 이상, Wu 외: CEX–DEX 상위 3곳이 약 75%). 이 결과는 소규모 팀이 재현할 수 있는 엣지가 아니라는 해석을 지지한다.

### Gaps
- 알트코인 무기한에서 스포크 maker와 허브 taker 헤지를 결합한 전략의 수익성을 다룬 학술 실측은 찾지 못했다. 사용자 결과는 이 문헌 공백을 메우는 위치에 있지만, 그만큼 외부 문헌으로 교차검증할 수는 없다.
- 이번 세션에서 Makarov & Schoar(JFE 2020)의 본문 수치(한국 프리미엄 크기, 거래소 간 괴리의 자본통제 설명 등)는 확인하지 않았다. OpenAlex에 초록이 없었다. 보고서에 인용하려면 원문을 따로 확인해야 한다.
