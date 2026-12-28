# 크립토 파생 포지셔닝 신호(펀딩·베이시스·OI·롱숏·청산) 중빈도 전략 카탈로그 (2018–2026)

> 작성 2026-12-26. 열람 수준 표기: [전문]=본문/표까지 읽음, [초록]=초록·랜딩만, [2차]=2차 자료 경유, [미열람]=접속 실패.
> 도구 호출 ~16회 한도 안에서 조사. 숫자는 출처에 적힌 그대로이며, 이 프로젝트 코드로 재현한 값이 아니다.

## 1. 펀딩비는 수익률을 예측하는가 (크로스섹션 캐리, 극단 펀딩 역추세, 시간·일 단위)

### Takeaway
학술·실무 증거를 모으면 펀딩 "수준"은 다음 1시간~8시간 수익률을 **같은 방향(추세 지속)**으로 약하게 예측하고(IC 1~2%), 24시간 이상에서는 사라지거나 반전한다. z-score(극단 펀딩 역추세)는 대규모 바이낸스 표본에서 예측력이 없었다. 돈이 되는 부분은 "예측"이 아니라 "캐리(펀딩 수취)+베이시스 수렴"이며, 2024년 이후 비용을 넘기 시작했다는 보고와 2025년 캐리 성과가 꺾였다는 보고가 공존한다.

### Cited Findings
**Schmeling·Schrimpf·Todorov, "Crypto carry" (BIS WP 1087, 2023-04, 2025-10 개정; CEPR DP 20719)** [초록]
- BTC·ETH 선물-현물 차이(베이시스=크립토 캐리)는 평균 연 10% 이상, 최대 연 60%(BIS 요약)/40% 초과(CEPR 초록) — 버전 간 수치 다름, 원문 확인 필요 — [BIS](https://bis.org/publ/work1087.htm); [IDEAS CEPR](https://ideas.repec.org/p/cpr/ceprdp/20719.html)
- 금리차는 캐리 변동을 거의 설명 못 함. 변동은 편의수익(convenience yield)이 주도: 호황기 소액 레버리지 투자자의 추세 추종 + 차익거래 자본 부족 — [BIS](https://www.bis.org/publ/work1087.pdf)
- **높은 캐리는 이후 가격 폭락을 예측**하고, 캐리 상승은 폭락 보험(옵션) 가격 상승과 함께 움직인다. 크립토 선물은 현물 대비 "과잉 변동성" — [BIS](https://www.bis.org/publ/work1087.pdf)
- 회귀 계수·호라이즌·t값·전략 샤프는 랜딩 페이지에 없음(54쪽 PDF 본문 필요) — 위 동일

**He·Manela·Ross·von Wachter, "Fundamentals of Perpetual Futures" (arXiv 2212.06888, v5 2024-06 [전문], 최신 v7 2026-09)**
- 표본: 바이낸스 BTC·ETH·BNB·DOGE·ADA 시간봉, 2020-01~2024-03-11 (BTC 36,578시간) — [arXiv html v5](https://arxiv.org/html/2212.06888v5)
- 무기한-현물 괴리 |ρ| 연율 평균: BTC 0.57, ETH 0.63, BNB 0.88, DOGE 0.86, ADA 0.83 (평균 ρ는 0과 유의하게 다르지 않음) — 위 동일
- 괴리 기반 차익(현물 롱/선물 숏 및 반대) 샤프: 무수수료 BTC 3.53·ETH 4.83 / 바이낸스 최고 메이커 수수료 BTC 1.80(연 6.38%)·ETH 2.55(9.59%)·BNB 4.84·DOGE 3.58·ADA 2.68 — 위 동일
- 연도별(고수수료) BTC 샤프: 2020 2.26 / 2021 2.39 / 2022 0.70 / 2023 1.32 / 2024(3월까지) 11.52 — 위 동일
- **괴리는 연 약 11%씩 축소(표본 전체 44% 이상)**, 수익의 대부분은 가격 수렴(BTC 무수수료 13.70% 중 8.64%), 펀딩 기여 5.06%이며 펀딩 비중이 줄어드는 추세 — 위 동일
- 괴리는 과거 120일 수익률에 양(+)으로 반응(외삽적 레버리지 수요), 변동성은 유의하지 않음. 코인 간 괴리 상관 높음 — 위 동일
- 펀딩·괴리가 미래 **방향 수익률**을 예측하는지는 검정하지 않음. 본문 내 R²(서론 50% 이상 vs 표 0.07~0.33) 불일치 있음 — 위 동일
- 저널 게재 정보는 arXiv에 없음 — [arXiv abs](https://arxiv.org/abs/2212.06888)

**Inan, "Predictability of Funding Rates" (SSRN 5576424; IRFA 2026 게재로 2차 보도)** [2차 — SSRN 403]
- 바이낸스·바이빗 BTC/USDT 무기한 펀딩비, 2024-01-11~2025-03-17, 이중자기회귀(DAR) 모형이 무변화 모형보다 예측오차·방향정확도 모두 우위. 비용 고려 시에만 실익, 예측력은 시기별로 변하고 바이빗이 더 불안정 — [securities.io](https://www.securities.io/bitcoin-funding-rates-forecasting-trading-costs/); [SSRN 랜딩(검색결과)](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=5576424)
- 주의: 이 논문은 **펀딩비 자체**를 예측하는 것이지 가격 수익률 예측이 아님 — 위 동일

**OctopusTakopi "funding-rate-alpha" (GitHub, 실무 연구, 비동료심사)** [전문 README]
- 바이낸스 USDT 무기한 791계약(상폐 포함, 분석 671), 펀딩 2020-01~2026-06, 정산 243만 건(3개 거래소 610만), 일 00:00 UTC 결정, Spearman IC·Newey-West, 데실 롱숏, 비용 테이커 4bp/메이커 2bp 편도 — [GitHub](https://github.com/OctopusTakopi/funding-rate-alpha)
- 펀딩 수준 IC: **1h +1.89% (t 6.26)**, 8h +1.04%, 24h +0.23% (t 0.79). 첫 1시간 제외 시 2–4h ≈0, 8h +0.47%(t 1.60) → 예측력이 정산 직후 1시간에 몰림 — 위 동일
- **90일 z-score는 모든 호라이즌에서 예측력 0** (24h IC −0.0007, t −0.3) → "극단 펀딩 역추세" 단순 규칙에 반하는 증거 — 위 동일
- 레짐: 2020–23은 무효(24h는 유의한 음수 t≈−3.0), **2024–26은 전 호라이즌 유의**. 1h 데실 스프레드 전체 +3.66bp(왕복 8bp 미달) → 2024–26 +8.6bp(t 9.3), 2025–26 +11.4bp(t 8.8) — 위 동일
- 일 단위 펀딩 데실(캐리 포함): 순 +17.7bp/일, 샤프 2.40, 가격다리 MDD −74%. 연도별 순수익 2020~2026: +228%, +216%, +50%, +16%, −14%, +20%, −43% — 위 동일
- z-score 데실 3일 보유: 순 +8.9bp/일, 연 +32%, 샤프 1.42, MDD −40%; 일 리밸 샤프 1.55; **2020–21 제외 시 +3.7bp/일, 샤프 0.77(t 1.63)**; 손익분기 수수료 13~23bp — 위 동일
- 보유기간 1/3/5/7/10/14일 샤프 1.55/1.42/1.53/0.57/0.88/0.96 — 위 동일
- 용량 다리당 약 1,700만 달러(가장 작은 종목이 제약). 정산 직전 진입해 펀딩만 받는 "settlement capture"는 모든 임계값에서 정산당 −9.6~−23.7bp 손실 — 위 동일
- 한계: 대부분 표본 내, 수수료만 반영(스프레드·충격·청산 위험 미반영), 표 3과 본문 t값 불일치 — 위 동일
- 저자 결론: "펀딩은 예측이 아니라 베이시스의 측정이다" — 위 동일

**Presto Research, "Can Funding Rate Predict Price Change?" (2024-08-02, Jin H. Jung)** [전문]
- BTC 7일 펀딩 변화 vs 같은 기간 가격 변화 R² 12.5%(동시점), **다음 구간 예측 R²≈0** → 단일 자산 방향 예측 불가 — [Presto](https://www.prestolabs.io/research/can-funding-rate-predict-price-change)
- 바이낸스 상위 50 5분 데이터 크로스섹션 알파는 비용 전 성과가 좋지만 일 회전율이 극히 높아 그대로는 못 씀(수치는 이미지에만) — 위 동일

**기타**
- Borri·Liu·Tsyvinski·Wu "Cryptocurrency as an Investable Asset Class: Coming of Age" (arXiv 2510.14435, v4 2026-03) [초록]: 크로스섹션은 소수 팩터로 요약된다는 초록만 확인. 검색 스니펫은 "캐리 샤프가 2024년부터 4.06으로 떨어지고 2025년 음수"라고 인용했으나 **초록 페이지에서 확인 못 함** — [arXiv](https://arxiv.org/abs/2510.14435)
- "PERP3: Funding-anchored asset pricing for cryptocurrency perpetual futures" (ScienceDirect PII S1059056026010816, ISSN 1059-0560 = International Review of Economics & Finance 계열로 추정) [미열람 403] — [ScienceDirect](https://www.sciencedirect.com/science/article/pii/S1059056026010816)
- Christin 외 "The Crypto Carry Trade" (CMU PDF) [미열람 — 접속 타임아웃] — [CMU](https://www.andrew.cmu.edu/user/azj/files/CarryTrade.v1.0.pdf)

### Inferences
- 1~4분 패시브 체결과 맞는 건 **정산 직후 1시간 안의 펀딩 수준→지속 방향** 신호(1h 데실 스프레드 2024–26 +8.6bp)뿐인데, 이것은 메이커 2bp×왕복(4bp)을 넘지만 체결 실패·역선택이 붙으면 마진이 얇다. 시간당 수백 회 거래 전략의 단독 엔진으로는 약하고, 보조 피처나 체결 방향 틸트로 쓰는 게 현실적.
- 일 단위로는 캐리(펀딩 수취)가 수익의 핵심이므로, "펀딩=예측 신호"보다 "펀딩=보유 비용/수익" 항으로 백테스트에 넣는 것이 맞다. 이 프로젝트의 기존 "저변동+펀딩 시장중립 북"과 같은 해석.
- 2020–21 수익이 표본 성과의 대부분(2021 제외 시 샤프 0.77)이고 괴리 자체가 연 11%씩 축소 → 2025–26 저펀딩 레짐에서 캐리 기대값은 낮게 잡아야 한다.
- 극단 펀딩 z-score 역추세(대기 중 전략)는 가장 큰 공개 표본에서 근거가 없음 → 우선순위 하향 근거.

### Gaps
- Schmeling 외의 회귀 계수·호라이즌·샤프(54쪽 PDF 미열람). Christin 외 캐리 논문 본문 미열람. PERP3 저자·수치 미확인.
- 크로스섹션 펀딩 팩터의 학술(동료심사) 순비용 결과를 시간 단위로 보고한 논문은 찾지 못함 — 실무 GitHub 1건이 사실상 유일한 대규모 증거.
- Cao 외 "Anatomy of Cryptocurrency Perpetual Futures Returns"(SSRN 6365329, 로그베이시스 팩터)는 이번 조사에서 열지 못함.

## 2. OI·롱숏 비율·청산 데이터의 예측력과 청산 캐스케이드 역추세(분~시간)

### Takeaway
OI 변화의 단면 예측력은 대부분 단기 반전(가격 효과)의 재포장이고, 탑트레이더 롱숏 비율은 약한 양(+)의 IC(1.3%)를 보인다. 청산 캐스케이드는 매도 압력이 30분 안에 대부분 끝나는 짧은 사건이지만, "캐스케이드 직후 역추세"의 수익성을 정식 검정한 학술 연구는 찾지 못했다(2025-12 arXiv 논문도 "무기한 청산의 정식 연구가 없다"고 명시).

### Cited Findings
- OI 단변량 24h IC −0.022 (t −7.0)지만 대부분 단기 반전으로 설명됨; 탑트레이더 롱숏 비율 IC +0.013 (t 4.7), 데실 +4.2bp/일, 샤프 0.82 (바이낸스 상위 150, 2020~2026) — [GitHub funding-rate-alpha](https://github.com/OctopusTakopi/funding-rate-alpha)
- 크립토 페어 수익률은 일 단위 음의 자기상관(단기 반전), 원인은 유동성 공급 — [CERGE-EI WP 730](https://www.cerge-ei.cz/pdf/wp/Wp730.pdf) [검색 스니펫만]
- "무기한 거래소 청산에 대한 정식 연구는 저자가 아는 한 없다" (오토디레버리징 논문, 2025-12) — [arXiv 2512.01112](https://arxiv.org/pdf/2512.01112) [검색 스니펫만]
- Garcia Seuma, "Measuring the engine of a liquidation cascade" (arXiv 2608.03616, 2026-08) [초록]: 2022–2025 대형 캐스케이드 7건. 2025-10 사건에서 분기비 λ≈0.1–0.2(깊은 아임계 — 청산이 청산을 연쇄적으로 부르는 배수 효과는 작음), **onset 이후 강제매도의 88%가 30분 안에 체결**, 강제매도의 63%는 거래소 백스톱이 호가창 밖에서 흡수, 가격충격 급등, **OI 25–70% 청산**. 심각도는 충격 크기·유동성 철수가 결정. 반전/지속 결과는 초록에 없음 — [arXiv](https://arxiv.org/abs/2608.03616)
- BitMEX 비트코인 무기한: 일 강제청산/미결제 비율 3.51% (롱 1.89%, 숏 언급) — [arXiv 2102.04591](https://arxiv.org/pdf/2102.04591) [검색 스니펫만]
- K33(2024): BTC 무기한 OI 하루 −12.46% 감소 등 롱 스퀴즈 7건 이후 30일 평균 약 −10% (소표본 사건연구, 2차 인용) — [investinglive 경유 검색 스니펫](https://investinglive.com/education/crypto-open-interest-jumped-as-650m-of-shorts-were-squeezed-where-the-data-comes-from/)
- CryptoQuant "레버리지 플러시" = OI 일변화가 365일 평균보다 2σ 이상 하락한 날, 이후 중앙 수익률 추적(실무 규칙, 검정 아님) — [CryptoQuant 블로그](https://cryptoquant.com/blog/6b00240125900016f06619dd-Bitcoin-Funding-Rates-and-Open-Interest-How-to-Read-a-Leverage-Flush) [검색 스니펫만]
- Glassnode: 청산·펀딩은 강제 청산만 잡고 늦게 반응 → 가격과 OI 관계로 포지션 개설/청산을 추정하는 지표 제안 — [Glassnode](https://research.glassnode.com/leverage-position-openings-and-closures/) [검색 스니펫만]

**2025-10-10 사건 (실무·언론, 수치 출처별 상이)**
- CoinGlass 집계 하루 청산 191.6억 달러, 163만 명; CoinGlass 스스로 실제는 더 많다고 언급. 실제 손실은 표제의 5~15%라는 추정도 있음(근거 레버리지 데이터는 비공개) — [financefeeds](https://financefeeds.com/liquidation-cascades-what-the-numbers-measure/); [CoinTelegraph](https://cointelegraph.com/news/19b-crypto-market-crash-leverage-china-tariffs) [검색 스니펫만]
- 하이퍼리퀴드 100억 달러 이상 vs 바이낸스 약 24억 달러 처리(보도), 하이퍼리퀴드 2년 만의 첫 크로스마진 ADL, 부실채권 0(창업자 주장) — [The Defiant](https://thedefiant.io/the-ultimate-10-10-crash-autopsy); [CryptoSlate](https://cryptoslate.com/weekend-crypto-black-friday-liquidation-cascade-what-actually-happened/) [검색 스니펫만]
- 촉발: 트럼프 대중 100% 관세 발표 + (논쟁) USDe 매도로 바이낸스 통합증거금 오라클 취약점 노출 주장 vs Dragonfly "USDe는 Curve에서 0.3% 미만 이탈, 디페그 아님" 반박 — [The Defiant](https://thedefiant.io/the-ultimate-10-10-crash-autopsy); [FTI Consulting](https://www.fticonsulting.com/insights/articles/crypto-crash-october-2025-leverage-met-liquidity) [검색 스니펫만]

### Inferences
- 캐스케이드 강제매도가 30분 안에 88% 끝난다는 결과는, 역추세 진입이 "캐스케이드 종료 확인(청산 유량 급감) 후" 분 단위로 이뤄져야 함을 시사한다. 1~4분 패시브 체결은 이 창에 맞을 수 있지만, ADL·오라클 이상·거래소 정지 같은 꼬리위험이 같이 온다(10/10 사례).
- 공개 증거상 OI 신호는 단기 반전 팩터와 겹치므로, 이 프로젝트 M3에서 OI 팩터는 반드시 ret_1d/ret_1w 통제 후 잔차 IC로 평가해야 한다.
- 바이낸스 청산 WS가 이 네트워크에서 0건이라는 프로젝트 실측과 합치면, 청산 역추세 백테스트는 OKX 보조 수집분(2026-11-18~)으로만 가능하고 표본이 수개월이라 통계적 결론은 2027년 이후.

### Gaps
- 청산 캐스케이드 직후 1~24h 반대 포지션의 순비용 성과를 정식 검정한 논문·리포트는 못 찾음(Kaiko·Amberdata·Coinglass 리서치 페이지는 이번에 열지 못함).
- 2608.03616 본문의 사건별 가격 경로(반등 여부)는 미확인 — 전문 확인 필요.
- 롱숏 계정비율(글로벌) vs 탑트레이더 비율의 차이에 대한 학술 결과 없음.

## 3. 무기한 프리미엄/베이시스 평균회귀의 시간 단위 거래

### Takeaway
무기한-현물 괴리는 크고(연율 |ρ| 57~88%) 수렴하며, 이를 이용한 시장중립 차익은 바이낸스 최고 수수료 등급에서도 샤프 1.8~4.8을 보였다(2020–2024.3). 다만 괴리는 매년 약 11% 축소되고 있고, 펀딩 정산 직전 진입으로 펀딩만 챙기는 방식은 순손실이다.

### Cited Findings
- 괴리 수렴 차익 성과·연도별 샤프·축소 추세 — 1절 He 외 항목 참고 — [arXiv html v5](https://arxiv.org/html/2212.06888v5)
- 정산 포착(settlement capture) 순손실 정산당 −9.6~−23.7bp — [GitHub funding-rate-alpha](https://github.com/OctopusTakopi/funding-rate-alpha)
- 높은 베이시스(캐리)는 이후 폭락 예측 → 베이시스 평균회귀는 방향 측면에서도 일관(높은 프리미엄 → 하락 위험) — [BIS](https://bis.org/publ/work1087.htm)
- 크로스 거래소 펀딩 분산 IC −0.012(t −4.6)이나 펀딩 수준 제거 시 −0.004(t −1.5); OI 가중 글로벌 지수는 지배 거래소 펀딩과 상관 0.975 → 거래소 간 펀딩 차이 신호는 독립 정보가 거의 없음 — [GitHub](https://github.com/OctopusTakopi/funding-rate-alpha)

### Inferences
- 시간 단위 프리미엄 평균회귀는 "현물 롱+무기한 숏" 양다리 체결이 필요해 1~4분 패시브 체결 시 다리 간 체결 시차 위험이 생긴다. 한 다리만 메이커로, 다른 다리는 즉시 헤지하는 구조가 현실적.
- 이 프로젝트 M0(펀딩 캐리 v1, CAGR +5.8%, 2025–26 −1.2%)와 He 외의 축소 추세가 같은 방향을 가리킨다.

### Gaps
- 시간봉 프리미엄 z-score 진입/청산 규칙의 순비용 성과(He 외 외)는 못 찾음. 2024-03 이후 구간 학술 결과 없음(v7 2026-09 본문 미확인).

## 4. 무료·재현 가능한 데이터

### Takeaway
바이낸스(공개 아카이브 data.binance.vision의 funding·metrics, REST)와 하이퍼리퀴드 info API로 펀딩·프리미엄·OI·마크/오라클 가격을 무료로 받을 수 있다. 청산 과거 데이터는 사실상 무료 공개 소스가 없다.

### Cited Findings
- 하이퍼리퀴드 `POST https://api.hyperliquid.xyz/info`: `fundingHistory`(코인별 과거 펀딩+프리미엄, startTime 필수), `predictedFundings`(거래소별 예상 펀딩·다음 정산시각), `metaAndAssetCtxs`(openInterest·markPx·oraclePx·premium·funding·midPx·impactPxs 현재값), `perpsAtOpenInterestCap`. 과거 조회 최대 기간은 문서에 명시 없음 — [Hyperliquid docs](https://hyperliquid.gitbook.io/hyperliquid-docs/for-developers/api/info-endpoint/perpetuals)
- 대규모 무료 재현 사례: 바이낸스 펀딩 아카이브 2020-01~2026-06, 상폐 포함 791계약 — [GitHub funding-rate-alpha](https://github.com/OctopusTakopi/funding-rate-alpha)
- He 외는 바이낸스(가격·펀딩·수수료) + Kaiko(호가, 약 1개월)·Glassnode(거래소 간 펀딩) 유료 보조 사용 — [arXiv html v5](https://arxiv.org/html/2212.06888v5)
- 10/10 사건의 실제 손실·ADL 이전액·보험기금 지급은 공개 대시보드에 없음 — [financefeeds](https://financefeeds.com/liquidation-cascades-what-the-numbers-measure/) [검색 스니펫만]
- 2608.03616은 "완전 투명한 거래소"의 온체인 체결 로그를 사용(하이퍼리퀴드로 추정되나 초록에 명시 안 됨) — [arXiv](https://arxiv.org/abs/2608.03616)

### Inferences
- 하이퍼리퀴드는 온체인이라 청산·ADL 체결을 사후 복원할 수 있는 거의 유일한 무료 경로일 가능성이 있다(미검증).
- 바이낸스 OI·롱숏 과거는 프로젝트 실측대로 아카이브 `metrics`(5분, 2021~)에 있으므로 위 GitHub 연구와 같은 조건으로 재현 가능.

### Gaps
- 하이퍼리퀴드 fundingHistory의 과거 시작일·페이지 한도, 청산 과거 조회 방법 미확인. Bybit/OKX 과거 OI·롱숏 무료 범위 미조사.

## 5. 도서관에서 전문을 읽을 논문 목록 (유료·미열람)

### Takeaway
아래는 이번에 본문을 열지 못했거나 저널판이 유료인 핵심 문헌이다. DOI는 확인된 것만 적었다.

### Cited Findings
- Inan, E. (2026). "Predictability of funding rates." *International Review of Financial Analysis* 119, 105464. DOI 10.1016/j.irfa.2026.105464 (2차 자료 표기, SSRN 5576424) — [securities.io](https://www.securities.io/bitcoin-funding-rates-forecasting-trading-costs/)
- Schmeling, M., Schrimpf, A., Todorov, K. "Crypto carry." BIS WP 1087 (2023, rev. 2025-10) / CEPR DP 20719 — 무료 PDF 있음(54쪽), 저널판 미확인 — [BIS](https://www.bis.org/publ/work1087.pdf); [IDEAS](https://ideas.repec.org/p/cpr/ceprdp/20719.html)
- He, S., Manela, A., Ross, O., von Wachter, V. "Fundamentals of Perpetual Futures." arXiv 2212.06888 (v7 2026-09) — 저널판 미확인 — [arXiv](https://arxiv.org/abs/2212.06888)
- "PERP3: Funding-anchored asset pricing for cryptocurrency perpetual futures" — ScienceDirect PII S1059056026010816(저자·DOI 미확인) — [ScienceDirect](https://www.sciencedirect.com/science/article/pii/S1059056026010816)
- Christin, N. 외 "The Crypto Carry Trade" — 작업 논문 PDF(접속 실패) — [CMU](https://www.andrew.cmu.edu/user/azj/files/CarryTrade.v1.0.pdf)
- Garcia Seuma, R. (2026). arXiv 2608.03616 — 무료, 본문의 사건별 가격 경로 확인용 — [arXiv](https://arxiv.org/abs/2608.03616)
- Borri, Liu, Tsyvinski, Wu (2025/26). arXiv 2510.14435 — 캐리 샤프 시기별 수치 확인용 — [arXiv](https://arxiv.org/abs/2510.14435)

### Inferences
- 우선순위: ① Schmeling 외 PDF(무료, 폭락 예측 회귀) ② Inan IRFA(펀딩 예측의 비용 후 가치) ③ PERP3(크로스섹션 펀딩 팩터의 유일한 저널 후보).

### Gaps
- Liu·Tsyvinski·Wu(JF 2022), Cao 외(SSRN 6365329), Haghani·White(2026)는 이번 범위 내에서 열지 못함. Journal of Futures Markets·Finance Research Letters의 청산/OI 논문 검색은 호출 한도로 미실시.
