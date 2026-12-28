# 크립토 선물·무기한의 장중·단기(1시간~수일) 모멘텀·반전 전략 (2018–2026)

> 조사일 2026-12-26. 표기: **[전문]** 본문을 직접 열어 수치를 확인함 / **[초록]** 초록·서지 페이지만 열람 / **[미열람]** 검색 결과 요약만 봤고 원문을 못 엶(수치 인용 금지, 도서관 접근 후 확인 대상).
> 이번 조사의 도구 호출은 약 20회였다. 학술 PDF 상당수가 403(ScienceDirect, Birmingham, Hull, Reading)이라 아래 "Gaps"가 많다.

## 1. 장중·단기 모멘텀/반전을 기록한 논문과 정확한 수치

### Takeaway
1시간~1일 구간 크립토 문헌의 결론은 "작은·비유동 코인은 일 단위 반전, 크고 유동적인 코인은 일 단위 모멘텀(또는 약한 반전)"으로 갈린다. 큰 수익률 수치(일 1~2%, 주 2~4%)는 거의 모두 동일가중·소형 코인에서 나온 값이다. 바이낸스 상위 무기한 6종을 직접 다룬 2026년 논문(Kim & Hansen)은 15분 경계의 예측력이 통계적으로는 매우 강하지만(OOS R² 평균 2.5~3.4%) 경계당 기대값은 약 0.5bp로 수수료의 1/10 수준이라고 보고한다.

### Cited Findings

**(a) 장중 시계열 모멘텀 (Gao 외 방식)**
- [미열람] 원조 주식 연구: Gao·Han·Li·Zhou, S&P500 ETF 1993–2013에서 첫 30분 수익률이 마지막 30분 수익률을 예측, 예측 R² 1.6%, 변동성·거래량이 높을수록 예측력 증가. 검색 요약으로만 확인 — [Gao et al. PDF](https://www3.nd.edu/~zda/intramom.pdf); [Alpha Architect 요약](https://alphaarchitect.com/2014/08/attention-prop-traders-the-first-half-hour-of-trading-predicts-the-last-half-hour/)
- [미열람] Shen·Urquhart·Wang, "Bitcoin intraday time-series momentum", *Financial Review* (2022). 24시간 시장이라 거래량을 "시장 시간" 대용으로 쓰고, 거래량·변동성이 가장 큰 첫 세션이 마지막 30분을 가장 잘 예측한다고 보고. 표본 내·외 모두 유의, 원인은 늦게 정보를 받은 매매가 아니라 유동성 공급. 시장 타이밍·자산배분 이득이 BTC 하락기에 특히 크다고 함. 계수·R²·비용 반영 여부는 원문 미확인 — [Birmingham 서지](https://research.birmingham.ac.uk/en/publications/bitcoin-intraday-time-series-momentum/); [Reading 수락 원고(접속 실패)](https://reading-9.eprints-hosting.org/100181/3/21Sep2021Bitcoin%20Intraday%20Time-Series%20Momentum.R2.pdf)
- [미열람] Wen·Bouri·Xu·Zhao, "Intraday return predictability in the cryptocurrency markets: Momentum, reversal, or both", *North American Journal of Economics and Finance* (2022), DOI 10.1016/j.najef.2022.101733. 키워드는 시장 타이밍·포트폴리오 선택. 결론(모멘텀/반전) 미확인 — [EconBiz](https://www.econbiz.de/Record/intraday-return-predictability-in-the-cryptocurrency-markets-momentum-reversal-or-both/10013534113)

**(b) 바이낸스 무기한 15분 경계 효과 (가장 최근·가장 관련 깊음)**
- [전문, 앞 100k자] Kim & Hansen, "The Quarter-Hour Effect: Periodic Algorithmic Trading and Return Predictability in Cryptocurrency Futures", arXiv 2607.09426 (v2 2026-07-16). 바이낸스 USDT 무기한 BTC·ETH·XRP·SOL·DOGE·ADA, 2021-01-01~2024-10-31, OOS 2021-07~2024-10(자산당 약 11.7만 개 15분 경계) — [arXiv HTML](https://arxiv.org/html/2607.09426v2)
  - 1분·5분·15분 정각에 변동성·거래량 급증(알고리즘 매매). 1분 자기상관 지도에서 15분 경계의 lag-1 수익률 자기상관은 **음수**(경계 직후 짧은 반전) — 같은 출처
  - 경계 10초 수익률 예측 OOS R²(Lag+TI28): BTC 3.82%, ETH 4.77%, XRP 2.24%, SOL 1.60%, DOGE 1.93%, ADA 5.85%, 평균 3.37%. Diebold-Mariano t(Lag 대 0): BTC 13.55 · ETH 15.63 · ADA 22.95. 방향 적중률 평균 57.1%, AUC 0.601 — 같은 출처
  - **그러나 경계당 부호가중 기대값 약 0.5bp** = 테이커 수수료(5bp)의 1/10, 왕복의 1/20. 저자들 스스로 "비용 차감 전략이 아니다"라고 명시. 수수료 가정: 테이커 5.0bp, 메이커 2.0bp — 같은 출처
  - 15분 경계 **주문 불균형**은 4~12시간 뒤 수익률을 양(+)으로 예측(6종목 중 4종목이 각 시계에서 95% 유의). 사분위 범위 효과: 지연 주문흐름 성분 약 5~6bp, 공개 신호 성분 4시간 <1bp → 8시간 9.8bp → 12시간 16.9bp. 누적 예측 효과는 처음 30분은 음수, 이후 양수로 돌아 8~12시간에 정점. 1분·5분 경계는 이후 수익률과 연관 거의 없음 — 같은 출처

**(c) 단면(cross-sectional) 단기 반전 — 일 단위**
- [전문] Bianchi·Babiak·Dickerson, "Trading volume and liquidity provision in cryptocurrency markets", Sveriges Riksbank WP 413 (2022-05). USD 대비 페어, 여러 중앙화 거래소, 2017-03-01~2022-03-01, 일 단위(00:00 UTC) — [Riksbank PDF](https://www.riksbank.se/globalassets/media/rapporter/working-papers/2022/no.-413-trading-volume-and-liquidity-provision-in-cryptocurreny-markets.pdf)
  - 표준 단기 반전 롱숏: 동일가중 일 평균 2.2%(p=0.000, 일 샤프 0.37), 시총가중 일 0.6%(p=0.001, 일 샤프 0.06) — 같은 출처
  - 거래량 조건부: 동일가중 저거래량 반전 일 1.26%(p=0.001) vs 고거래량 0.54%(p=0.002). 시총가중 저거래량 0.65%(p=0.002) vs 고거래량 −0.19%(p=0.251, 유의하지 않음) — 같은 출처
  - 비용(롱 30bp·숏 40bp 고정) 차감 후 동일가중 표준 반전 일 1.68%(p=0.001)로 유지되지만, **시총가중은 어떤 전략도 양의 유의 수익 없음**, 시총가중 알파도 비용 후 유의성 소멸 — 같은 출처
  - 동일가중 조건부 반전 누적수익은 2021년 초 이후 평평해짐 — 같은 출처
- [초록] Zaremba·Bilgin·Long·Mercik·Szczygielski, "Up or down? Short-term reversal, momentum, and liquidity effects in cryptocurrency markets", *International Review of Financial Analysis* 78 (2021), DOI 10.1016/j.irfa.2021.101908. 3,600개 이상 코인 일봉: 전일 수익률이 낮은 코인이 높은 코인보다 다음날 수익률이 높음(반전). 반전은 비유동성 때문이고 **가장 크고 거래 가능한 코인은 일 단위 모멘텀**을 보임. 스프레드·t값은 원문 필요 — [IDEAS/RePEc](https://ideas.repec.org/a/eee/finana/v78y2021ics1057521921002349.html)
- [미열람] 200개 코인 2015–2019 연구(검색 요약): 승자-패자 반전 스프레드가 일 6.78%(t=37.70), 주 8.69%(t=9.60), 월 15.72%(t=3.54) 리밸런싱에서 유의하다는 요약 — 원 논문을 특정하지 못해 인용 보류 — [검색 결과 중 springeropen 표](https://jfin-swufe.springeropen.com/articles/10.1186/s40854-021-00291-9/tables/11)

**(d) 단면 추세 — 주 단위(참고: 이 과제의 상한 시계)**
- [전문] Fieberg·Liedtke·Poddig·Walker·Zaremba, "A Trend Factor for the Cross Section of Cryptocurrency Returns", *JFQA* (2025, 오픈액세스), DOI 10.1017/S0022109024000747. 3,000개 이상 코인, 2015-04~2022-05, 가격·거래량 기술지표를 머신러닝으로 합친 CTREND, 시총가중 주간 리밸런싱 — [Cambridge PDF](https://www.cambridge.org/core/services/aop-cambridge-core/content/view/S0022109024000747)
  - 롱숏 연환산 샤프 1.94, 주간 알파 2.62%(t=4.22). 약세장에서도 주 3.25% — 같은 출처
  - 주간 회전율 68%. 비용(롱/숏 30/40 ~ 50/60bp) 차감 후 주 2.90%(t=3.89)~2.35%(t=3.16). 손익분기 비용 1.41%, 5% 유의성 유지 한계 0.88%. 상위 100 코인만으로 주 2.45~1.90% — 같은 출처
  - 보유 기간을 4주까지 늘려도 알파 유의 — 같은 출처

**(e) 이벤트형 일중 모멘텀 (이상 수익일)**
- [전문] Caporale & Plastun, "Momentum effects in the cryptocurrency market after one-day abnormal returns", *Financial Markets and Portfolio Management* 34 (2020) 251–266, DOI 10.1007/s11408-020-00357-1. BTC·ETH·LTC/USD 시간봉, 2015-01-01~2019-09-01 — [Brunel 전문 PDF](https://bura.brunel.ac.uk/bitstream/2438/20686/6/FullText.pdf)
  - 이상 수익일(양/음)에는 그날 남은 시간 동안 같은 방향으로 움직임(일중 모멘텀), 다음날 초반 몇 시간도 지속. 예외: BTC 양의 이상일·ETH 음의 이상일은 반대(역추세) — 같은 출처
  - 양의 이상일 전략1(이상일 판정 시점에 진입 → 당일 종가 청산): BTC 49회 성공률 86% 건당 2.92%, LTC 38회 건당 8.19%, ETH 58회 건당 8.75%. 다음날 전략2는 BTC 건당 1.54%(t=1.75, 무작위와 구분 안 됨) — 같은 출처
  - **비용 미반영**이라고 명시. 4년 8개월에 종목당 40~60회라 "연 수백 회" 조건에 못 미침 — 같은 출처

**(f) 시간봉 기술적 전략·ML (참고)**
- [초록] Mroziewicz & Ślepaczuk, arXiv 2602.10785 (2026-02): BTC 1~60분 6개 주기 EMA 전략, 워크포워드, 거래당 0.1% 비용 가정, 손익분기 비용 약 0.4%/거래. 매수보유와 비슷한 수익·낮은 낙폭 — [arXiv](https://arxiv.org/abs/2602.10785)
- [미열람] Bysik & Ślepaczuk (arXiv 2026): BTC-USDT 시간봉 약 7만 개, 부호 기반 단순 전략은 10bp 비용에서 실패, 예측 크기가 비용 임계값을 넘을 때만 거래하는 필터를 넣으면 일부 설정에서 수익성 회복(검색 요약) — [EconPapers 2606.00060](https://econpapers.repec.org/RePEc:arx:papers:2606.00060)
- [미열람] Han·Kang·Ryu: 실제 수수료·틱·체결 데이터 기반 슬리피지로 비용을 모형화하면 시계열 모멘텀은 강하고 단면 모멘텀은 약함(검색 요약) — [AUT ACFR PDF](https://acfr.aut.ac.nz/__data/assets/pdf_file/0009/918729/Time_Series_and_Cross_Sectional_Momentum_in_the_Cryptocurrency_Market_with_IA.pdf)

### Inferences
- "크고 유동적인 코인은 일 단위 모멘텀"(Zaremba 외)과 "시총가중 반전은 비용 후 0"(Bianchi 외)을 합치면, 바이낸스 상위 50 무기한에서 **일 단위 단면 반전은 비용을 넘기 어렵다**고 봐야 한다. 프로젝트 M2 실측(상위 50에서 ret_1w가 1일 전방 IC −0.040/−0.020으로 약한 반전, `results/m2_factors_v1.md`)은 크기가 작다는 점에서 이 결론과 맞는다. 다만 그 IC가 비용을 넘는지는 이 조사로 판단할 수 없다.
- 장중 예측력은 "통계적 유의 ≠ 수익"의 전형이다. 15분 경계 효과는 t>10인데 기대값이 0.5bp다. 1~4분 수동 체결 대기를 견딜 신호를 찾는다면 Kim & Hansen의 **주문 불균형 → 4~12시간** 성분(최대 사분위 효과 약 17bp)이 이 문헌들 가운데 유일하게 크기와 지속 시간이 모두 맞는 후보다. 단, 사분위 범위 효과는 매매 수익이 아니다.

### Gaps
- Shen·Urquhart·Wang(2022)의 계수·R²·전략 수익·비용 처리: Reading·Birmingham 사이트가 403/봇 차단이라 못 엶.
- Wen 외(2022)의 결론과 수치: ScienceDirect 403.
- Zaremba 외(2021)의 대형 코인 모멘텀 크기: 초록만 확인.
- 1시간 단위 **단면** 반전/모멘텀을 바이낸스 무기한에서 직접 측정한 동료심사 논문은 찾지 못했다(검색에 걸린 건 비동료심사 GitHub 저장소 2개뿐이라 인용하지 않음).

## 2. 신호 감쇠 속도(알파 반감기)와 체결 지연 민감도

### Takeaway
분 단위 효과(15분 경계 수익률)는 수십 초~몇 분 안에 소진되고 경계 직후 짧은 반전까지 있어, 1~4분 수동 체결 대기와 양립하기 어렵다. 지속성 증거가 있는 건 (i) 15분 경계 주문 불균형의 4~12시간 예측(처음 30분은 오히려 음수), (ii) 이상 수익일 일중 모멘텀(당일 종료~다음날 초반), (iii) 주간 추세(4주까지 유지)다.

### Cited Findings
- 15분 경계 주문 불균형의 누적 예측 효과는 첫 30분 동안 음수, 이후 양수로 바뀌어 보통 8~12시간에 정점. 1분·5분 경계는 이후 수익률과 연관이 거의 없음 — [Kim & Hansen 2026](https://arxiv.org/html/2607.09426v2)
- 같은 논문의 수익률 예측은 경계 후 10초 창 한 시계에서만 검정(지연별 감쇠 곡선은 없음) — [Kim & Hansen 2026](https://arxiv.org/html/2607.09426v2)
- 이상 수익일 모멘텀은 판정 후 당일 종료까지 이어지고 다음날 초반에도 관측되며, 저자들은 "끝날 때까지 시간이 있어 이용할 여유가 있다"고 서술. 다만 전략1은 그날이 이상 수익일인지 판정하는 시점 모수(사후 추정)에 의존 — [Caporale & Plastun 2020](https://bura.brunel.ac.uk/bitstream/2438/20686/6/FullText.pdf)
- CTREND는 보유 4주까지 알파 유의 — [Fieberg 외 2025](https://www.cambridge.org/core/services/aop-cambridge-core/content/view/S0022109024000747)
- Bianchi 외는 일봉 종가 기반 반전이 "항상 종가에 체결되는 지정가 주문을 가진 가상의 유동성 공급자"의 수익이라고 명시(체결 가능성 가정의 한계) — [Riksbank WP 413](https://www.riksbank.se/globalassets/media/rapporter/working-papers/2022/no.-413-trading-volume-and-liquidity-provision-in-cryptocurreny-markets.pdf)

### Inferences
- 반전(유동성 공급형) 신호를 **수동 지정가로 체결**하면 체결되는 주문이 바로 역선택된 주문일 가능성이 크다. Bianchi 외의 "종가 지정가 항상 체결" 가정이 정확히 이 비용을 빼먹는다. 반대로 모멘텀형 신호를 수동으로 기다리면 체결 안 된 주문이 수익 나는 주문이라는 기회비용 문제가 생긴다. 어느 쪽이든 체결 모형(부분 체결·미체결 후 시장가 전환)을 백테스트에 넣어야 한다.

### Gaps
- 1시간~1일 신호에 대해 "신호 후 1·5·15·60분 지연 시 수익 몇 % 남는가"를 표로 낸 크립토 논문은 찾지 못했다.

## 3. 현실적 수수료(메이커 1.5–2bp, 테이커 4.5–5bp)를 넘는가? 2023년 이후 증거

### Takeaway
2023년 이후 표본으로 비용을 명시한 증거는 Kim & Hansen(2021–2024 바이낸스) 하나뿐이고, 결론은 "분 단위 효과는 수수료를 못 넘는다"이다. 일·주 단위 단면 결과의 비용 가정은 30~60bp로 이 사용자의 가정보다 훨씬 보수적이지만, 표본이 2022년 이전이고 이익이 소형·동일가중에 몰려 있다.

### Cited Findings
- 15분 경계 기대값 0.5bp vs 바이낸스 표준 테이커 5.0bp·메이커 2.0bp, 왕복이면 두 번 — [Kim & Hansen 2026](https://arxiv.org/html/2607.09426v2)
- 같은 바이낸스 데이터를 다룬 보도 요약: 경계 움직임은 통계적으로 예측되지만 평균 이득이 바이낸스 수수료보다 한참 작다 — [CryptoSlate](https://cryptoslate.com/?p=559513) (2차 출처, 위 논문과 같은 결론)
- 반전: 30/40bp 비용 후 동일가중은 일 1.68% 유지, 시총가중은 유의한 양의 수익 없음(2017–2022) — [Riksbank WP 413](https://www.riksbank.se/globalassets/media/rapporter/working-papers/2022/no.-413-trading-volume-and-liquidity-provision-in-cryptocurreny-markets.pdf)
- 주간 추세: 손익분기 비용 1.41%, 주간 회전율 68%, 상위 100 코인에서도 비용 후 주 1.90% 이상(2015–2022) — [Fieberg 외 2025](https://www.cambridge.org/core/services/aop-cambridge-core/content/view/S0022109024000747)
- 시간봉 EMA: 0.1%/거래 가정, 손익분기 약 0.4%/거래 — [Mroziewicz & Ślepaczuk 2026](https://arxiv.org/abs/2602.10785)

### Inferences
- 왕복 비용을 메이커 기준 약 4bp, 테이커 기준 약 10bp로 놓으면, 연 수백 회(예: 300회) 거래 시 연간 비용은 메이커 약 12%, 테이커 약 30%(명목 1배 기준) — 단순 산술. 따라서 **거래당 기대값이 최소 10~20bp 이상**인 신호여야 하며, 이 크기는 15분 경계 수익률(0.5bp)로는 불가능하고 4~12시간 주문 불균형(사분위 효과 5~17bp)도 경계선이다.
- 2017–2022 일·주 단위 수익률(일 0.6~2.2%, 주 2~4%)은 2023년 이후 상위 유동 무기한에서 재현될 거라고 가정하면 안 된다. Bianchi 외에서 동일가중 반전 누적수익이 2021년 초 이후 평평해진 것도 같은 방향의 증거다.

### Gaps
- 2024–2026 표본에서 시간~일 단위 단면 모멘텀/반전을 비용 포함해 검증한 동료심사 논문은 찾지 못했다.
- Robot Wealth·Quantpedia·Kaiko·Amberdata의 관련 실무 글은 이번 호출 한도 안에서 열지 못했다.

## 4. 무료 데이터(바이낸스·하이퍼리퀴드 캔들)로 재현 가능한 것 / 원문을 읽어야 할 유료 논문

### Takeaway
캔들만으로 재현 가능한 것: Gao식 장중 시계열 모멘텀(Shen 외), 일 단위 단면 반전·거래량 조건부 반전(Bianchi 외, 일봉+거래량), 이상 수익일 일중 모멘텀(Caporale & Plastun, 시간봉), 주간 CTREND(일봉 기술지표+거래량). Kim & Hansen의 주문 불균형 신호는 체결(aggTrades) 데이터가 필요하지만 바이낸스 data.binance.vision에서 무료로 받을 수 있다.

### Cited Findings
- Bianchi 외 입력: 일 가격·거래량(00:00 UTC 기준)과 CoinGecko 시총, Corwin-Schultz·Abdi-Ranaldo 스프레드는 일 고저가로 계산 — [Riksbank WP 413](https://www.riksbank.se/globalassets/media/rapporter/working-papers/2022/no.-413-trading-volume-and-liquidity-provision-in-cryptocurreny-markets.pdf)
- Caporale & Plastun 입력: BTC·ETH·LTC 일봉·시간봉 OHLC — [FMPM 2020](https://bura.brunel.ac.uk/bitstream/2438/20686/6/FullText.pdf)
- Kim & Hansen 입력: 바이낸스 USDT 무기한 체결 데이터 — [arXiv 2607.09426](https://arxiv.org/html/2607.09426v2)
- CTREND 입력: 일봉 가격·거래량 기반 기술지표(이동평균·오실레이터·거래량·변동성) — [Fieberg 외 2025](https://www.cambridge.org/core/services/aop-cambridge-core/content/view/S0022109024000747)

**도서관에서 전문을 읽을 논문 (우선순위 순)**

| 순위 | 논문 | 저널·연도 | DOI | 이유 |
|---|---|---|---|---|
| 1 | Shen, Urquhart, Wang, "Bitcoin intraday time series momentum" | *The Financial Review*, 2022 | 서지 페이지에서 DOI 확인 못 함(Wiley, Financial Review 57권 추정 — 확인 필요) | 크립토판 Gao 모멘텀의 원전, 세션 정의·OOS·타이밍 이득 |
| 2 | Wen, Bouri, Xu, Zhao, "Intraday return predictability in the cryptocurrency markets: Momentum, reversal, or both" | *North American Journal of Economics and Finance*, 2022 | 10.1016/j.najef.2022.101733 | 장중 모멘텀 vs 반전 직접 비교, 시장 타이밍 경제적 가치 |
| 3 | Zaremba, Bilgin, Long, Mercik, Szczygielski, "Up or down? Short-term reversal, momentum, and liquidity effects in cryptocurrency markets" | *International Review of Financial Analysis* 78, 2021 | 10.1016/j.irfa.2021.101908 | 대형 코인 일 단위 모멘텀 크기 = 상위 50 무기한에 가장 가까운 증거 |
| 4 | Han, Kang, Ryu, 크립토 모멘텀(실제 수수료·틱·슬리피지 반영) | 저널 미확인 (AUT 학회 원고만 확인) | 미확인 | 비용 모형화 방법론 |
| — | Fieberg 외, "A Trend Factor for the Cross Section of Cryptocurrency Returns" | *JFQA*, 2025 | 10.1017/S0022109024000747 | **오픈액세스, 이미 전문 확인** |
| — | Caporale & Plastun | *FMPM* 34, 2020 | 10.1007/s11408-020-00357-1 | **오픈액세스, 이미 전문 확인** |

### Inferences
- 1~4분 수동 체결 + 연 수백 회 + 소액이라는 조건에 가장 가까운 후보는 (1) 15분 경계 주문 불균형 → 4~12시간 보유(체결 데이터 필요), (2) 상위 유동 코인 일 단위 모멘텀(Zaremba 외 원문 수치 확인 후), (3) 이상 수익일 일중 추종(거래 빈도가 낮아 다른 신호와 묶어야 함) 순이다. 일 단위 단면 반전은 상위 유동 종목에서 비용 후 근거가 약해 후순위다.
- 위 모든 수익률은 논문 수치이며, 이 프로젝트 데이터로 재현하기 전까지 확정형으로 인용하면 안 된다.

### Gaps
- 하이퍼리퀴드 무기한을 표본으로 쓴 모멘텀/반전 학술 연구는 찾지 못했다.
- 용량(capacity) 추정을 제시한 논문은 이번에 연 자료 중에 없다. CTREND의 "상위 100 코인에서도 유지"가 가장 가까운 증거다.
