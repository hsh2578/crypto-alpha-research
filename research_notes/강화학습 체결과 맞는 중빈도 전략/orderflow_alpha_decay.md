# 크립토 주문흐름·미시구조 신호의 예측 지평과 알파 감쇠, 체결 지연과의 관계 (2018–2026)

> 조사일 2026-12-26. 열어본 자료만 인용한다. 각 항목에 [전문]/[초록만]/[검색 요약만]으로 확인 수준을 표시한다.
> "검색 요약만"은 검색엔진 스니펫이라 원문 대조가 안 된 것이다. 수치는 인용 전에 원문 확인이 필요하다.

## Q1. 크립토 주문흐름 신호는 어느 지평에서 수익률을 예측하나 (수치)

### Takeaway
확인된 근거로는 크립토 주문흐름·호가 불균형의 예측력이 **초 단위(2~3초)에서 가장 강하고 1분 단위에선 거의 사라진다**. 다만 바이낸스 무기한선물의 **15분 경계(quarter-hour) OFI**는 **4~12시간 뒤 누적수익률**을 약하게 예측하는 별개의 저주파 효과가 보고됐다(2026 arXiv, 미심사). 거래당 크기는 1bp 미만이라 테이커 수수료(약 5bp)보다 한참 작다.

### Cited Findings
- **Kim & Hansen (2026), "The Quarter-Hour Effect: Periodic Algorithmic Trading and Return Predictability in Cryptocurrency Futures", arXiv:2607.09426v2** [전문 앞 100k자 열람]
  - 데이터: 바이낸스 USDT-M 무기한 6종(BTC·ETH·XRP·SOL·DOGE·ADA) aggTrades, 2021-01-01~2024-10-31. 주문불균형 OI_t = Σ(V·부호)/ΣV ∈ [−1,1], 부호는 isBuyerMaker 플래그. 지평 30초·1분·5분·15분·30분·1·2·4·8·12·24시간 — [arXiv](https://arxiv.org/html/2607.09426v2)
  - **1분**: 일반 시점 OI와 1분 시작 OI는 이후 수익률과 "little predictive association". 15분 경계에선 1분 수익률 lag-1 음의 자기상관 — [arXiv](https://arxiv.org/html/2607.09426v2)
  - **15분~30분**: 15분 경계 누적효과(CFE)는 짧은 지평에선 작거나 음수, 첫 30분은 단기 반전 — [arXiv](https://arxiv.org/html/2607.09426v2)
  - **4~12시간**: CFE가 양으로 돌아 8~12시간에 정점. 6종 중 4종에서 4~12시간 모든 지평 95% 유의(SOL 8h만 비유의). 분해: 공개신호 성분 4h <1bp → 8h 9.8bp, 12h 16.9bp, 과거 흐름 성분 5~6bp로 안정 — [arXiv](https://arxiv.org/html/2607.09426v2)
  - BTC z≥2 불균형의 누적효과: 일반 시점 −0.04 SD → 정시(top of hour) −0.20 SD — [arXiv](https://arxiv.org/html/2607.09426v2)
  - 표본 외(2021-07~2024-10, 자산당 약 11.7만 관측): 연속수익률 OOS R² 평균 lag만 2.464%, TI28만 2.090%, 결합 3.367%(BTC 3.822%, ETH 4.772%, XRP 2.244%, SOL 1.595%, DOGE 1.926%, ADA 5.846%). 방향 AUC 평균 0.6011, 정확도 57.12%. 이 OOS는 **15분 경계 시작 수익률** 예측이다 — [arXiv](https://arxiv.org/html/2607.09426v2)
- **Bieganowski & Ślepaczuk (2026), "Explainable Patterns in Cryptocurrency Microstructure", arXiv:2602.00776** [전문]
  - 바이낸스 선물 BTC·LTC·ETC·ENJ·ROSE, 1초 호가·체결, 2022-01-01~2025-10-12, CatBoost(GMADL 목적함수). **목표는 3초 뒤 중간가 로그수익률 단일 지평**, 다른 지평 감쇠는 미보고(한계로 명시) — [arXiv](https://arxiv.org/html/2602.00776v1)
  - SHAP 상위: OFI·스프레드·VWAP-중간가 괴리. OFI 효과는 대체로 단조, 극단에서 오목. **상대 틱이 큰 자산일수록 불균형 효과가 강함** — [arXiv](https://arxiv.org/html/2602.00776v1)
- **Jha 외 (2020), "Deep Learning for Digital Asset Limit Order Books", arXiv:2010.01241** [초록만]: 코인베이스 BTC 현물 LOB, temporal CNN, **2초 지평 walk-forward 정확도 71%** — [arXiv](https://arxiv.org/abs/2010.01241). (검색 요약은 "최대 1분까지 예측력 지속"이라 했으나 초록엔 2초만 있음 — 원문 미확인)
- **Silantyev (2019), "Order flow analysis of cryptocurrency markets", Digital Finance 1(1):191–218, DOI 10.1007/s42521-019-00007-w** [검색 요약만]: BitMEX XBTUSD. **체결 흐름 불균형(TFI)이 동시점 가격변화를 호가 OFI(Cont-Kukanov-Stoikov 식)보다 잘 설명**. 크립토는 깊이가 얇고 호가 갱신 빈도가 낮다 — [IDEAS](https://ideas.repec.org/a/spr/digfin/v1y2019i1d10.1007_s42521-019-00007-w.html). 동시점 설명력이지 예측력이 아님에 유의.
- **Digital Finance (2023) 논문, DOI 10.1007/s42521-023-00095-9** [검색 요약만, 저자 미확인, 원문 503으로 열기 실패]: BTC·ETH·스테이블코인, 2019-04~2020-10. 주문흐름은 **5분~1시간 단기 수익률에 영향, 하루 단위로는 영향 없음**. USD 마켓에선 충격이 미미, USDT 마켓에선 큼. 숙련 거래자가 일중 불균형에 반대매매로 대응(주문흐름 자기상관 이용) — [Springer](https://link.springer.com/10.1007/s42521-023-00095-9)
- **Kolm, Turiel, Westray (2023), "Deep order flow imbalance: Extracting alpha at multiple horizons from the limit order book", Mathematical Finance 33(4):1044–1081, DOI 10.1111/mafi.12413** [검색 요약만, 주식] : 나스닥 115종목(LOBSTER, 2019-01~2020-01). **예측의 유효 지평은 평균 가격변화 약 2회분**. 주문흐름 입력 모델이 호가 원자료 모델보다 대부분 우수 — [SSRN](https://papers.ssrn.com/abstract=3900141), [IDEAS](https://ideas.repec.org/a/bla/mathfi/v33y2023i4p1044-1081.html)
- **Jeon (2026), "When Does Order Flow Matter? State-Dependent L2 Liquidity-State Transitions in Crypto Futures", arXiv:2607.09230** [초록만]: 바이낸스 BTC·ETH 선물 2023~2026, 20단 호가. 수익률이 아니라 **유동성 상태 전이** 예측. 주문흐름은 L2 상태 모델 위에 얹을 때만 가치(대체 아님). ETH는 스트레스 국면에서 가장 유용, BTC는 5분 지평에서 산발적 통과만 — [arXiv](https://arxiv.org/abs/2607.09230)
- **VPIN**: 크립토 VPIN→점프 예측 실증 논문은 찾지 못함. 주식 쪽은 Andersen·Bondarenko가 "VPIN은 미래 변동성에 증분 예측력 없음"으로 반박 — [검색 요약](https://repec.econ.au.dk/repec/creates/rp/11/rp11_50.pdf) [검색 요약만]. Easley·O'Hara·Yang·Zhang(2024, SSRN 4814346)은 VPIN 등 미시구조 지표로 크립토 수익률·Jarque-Bera 변화 예측(2021-01~2023-07) — [PDF](https://stoye.economics.cornell.edu/docs/Easley_ssrn-4814346.pdf) [PDF 압축 해제 실패, 검색 요약만, 수치 미확인]

### Inferences
- 근거가 가리키는 그림: (a) 초 단위 OFI/TFI 예측력 — 가장 강하지만 HFT 영역, (b) 1~5분 — 이미 대부분 소멸(Kim·Hansen 1분 결과, Kolm "가격변화 2회분" 지평), (c) 수시간 — 15분 경계 같은 **알고리즘 주기 구조**에 기대는 약한 효과가 따로 존재.
- 이 프로젝트의 일봉 E3 팩터(taker_buy_ratio_7d 등)는 (c)보다도 느린 영역이라, 위 초 단위 문헌은 직접 근거가 안 된다.
- Bieganowski의 "틱이 클수록 불균형 효과 강함"은 이 저장소의 기존 연구(커밋 7631270 "orderbook tick-size breakdown")와 같은 방향이라 교차 인용할 만하다.

### Gaps
- **시간 단위(1h) taker-buy ratio 단독 예측력**을 정면으로 다룬 심사 논문은 못 찾음. Kim·Hansen의 OI가 사실상 같은 변수(테이커 매수−매도 비율)지만 결과는 15분 경계 조건부.
- "Anastasopoulos" 크립토 OFI 논문은 검색으로 특정되지 않음(사용자가 말한 저자명 확인 필요).
- 지평별 감쇠 곡선(1s→10s→1m→5m의 R² 또는 IC)을 한 표로 낸 크립토 논문은 못 찾음. Bieganowski·Jha 모두 단일 지평.
- Bybit·Hyperliquid 데이터를 쓴 학술 연구는 이번 조사에서 확인 못 함(Zheng 외 2023이 Bybit·OKEx 다거래소 신호를 쓴다는 검색 요약뿐).

## Q2. 중빈도(분~시간)에서 비용 차감 후 수익이 나나

### Takeaway
비용 차감 후 수익을 **확인 가능한 형태로** 보인 연구는 이번에 열어본 자료 중 없다. Kim·Hansen은 15분 경계 신호의 실현 크기가 경계당 약 0.5bp로 **테이커 수수료 1회의 약 1/10**이라 단독 매매가 아니라 체결·유동성 공급 입력으로 쓰라고 스스로 결론낸다.

### Cited Findings
- Kim & Hansen: "sign-weighted realized forecast target"이 경계당 **약 0.5bp**, 표준 테이커 5.0bp의 약 1/10(메이커 2.0bp 언급). 비용 차감 전략은 제시하지 않고 **체결·유동성 공급의 입력**으로 위치시킴 — [arXiv](https://arxiv.org/html/2607.09426v2)
- Bieganowski & Ślepaczuk(3초 지평) 표 1·2는 **총수익(gross)**으로 보이며 수수료율·순수익 수치 없음, 지연 미모델링이라 저자 스스로 "상한"이라 함. 테이커: BTC ARC 0.13(보유 0.83보다 낮음), ETC 5.78·ENJ 4.06·ROSE 7.00(5% 유의), LTC 0.07. 메이커: BTC 2.93(IR 5.47)만 양호, 나머지는 음수~0 근처이며 보유 대비 유의한 자산 없음(최저 p=0.1056) — [arXiv](https://arxiv.org/html/2602.00776v1)
- Cestari 외(arXiv 2312.16190, Hawkes 기반 BTC/USD LOB)는 벤치마크보다 평균 이익이 높다고 주장 — [검색 요약](https://arxiv.org/html/2312.16190v1) [검색 요약만, 비용 가정 미확인]

### Inferences
- 3초 지평 결과에서 **소형 알트(ENJ·ROSE·ETC)는 테이커 총수익이 크고 BTC는 거의 없음** → 신호 강도는 유동성이 얕고 틱이 큰 종목에서 크다. 하지만 그 종목들이 메이커 버전에선 음수라, 수동(passive) 체결로는 같은 엣지를 못 먹는다는 역선택 신호로 읽힌다(추론).
- 메이커 1.5~2bp, 테이커 4.5~5bp 비용에서 분~시간 OFI 단독 전략은 근거상 **수익 입증 안 됨**. 이 사용자 기준(수치 인용 주의)으로는 "검증된 수익 사례 없음"으로 보고해야 한다.

### Gaps
- 비용 차감 순수익을 명시한 분~시간 크립토 OFI 논문은 미발견. 실무 블로그(Robot Wealth 등)는 이번에 열지 않음.
- Bieganowski 본문은 "수수료 반영 결과에도 강건"이라 쓰지만 표에 수치가 없음 — 저자 확인 또는 v2 확인 필요.

## Q3. 신호와 최적 체결의 결합: 대기 1분당 알파 손실, 언제 서둘러야 하나

### Takeaway
이론의 공통 결론: **최적 체결 경로 = 신호 없는 Almgren-Chriss 경로 + 기대 주문흐름/신호에 비례한 보정**이고, 신호가 거래 방향과 같으면 앞당겨 체결(urgent), 반대면 늦추거나 일시적으로 반대 매매까지 한다(비단조). 신호 감쇠가 체결 지평보다 매우 빠르면 스케줄 최적화로 얻을 게 거의 없다. 크립토에서 "1분당 몇 bp 손실"을 직접 잰 연구는 못 찾았다.

### Cited Findings
- **Cartea & Jaimungal (2016), "Incorporating order-flow into optimal execution", Mathematics and Financial Economics 10(3):339–364, DOI 10.1007/s11579-016-0162-z** [검색 요약만]: 최적 전략 = Almgren-Chriss 전략 + 체결 지평 동안 **기대 순주문흐름의 가중평균** 보정, 가중치는 영구/일시 선형충격 비율에 비례. 일반 확률과정 주문흐름에서 닫힌 해 — [Springer](https://link.springer.com/doi/10.1007/s11579-016-0162-z), [Oxford ORA 프리프린트](https://ora.ox.ac.uk/objects/uuid:88a23aea-ceb6-4bb0-8b59-fd594d8db92c)
- **Lehalle & Neuman (2019), "Incorporating signals into optimal trading", Finance and Stochastics 23(2):275–311, DOI 10.1007/s00780-019-00382-7** [전문 앞 100k자, ar5iv]
  - OU 신호 + 지수감쇠 일시(transient) 충격에서 명시적 최적해. 일시충격이 순간충격으로 가면 전략이 연속 — [검색 요약](https://spiral.imperial.ac.uk/entities/publication/1236382c-8da9-4280-b78b-147e528abd04), [ar5iv](https://ar5iv.arxiv.org/html/1704.00847)
  - 실증(나스닥 OMX 유럽 13종목 틱): 호가 불균형이 미래 가격 예측. 10체결 뒤 중간가 이동 ≈ 직전 불균형의 0.6배, R² 0.01(노키아)~0.16(볼보·노르데아). 불균형 회귀기울기 3체결 뒤 0.18~0.93, 7체결 뒤 0.05~0.53 — [ar5iv](https://ar5iv.arxiv.org/html/1704.00847)
  - "35초 또는 7체결 시간척도에서 γ≈0.92, σ≈0.22"(γ는 체결시간 기준), 시장충격 κ≈평균 스프레드의 0.1배 — [ar5iv](https://ar5iv.arxiv.org/html/1704.00847)
  - 질적 결론: 거래방향과 **같은** 신호 → 즉시 매도, T/2 전에 대부분 처분(서두름). **반대** 신호 → 처음엔 반대매매 후 매도(비단조). 신호 유무에 따른 IS 개선 수치는 그림 기반 정성 비교뿐 — [ar5iv](https://ar5iv.arxiv.org/html/1704.00847)
  - HFT가 이 불균형 신호를 쓰는 것으로 보인다는 실증 — [검색 요약](https://spiral.imperial.ac.uk/entities/publication/1236382c-8da9-4280-b78b-147e528abd04)
- **Neuman & Voß, "Optimal Signal-Adaptive Trading with Temporary and Transient Price Impact", arXiv:2002.09549** (SIAM J. Financial Mathematics 게재로 알려졌으나 arXiv 페이지엔 저널 표기 없음 — 미확인) [초록만]: 임의의 유한변동 신호 + 일시·순간 충격. 해는 4개 결합 FBSDE로 명시적. **일시 가격왜곡 자체가 추가 예측변수** 역할. 최적 속도 = 신호 활용 vs 체결가 왜곡 비용의 균형. Lehalle-Neuman의 열린 문제를 해결 — [arXiv](https://arxiv.org/abs/2002.09549)
- 단기 알파가 거래 지평 대비 매우 빨리 감쇠하면 "스케줄 최적화로 얻을 여지가 거의 없다" — [USPTO 특허 8433645 발췌](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/8433645) [검색 요약만, 실무 특허라 학술 근거 아님]
- 관련 후속: 드리프트로 신호를 넣은 정적·동적 체결 비교 [arXiv 1811.11265](https://arxiv.org/pdf/1811.11265.pdf), 일반 마르코프 신호 HJB [Banka·Cartea·Körber, arXiv 2306.00621](https://arxiv.org/pdf/2306.00621v3) [둘 다 검색 요약만]
- 크립토 체결 RL에 다거래소 신호를 넣으면 추가 정보가 있다는 연구: Zheng·He·Yang (2023), "Optimal Execution Using Reinforcement Learning", arXiv:2306.17178 [초록만, 수치 없음] — [arXiv](https://arxiv.org/abs/2306.17178)

### Inferences (수동 RL 체결이 1~4분 기다리는 설계에 대한 함의)
- **초 단위 OFI는 1~4분 대기 동안 거의 다 사라진다.** 크립토 근거(3초·2초 지평이 최강, 1분 OI 예측력 미미)상 진입 신호가 초 단위 미시구조라면 수동 대기는 알파를 통째로 잃는다. 반대로 신호가 **일·시간 단위(이 프로젝트의 일 리밸런싱 팩터)**라면 1~4분 대기로 잃는 알파는 무시할 만하고, 수동 체결로 아끼는 스프레드+수수료 차(테이커 4.5~5bp − 메이커 1.5~2bp ≈ 3bp)가 더 크다(추론, 이 저장소에서 직접 측정 필요).
- **1분당 알파 손실 근사**: 신호가 OU로 감쇠하고 반감기 h라면 대기 τ 동안 남는 알파 비율 ≈ 0.5^(τ/h). Lehalle-Neuman의 γ≈0.92를 "7체결(≈35초)당 지속률"로 해석하면 반감기 ≈ ln0.5/ln0.92 ≈ 8.3구간 ≈ 약 4.8분(유럽 주식, 해석 가정 포함 — 크립토 값 아님, 인용 금지 수준). 크립토 반감기는 직접 추정해야 한다.
- **언제 서둘러야 하나(이론 결론 정리)**: ① 단기 신호가 거래 방향과 같고 강할 때(가격이 도망감) → 테이커로 앞당김, ② 신호가 반대면 대기·지정가 유리, ③ 신호 반감기 ≪ 체결 지평이면 스케줄 조정 이득 작음. → RL 상태에 "현재 OFI/TFI 부호×거래방향"을 넣고 시장가 전환을 허용하는 구조가 이론과 맞다. 이는 이 저장소의 "지정가 5분 → 시장가" 체결 백테스트(커밋 3cd8188)와 같은 형태.
- Bieganowski 메이커 결과(소형 알트 음수)는 **수동 체결의 역선택**을 시사: 지정가가 체결되는 순간은 불리한 주문흐름이 온 순간일 가능성이 크다. RL 보상에 체결 후 수초~수분 마크아웃을 넣어야 한다(추론).

### Gaps
- 크립토에서 "체결 지연 1분당 bp 손실"을 직접 측정한 학술 연구는 미발견.
- Almgren-Chriss with drift 원전(Almgren 2003 등), Cartea-Jaimungal-Penalva 교과서(2015) 해당 장, Cartea·Donnelly·Jaimungal "Enhancing trading strategies with order book signals"(Applied Mathematical Finance 2018로 알려짐)은 이번에 열지 못함 — 서지 미검증.

## 도서관에서 전문 확보할 유료 논문 목록 (확인된 서지만)
| 논문 | 저자 | 저널·연도 | DOI | 이번 확인 수준 |
|---|---|---|---|---|
| Incorporating signals into optimal trading | Lehalle, Neuman | Finance and Stochastics 23(2):275–311, 2019 | 10.1007/s00780-019-00382-7 | arXiv 1704.00847 전문(무료) |
| Incorporating order-flow into optimal execution | Cartea, Jaimungal | Mathematics and Financial Economics 10(3):339–364, 2016 | 10.1007/s11579-016-0162-z | 검색 요약(Oxford ORA 프리프린트 무료) |
| Deep order flow imbalance: Extracting alpha at multiple horizons from the LOB | Kolm, Turiel, Westray | Mathematical Finance 33(4):1044–1081, 2023 | 10.1111/mafi.12413 | 검색 요약(SSRN 3900141) |
| Order flow analysis of cryptocurrency markets | Silantyev | Digital Finance 1(1):191–218, 2019 | 10.1007/s42521-019-00007-w | 검색 요약 |
| (제목 미확인) 크립토 주문흐름·수익률, USD vs USDT | 미확인 | Digital Finance, 2023 | 10.1007/s42521-023-00095-9 | 검색 요약(원문 503) |
| Microstructure and market dynamics in crypto markets | Easley, O'Hara, Yang, Zhang | SSRN WP 4814346, 2024 | — | PDF 받았으나 텍스트 추출 실패 |
| Optimal signal-adaptive trading with temporary and transient price impact | Neuman, Voß | (SIFIN 게재 여부 미확인) | arXiv 2002.09549 | 초록 |
