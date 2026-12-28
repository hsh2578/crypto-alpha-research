# 크립토 중빈도 통계적 차익·이상현상 전략 카탈로그 (페어/잔차 stat-arb · lead-lag · 저변동/IVOL/MAX · 변동성 관리)

> 조사일 2026-12-26. 출처 표기: **[전문]** = 본문을 직접 열어 수치 확인, **[초록/스니펫]** = 초록 또는 검색 결과 요약만 봄(본문 미확인, 수치는 재확인 필요).
> 도구 제약: Springer(Financial Innovation·Digital Finance·FMPM)는 503, NBER PDF는 403으로 못 열었다. 그래서 Liu-Tsyvinski-Wu, Li 외 MAX, 변동성관리 모멘텀 논문은 초록/스니펫 수준이다.
> 프로젝트 내부 비교 기준: 우리 M2 결과(상위 50 무기한, 2021-04~2026-11) 저변동(ivol_30d) 1일 전방 IC +0.083/+0.104, max_ret +0.072/+0.092, 달러중립 일 리밸런싱 롱숏은 알트 베타 노출로 MDD −85% — [CLAUDE.md M2 절](results/m2_factors_v1.md)

---

## Q1. 페어/공적분·잔차 stat-arb는 장중·일 단위에서 비용 후 살아남나 (2021년 이후 포함)

### Takeaway
공개 문헌의 "고수익" 페어 결과는 거의 전부 **2018~2019년 표본**이고, 수익의 상당 부분이 **메이커 리베이트(음수 수수료)** 또는 **분 단위 빈도**에서 나온다. 일봉 페어는 수익이 없고(월 −0.07%), 2021년 이후 표본으로 비용까지 넣어 검증한 동료심사 논문은 이번 조사에서 찾지 못했다.

### Cited Findings
- **Tadi & Kortchemski (2021), "Evaluation of Dynamic Cointegration-Based Pairs Trading Strategy in the Cryptocurrency Market", arXiv:2109.10662** [전문] — [arXiv](https://arxiv.org/abs/2109.10662)
  - 거래소 BitMEX, 계약 9종(XBTUSD 무기한, ETHUSD 콴토 무기한, ETH/EOS/LTC/XRP/BCH/TRX/ADA–XBT 선물), **분 단위** 신호. 형성 3개월 → 1주 거래, 39주 롤링(2018-12-26 ~ 2019-09-18 시작 주).
  - 공적분 검정 Engle-Granger(ADF)·KSS·Johansen, OU 반감기로 종목 선택과 룩백 결정(반감기가 가장 짧은 조합 우선).
  - 체결: 최우선 호가와 실제 체결로 시뮬레이션, 호가 물량이 있을 때만 체결, 신호 후 1기간 이상 지연. **대부분 지정가 주문으로 체결**.
  - 수수료: BitMEX 메이커 **−0.025%(리베이트)**, 테이커 0.075%.
  - 결과(시나리오1, 단일 페어): 월평균 수익 ADF 17.3% / KSS 13.9%, 약 90% 월 양수, MDD ≈ 0.15 XBT(초기 ≈1 XBT). **총이익 중 수수료 리베이트가 35%(ADF)·26%(KSS)**. 샤프 6.96 / 6.57(표준편차 30.0% / 25.8%).
  - 시나리오2(Johansen 바스켓): 실현 P&L 1.44 XBT 중 **리베이트가 0.81 XBT(56%)**, 샤프 7.94(표준편차 24.7%).
  - 시나리오3(개별 페어): 이익일 비율 63~82%, P&L 0.1~3.63 XBT, 바이앤홀드는 전부 음수(2019 약세 구간).
- **Fil & Kristoufek (2020), "Pairs Trading in Cryptocurrency Markets", IEEE Access 8:172644–172651, DOI 10.1109/ACCESS.2020.3024619** [초록/스니펫] — [IEEE Xplore](https://ieeexplore.ieee.org/document/9200323); [DOAJ](https://doaj.org/article/8fbfa5ffeaae44a5a4c635f23f5ca05c)
  - 바이낸스 26개 코인, 5분·1시간·일 빈도, 거리법·공적분법.
  - 일봉 거리법 월 **−0.07%**, 5분봉에서 월 **11.61%**. 저자 스스로 "파라미터, 거래비용, 체결 창에 매우 민감"하다고 씀. 일봉엔 없고 장중 가격에만 단순 평균회귀가 있다고 결론.
- **Fischer, Krauss & Deinert (2019), "Statistical Arbitrage in Cryptocurrency Markets", J. Risk Financial Manag. 12(1):31** [전문] — [MDPI](https://www.mdpi.com/1911-8074/12/1/31)
  - 페어가 아니라 **크로스섹션 단기 반전형 stat-arb**: 40개 코인 분 데이터(2018-01-05~09-07, 표본 외 2018-06-18~09-07, 주로 Bitfinex).
  - 랜덤포레스트가 과거 20~1,440분 수익률로 "다음 120분 중앙값 초과 확률" 예측 → 상위 3 롱 / 하위 3 숏, **120분 보유**, 신호 후 1분 지연 체결.
  - 비용 **편도 15bp(왕복 30bp)** 후: 일평균 7.1bp, 거래당 3.8bp(119,829건), 연 29.0%, 샤프 2.55, MDD −2.4%. 로지스틱 회귀 연 18.8%, 샤프 1.42. 같은 기간 BTC 연 −18.8%.
  - 표본 외 기간이 **약 12주**뿐이고 2018 약세장 한 구간이다.
- He·Manela·Ross·von Wachter "Fundamentals of Perpetual Futures"(arXiv:2212.06888) 부록에 선물–현물 30일 롤링 공적분 잔차를 거래하는 순수 통계 전략이 전 코인에서 이익이라는 기술이 있다(검색 요약 기준, 본문 미확인) [초록/스니펫] — [arXiv](https://arxiv.org/abs/2212.06888v2)
- 2024~2025 신규: RL 페어 트레이딩(arXiv:2407.16103)은 바이낸스 BTC-법정화폐 페어, 수수료 0.02% 가정 [초록/스니펫] — [arXiv](https://arxiv.org/pdf/2407.16103). MDPI Engineering Proceedings(2023)는 26개 바이낸스 코인 1·5·60분, **2018년 데이터**로 NSGA-II 선택법 제안 [초록/스니펫] — [MDPI](https://mdpi.com/2673-4591/38/1/74)
- 크립토 무기한선물에 PCA/고유포트폴리오 잔차 stat-arb(Avellaneda-Lee형)를 적용한 동료심사 논문은 검색에서 나오지 않았다. 검색에 걸린 PCA 잔차 연구(Attention Factors arXiv:2510.11616, 오토인코더 arXiv:2402.08233)는 주식 패널이다 [초록/스니펫] — [arXiv 2510.11616](https://arxiv.org/pdf/2510.11616); [arXiv 2402.08233](https://arxiv.org/pdf/2402.08233)

### Inferences
- Tadi-Kortchemski 수익의 26~56%가 메이커 리베이트였다. 바이낸스 USDT-M 일반 등급 메이커 수수료는 양수(프로젝트 가정 0.02%)이므로 **같은 전략을 지금 바이낸스에 옮기면 리베이트 몫이 사라지고 오히려 메이커 비용이 붙는다.** 샤프 7~8은 2019년 BitMEX 특유 구조와 39주 표본에서 나온 값으로, 인용하면 안 된다.
- 세 논문 모두 "장중(분~2시간) 평균회귀는 있고 일봉엔 없다"로 수렴한다. 1~4분 지정가 체결과 반감기가 맞는 영역은 **분~수 시간 반감기 페어/반전**이다. 다만 Fischer 외의 거래당 순이익 3.8bp는 우리 비용(메이커 0.02%×2 + 슬리피지)으로 보면 거의 0이 된다. 지정가 체결로 편도 비용을 2bp 근처까지 내리지 못하면 성립하지 않는다.
- 우리 데이터(1분봉 416종목, 1초 호가 20개 알트)로 재현 가능한 범위: Fil-Kristoufek(5분 거리법/공적분)과 Fischer 외(120분 크로스섹션 반전)는 무료 데이터만으로 재현할 수 있다. Tadi는 BitMEX 호가가 필요하다(Tardis 유료).

### Gaps
- Leung & Nguyen(2019, 공적분 크립토 포트폴리오), Jaeger 외 deep stat-arb의 크립토 적용, 2021년 이후 바이낸스 페어 결과는 이번에 원문을 열지 못했다.
- Fil-Kristoufek의 비용 가정, 거래 횟수, 표본 기간은 본문 미확인.
- 페어 신호 반감기의 실측 분포(분 단위)를 보고한 2022년 이후 연구는 찾지 못했다.

---

## Q2. 코인 간(BTC→알트)·거래소 간 lead-lag이 분~시간 단위로 지속돼 패시브로 잡을 수 있나

### Takeaway
확인된 lead-lag은 대부분 **초~수십 초** 단위다(거래소 간 최대 약 15초). 틱 단위에서는 오히려 BTC가 후행하는 경우가 많다는 연구도 있다. 1~4분 패시브 체결로 먹을 수 있는 "분~시간 지속" lead-lag을 비용 후 수익으로 입증한 원문은 이번 조사에서 확인하지 못했다.

### Cited Findings
- Kurihara & Matsumoto, "Price Transmission from Bitcoin to Altcoins: High-Frequency Evidence and Implications for Trading Strategy", *Asia-Pacific Financial Markets* — 고빈도 데이터로 BTC 선행수익률을 신호로 쓰는 lag 전략을 만들었고, 지연 구조가 뚜렷한 소형 알트를 대상으로 했다. ML 버전이 여러 장세에서 바이앤홀드를 이겼다고 함. 1분 간격 분석이라는 스니펫이 있음 [초록/스니펫, 비용·수익 수치 미확인] — [Titech 저장소](https://t2r2.star.titech.ac.jp/rrws/file/CTT100941776/ATD100000413/)
- 사우샘프턴 박사논문(틱 단위 호가 데이터): 코인·거래소 간 lead-lag이 매우 빠르게 변하고, **고빈도에서는 BTC가 자주 후행**한다. BTC 호가 회복력과 관련 있고, 미국 주식 개장 시간에는 lead-lag이 약해진다 [초록/스니펫] — [Southampton](https://eprints.soton.ac.uk/504578/1/Final_Thesis_for_archive.pdf)
- 코펜하겐 경영대 논문: 일부 거래소의 BTC 가격이 다른 거래소를 **최대 15초** 지연으로 따라감 [초록/스니펫] — [CBS](https://research-api.cbs.dk/ws/portalfiles/portal/59795067/612646_High_Frequency_Lead_Lag_Relationships_in_The_Bitcoin_Market.pdf)
- Eross·McGroarty·Urquhart "The intraday dynamics of Bitcoin": 5분 데이터로 수익·거래량·변동성 간 그랜저 인과를 봄 [초록/스니펫] — [Southampton eprints](https://eprints.soton.ac.uk/429352/)
- 상대 근거: Fischer 외(2019)의 120분 반전 신호는 **과거 20~1,440분 수익률**만으로 예측력이 있었다. 즉 분~시간 단위 크로스섹션 정보가 2018년에는 존재했다 [전문] — [MDPI](https://www.mdpi.com/1911-8074/12/1/31)

### Inferences
- 초 단위 lead-lag은 1~4분 패시브 체결과 맞지 않는다(지정가가 체결될 때쯤엔 정보가 이미 반영됨). 프로젝트 커밋 `8fdc2b6 research(xex): cross-exchange arbitrage latency study`가 이미 이 지연을 실측했으니 그 결과와 대조할 것.
- 쓸 만한 형태는 "BTC 1~15분 수익 → 저유동 알트 다음 수 분~1시간 수익" 같은 **소형 알트 지연 반응**이다(Kurihara-Matsumoto형). 하지만 비용 후 수치는 원문으로 확인해야 하고, 소형 알트는 스프레드가 넓다.

### Gaps
- Kurihara-Matsumoto의 수익률, 비용, 지연 길이(분), 표본 기간은 본문 미확인.
- 2024~2026 바이낸스·하이퍼리퀴드 무기한 간 분 단위 lead-lag 연구는 찾지 못했다.
- 신호 반감기(분)를 직접 보고한 원문이 없다.

---

## Q3. 저변동·IVOL·MAX 이상현상: 크로스섹션, 일/주 리밸런싱, 비용 반영

### Takeaway
**측정 빈도에 따라 부호가 갈린다.** 일봉 기반 연구는 "MAX 양(+) 프리미엄 / 저변동 무효"를 보고하고, 장중(15분·5분) 데이터 기반 연구는 "고분산·고MAX → 다음 주/다음 시간 수익 하락(저변동 프리미엄)"을 보고한다. 우리 M2(1일 전방 IC: 저변동 +, max_ret 역방향 +)는 장중 연구 쪽과 일치한다. 비용을 반영한 크로스섹션 저변동 결과는 거의 없다.

### Cited Findings
- **Lee & Wang (2025), "Variance Decomposition and Cryptocurrency Return Prediction", JFQA 60(4):1859–1890, DOI 10.1017/S002210902400022X** (오픈액세스) [전문] — [Cambridge PDF](https://cambridge.org/core/services/aop-cambridge-core/content/view/9995E58095453CB44A3BC3C9C111969F/S002210902400022Xa.pdf/variance-decomposition-and-cryptocurrency-return-prediction.pdf)
  - 100개 코인, **15분 미드호가**로 지난 1개월 실현분산 추정 → 매주 3분위 정렬 → 다음 주 초과수익. 그림 축 기준 표본 약 2015-12~2022-12.
  - 총분산 상위−하위(H−L): 동일가중 **주 −3.7%**(***), LTW 3팩터 알파 주 −2.4%(***). 가치가중 H−L 주 −3.0%(***), 알파 −2.7%(***).
  - 음의 예측력은 **양(+)의 점프 분산과 점프 제외 분산**에서 나온다(양의 점프분산 H−L 동일가중 주 −3.6%***). 소형·저가·저유동·리테일 비중 높음·긍정 심리 코인에서 더 강하다.
  - 일봉 변동성(LTW 방식)으로 바꾸면 **유의하지 않은 음수**가 된다. 장중 데이터로 분산을 정밀하게, 자주 갱신해야 효과가 보인다는 것이 저자 설명.
  - 최대 15분 수익률과 최대 일 수익률(MAX)도 통제변수로 검토.
  - 비용 차감 결과는 확인한 범위에서 없음.
- **Li, Urquhart, Wang & Zhang (2021), "MAX momentum in cryptocurrency markets", Int. Rev. Financial Analysis 77** — 최대 일수익률이 높은 코인이 이후 더 높은 수익(주식과 반대), MAX 프리미엄은 IVOL·왜도 프리미엄과 독립적이고 더 크다 [초록/스니펫] — [IDEAS](https://ideas.repec.org/a/eee/finana/v77y2021ics1057521921001630.html); [Reading 저장소](https://centaur.reading.ac.uk/99101/1/MAX%20Momentum.R1.pdf)
- Financial Innovation(2021) 논문: MAX와 IVOL 상관이 높고, MAX를 통제하면 IVOL 10분위 차이가 유의하지 않음 [초록/스니펫] — [Springer](https://link.springer.com/10.1186/s40854-021-00291-9)
- Emerald *Studies in Economics and Finance*(2025): **시간 단위·5분 수익률**에서 MAX 1표준편차 상승 → 다음 수익 −0.043%(복권 수요에 따른 과대평가) [초록/스니펫] — [IDEAS](https://ideas.repec.org/a/eme/sefpps/sef-07-2024-0461.html)
- **Liu, Tsyvinski & Wu (2022), "Common Risk Factors in Cryptocurrency", JF 77(2):1133–1177, DOI 10.1111/jofi.13119** — 25개 팩터 중 사이즈·모멘텀·거래량·변동성 4그룹. 최종 모형은 CMKT·CSMB·CMOM 3팩터이고 변동성은 들어가지 않는다. 발표 슬라이드 기준 변동성 계열(STDPRCVOL) 5−1분위 −0.023(1% 유의) [초록/스니펫] — [EconPapers](https://econpapers.repec.org/RePEc:bla:jfinan:v:77:y:2022:i:2:p:1133-1177); [BFI 슬라이드](https://bfi.uchicago.edu/wp-content/uploads/8_Yukun-Liu_presentation_final.pdf). Lee & Wang 본문도 "LTW는 변동성 정렬 포트폴리오의 다음 주 수익 차이가 유의하지 않은 음수"라고 확인 [전문]
- **Burggraf & Rudolf (2021), Finance Research Letters 40** — 저변동 전략이 크립토에서 작동하지 않고 오히려 음의 수익 [초록/스니펫] — [IDEAS](https://ideas.repec.org/a/eee/finlet/v40y2021ics154461232030667x.html). **위 Lee & Wang, Falkenstein과 반대 결론.**
- Leong 외(2023, J. Empirical Finance) 시드니대 요약: 저위험 이상현상을 쓰려면 투자금의 최소 50%를 차입해야 하고 잠재 손실 −84% [초록/스니펫] — [phys.org](https://phys.org/news/2023-11-crypto-high-doesnt-equal-reward.html)
- **Falkenstein (2025-02-05), "The Low-Vol Effect in Crypto"** (블로그, 동료심사 아님) [전문] — [Substack](https://efalken.substack.com/p/the-low-vol-effect-in-crypto)
  - Kraken 체결 데이터 2018~2024, 스테이블 제외, 6개월 이상 데이터. 지수가중 분산 5분위, **월 리밸런싱**.
  - 저변동 5분위가 고변동보다 연 **36%** 높음(산술). 1년 빼고 매년 우위. 저변동 산술 연 99% vs 복리 약 10%. 분위별 연 변동성 84%~190%. 비용 미반영. Robeco가 별도 논문 준비 중이라고 언급.

### Inferences
- 저변동 효과는 "롱 저변동"보다 **"숏 고변동·고MAX(복권형 소형 코인)"**에서 주로 나온다(Lee & Wang: 소형·리테일 코인에서 강함). 이건 우리 M2의 "숏다리 하루 +100% 스퀴즈 16건" 문제와 같은 위험이다. 숏 다리에 종목 상한과 스퀴즈 손절이 필수다.
- 일봉 신호를 15분 실현분산으로 바꾸면 신호 품질이 오른다(Lee & Wang). 우리 1분봉으로 바로 할 수 있는 개선이다.
- 원래 주 단위 효과(주 3~4%)라 반감기가 일~주 단위다. "수백 회/년" 거래 빈도와는 맞지만, 회전율을 줄여야 비용 후 남는다. 1~4분 지정가 체결은 리밸런싱 비용 절감 수단으로 맞는다.

### Gaps
- 크로스섹션 저변동/IVOL/MAX를 **무기한선물 + 펀딩 + 비용**으로 검증한 2024~2026 동료심사 논문은 찾지 못했다(우리 M2/xs_real이 사실상 1차 증거).
- Zhang & Li(2020, IVOL 양의 관계), Bianchi 외 크로스섹션 논문은 원문 미확인.
- Lee & Wang의 정확한 표본 종료일과 거래비용 민감도는 이번 추출에서 확인하지 못했다.

---

## Q4. 변동성 관리(vol-managed)·변동성 타깃 오버레이

### Takeaway
크립토 모멘텀에 Barroso–Santa-Clara식 변동성 스케일링을 적용하면 모멘텀 폭락을 줄이고 알파를 유지하지만 **꼬리위험은 유의하게 줄지 않는다**는 2025년 논문이 있다(초록만 확인). 주식 쪽 실시간 검증에서는 변동성 관리 효과가 엇갈린다.

### Cited Findings
- *Financial Markets and Portfolio Management*(2025), 크립토 모멘텀 변동성 관리: 대형·동일가중 모멘텀 포트폴리오에서 심한 폭락이 있고, **코인 1개만으로도 모멘텀 수익이 유의하지 않게** 바뀔 수 있다. 변동성 관리 후 크립토 시장·모멘텀 팩터 조정 알파가 유의하게 남지만 꼬리위험 변화는 유의하지 않다 [초록/스니펫] — [Springer](https://link.springer.com/article/10.1007/s11408-025-00474-9)
- Moreira-Muir 변동성관리의 주식 증거는 혼재: 103개 주식 포트폴리오에서 실시간 성과가 자주 나빠졌다는 비판이 있다(위 검색 요약 내 언급) [초록/스니펫] — [Springer](https://link.springer.com/article/10.1007/s11408-025-00474-9)
- Lee & Wang(2025): 코인 분산이 극단적으로 시변적이고(2017년 BTC 주간 분산 0.01~0.08) 단기 장중 추정이 일봉보다 정확하다 → 변동성 타깃의 분모도 장중 추정치로 써야 한다는 근거 [전문] — [Cambridge PDF](https://cambridge.org/core/services/aop-cambridge-core/content/view/9995E58095453CB44A3BC3C9C111969F/S002210902400022Xa.pdf/variance-decomposition-and-cryptocurrency-return-prediction.pdf)

### Inferences
- 우리 xs_real 북(저변동+펀딩)은 이미 변동성 타깃을 쓰는 방향이다. 문헌상 기대 효과는 "MDD·폭락 축소"이지 "꼬리 제거"가 아니다. 스퀴즈 같은 하루짜리 점프는 변동성 타깃으로 막지 못하므로 종목별 손절과 상한이 따로 필요하다.

### Gaps
- FMPM 2025 논문 저자명, 표본, 정확한 샤프·알파 수치는 본문 미확인(Springer 503).
- 크립토 크로스섹션 저변동 북에 변동성 타깃을 겹친 결과를 보고한 문헌은 찾지 못했다.

---

## 종합 표 (목표 적합성: 수백 회/년, 소액, 알파 수십 분~수 일, 1~4분 패시브 체결)

| 전략 | 대표 근거 | 표본 | 비용 후 성과 | 빈도·보유 | 2024~26 유효성 | 무료 재현 | 적합도 |
|---|---|---|---|---|---|---|---|
| 분 단위 공적분 페어(무기한) | Tadi-Kortchemski 2021 [전문] | BitMEX 2018-12~2019-09, 39주 | 월 13.9~17.3%, 샤프 6.6~7.9. **이익의 26~56%가 메이커 리베이트** | 주 단위 재선정, 분 단위 진입·청산 | 미검증. 리베이트 없는 바이낸스에선 크게 낮아질 것 | BitMEX 호가 필요(유료) | 중: 구조는 맞으나 수치 인용 불가 |
| 5분 거리/공적분 페어 | Fil-Kristoufek 2020 [스니펫] | 바이낸스 26코인(기간 미확인) | 5분 월 11.61%, 일봉 −0.07%(비용 가정 미확인) | 장중 | 미검증 | 바이낸스 1분봉으로 가능 | 중상: 바로 재현 대상 |
| 120분 크로스섹션 반전(ML) | Fischer 외 2019 [전문] | 40코인 2018-06~09(12주) | 왕복 30bp 후 연 29%, 샤프 2.55, 거래당 3.8bp, 11.9만 건 | 2시간 보유, 하루 12회전 | 미검증. 거래당 마진이 얇아 비용 민감 | 1분봉으로 가능 | 상: 빈도·반감기가 목표와 가장 맞음 |
| BTC→소형 알트 지연 | Kurihara-Matsumoto [스니펫] | 미확인 | 미확인 | 분 단위 | 미확인 | 1분봉/체결로 가능 | 중: 원문 확인 후 판단 |
| 장중분산 기반 저변동(숏 고분산) | Lee-Wang JFQA 2025 [전문] | 100코인 ~2015~2022, 15분 | 주 −3.7% H−L(비용 전), 알파 주 −2.4% | 주 리밸런싱 | 우리 M2 2024~ 검증구간 IC +0.104로 일치 | 1분봉으로 가능 | 상: 일~주 반감기, 체결비용 절감용으로 패시브 적합 |
| MAX(일봉, +) | Li 외 2021 [스니펫] | 미확인 | 미확인 | 주/월 | 우리 M2와 **부호 반대** | 가능 | 낮음(부호 충돌) |
| 변동성 관리 오버레이 | FMPM 2025 [스니펫] | 미확인 | 알파 유지, 꼬리위험 불변 | 일 단위 스케일 | 미확인 | 가능 | 보조 장치 |

---

## 전문을 읽어야 할 유료·미개봉 논문 목록
- Liu, Tsyvinski, Wu (2022) "Common Risk Factors in Cryptocurrency", *Journal of Finance* 77(2):1133–1177, DOI 10.1111/jofi.13119 (NBER w25882 무료본 403으로 못 염)
- Fil & Kristoufek (2020) "Pairs Trading in Cryptocurrency Markets", *IEEE Access* 8:172644–172651, DOI 10.1109/ACCESS.2020.3024619 (오픈액세스, 이번엔 초록만 확인)
- Li, Urquhart, Wang, Zhang (2021) "MAX momentum in cryptocurrency markets", *International Review of Financial Analysis* 77 (IDEAS 링크 위)
- Burggraf & Rudolf (2021) "Cryptocurrencies and the low volatility anomaly", *Finance Research Letters* 40
- Kurihara & Matsumoto, "Price Transmission from Bitcoin to Altcoins: High-Frequency Evidence and Implications for Trading Strategy", *Asia-Pacific Financial Markets*
- *Financial Markets and Portfolio Management* (2025) 크립토 모멘텀 변동성 관리, DOI 10.1007/s11408-025-00474-9
- Leong 외 (2023) 크립토 저위험 이상현상, *Journal of Empirical Finance*
- *Studies in Economics and Finance* (2025) 장중 MAX 효과, Emerald sef-07-2024-0461
- 미조사: Leung & Nguyen (2019) 공적분 크립토 포트폴리오, Jaeger 외 deep stat-arb 크립토 적용, Zhang & Li (2020) IVOL, Bianchi 외 크로스섹션
