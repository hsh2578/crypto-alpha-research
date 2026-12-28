# 크립토 장중·달력 계절성과 펀딩 정산 시각 효과 (2018–2026)

> 작성 2026-12-26. 직접 연 자료만 인용. 표기: [전문]=본문을 읽음, [초록]=초록·요약 페이지만, [2차]=검색 요약·언론 보도(원문 미확인).
> 결론 먼저: **수익률 방향의 시간대 효과는 학술적으로 "있다가 사라진다"는 쪽이 우세하고, 비용 차감 후 살아남는다는 근거는 약하다.** 반면 **변동성·거래량·스프레드의 시간대 패턴(정각, 00/08/16 UTC 펀딩 시각, 주말)은 강하고 지속적이며 오히려 강해졌다** — 이는 알파 신호라기보다 패시브 체결(1~4분 대기)의 역선택·체결확률을 조절하는 실행 변수로 쓰는 편이 맞다.

## 1. 장중 계절성을 다룬 논문과 정확한 수치, 비용 차감 성과

### Takeaway
변동성·거래량·유동성의 시간/요일/분 단위 주기성은 BTC·ETH 모두 강하게 확인된다(Hansen·Kim·Kimbrough 2021). 수익률 쪽 시간대 이상현상은 Baur 외(2019)가 "지속되지 않는다"고 결론냈고, 최근(2016–2025) 세션 반전 규칙도 2bp 비용이면 BTC 초과성과가 사실상 0이다. 실무 블로그(Quantpedia 21–23시 UTC 롱)는 연 40%를 보고하나 비용 미반영·2022–23 낙폭·표본 2023-06 종료.

### Cited Findings
- **Hansen, Kim, Kimbrough, "Periodicity in Cryptocurrency Volatility and Liquidity" (arXiv 2109.12142, 2021-11)** [전문]: BTC·ETH, Binance·Coinbase Pro·Uniswap V2, 세부 표본 2020-10-01~2021-06-01(확장 2019-01~2021-06). — [arXiv/ar5iv](https://ar5iv.labs.arxiv.org/html/2109.12142)
  - 변동성은 16 UTC 부근 최고, 05 UTC 부근 최저. 주말(특히 토요일) 변동성·거래량 낮음.
  - **0h·16h에 거래량·변동성 급등, 8h는 덜 뚜렷** — 저자들이 Binance 펀딩 시각(00/08/16 UTC)과 연결. BitMEX(04/12/20), FTX(매시) 펀딩도 언급.
  - **분 단위: 매 정각 첫 1분에 가장 큰 변동성 폭발, 15·30·45분에 중간, 5분마다 작은 폭발.** 4시간마다(00h~20h, 08h 제외) 가장 뚜렷. 초 단위로는 정각 거래량 급등 후 수 분에 걸쳐 감쇠. **패턴이 시간이 갈수록 강해짐.**
  - Binance 비유동성은 동아시아 밤 시간에 약 30% 높음, Coinbase Pro 비유동성은 10 UTC에 최고(평균의 약 80%~150% 범위).
  - 주기성 반영 GARCH: BTC 로그우도 표본 내 +19, 표본 외 +34 개선. (수익률 예측·전략 성과는 다루지 않음.)
- **Baur, Cahill, Godfrey, Liu, "Bitcoin time-of-day, day-of-week and month-of-year effects in returns and trading volume", Finance Research Letters 31 (2019) 78–92, DOI 10.1016/j.frl.2019.04.023** [초록]: 7개 거래소 1,500만+ 관측. **시간대별 수익률 이상현상은 존재하지만 시간이 지나며 지속되지 않음**; 거래 활동은 현지 저녁·주말에 일관되게 낮음. — [EconPapers](https://econpapers.repec.org/RePEc:eee:finlet:v:31:y:2019:i:c:p:78-92)
- **Wu & Pinsky (2026), Journal of Risk and Financial Management 19(9) 692** [전문 일부, 앞 10만 자]: Kraken 시간봉 BTC/ETH 2016-01~2025-12. BTC 주간(08–20 UTC)·야간(20–08 UTC) 반전 대비 각각 27.71bp·23.89bp/세션(Holm 조정 p 0.002·0.003). ETH 야간 무조건 평균 +24.15bp(2021–25 하위구간에선 유의하지 않음). **비용 반영 시 BTC 일평균 초과 로그수익 4.24bp(0bp) → 0.14bp(2bp); 손익분기 비용 BTC 약 2.1bp, ETH 약 5.6bp(스프레드·슬리피지·펀딩 제외).** Hansen SPA p 0.899–0.996(BTC) → 데이터 스누핑 영가설 기각 못 함. 저자 스스로 "구현 가능한 초과이익 기회가 아니다"라고 결론. — [MDPI](https://www.mdpi.com/1911-8074/19/9/692)
- **Quantpedia "The Seasonality of Bitcoin" (2023-09, 자체 연구)** [전문]: Gemini 시간봉 2015-10~2023-06, 21:00 매수·23:00 매도(UTC). 연 40.64%, Calmar 1.79, MDD −22.7%(BTC는 −70% 이상). 최고 시간 22·23시, 최악(2015–22) 03·04시. 금요일 가장 강함. 고변동 필터 연 37.26%·MDD −18.87%. **거래비용 미명시, 2022–2023 낙폭 언급, 2024 이후 미검증.** 원 연구는 Padyšák & Vojtko. — [Quantpedia](https://quantpedia.com/the-seasonality-of-bitcoin/)
- **Shen, Urquhart & Wang, "Bitcoin intraday time series momentum", Financial Review 57(2), 2022** [2차]: 거래량을 시장시간 대리변수로 써서 "첫 30분"이 "마지막 30분"을 예측, 유동성 공급에서 기인, 하락장에서 경제적 가치. 본문은 열지 못함(Reading 저장소 접근 차단). — [Birmingham 저장소](https://research.birmingham.ac.uk/en/publications/bitcoin-intraday-time-series-momentum/)
- Eross, McGroarty, Urquhart, Wolfe (2019) RIBAF 49, Bitstamp 5분봉 장중 정형화된 사실 — 검색 요약만 확인 [2차]. — [Southampton](https://eprints.soton.ac.uk/429352/)(403로 열지 못함)

### Inferences
- 정각·15분 단위 변동성 폭발은 1~4분 대기 패시브 체결에 직접 영향: 정각 직후 지정가는 체결은 잘 되지만 역선택(체결 직후 불리하게 움직임) 위험이 클 가능성. 정각 직전에 호가를 걸지/뺄지를 RL 체결 정책의 상태 변수(분-of-hour, 펀딩까지 남은 시간)로 넣는 것이 가장 직접적인 활용.
- 수익률 방향 시간대 규칙은 BTC 기준 손익분기 비용이 2bp 수준이라 테이커(4.5–5bp)로는 불가, 메이커(1.5–2bp)로도 경계선. 하루 1~2회 거래 규칙은 "자주 거래하는 중빈도" 요구와도 맞지 않음.

### Gaps
- 알트코인(SOL 포함) 장중 수익률 계절성의 학술 근거는 찾지 못함 — 이 저장소의 1분봉(416종목)으로 직접 검증 필요.
- Shen 외(2022)의 정확한 계수·전략 수익·비용 수치 미확인(본문 접근 실패).

## 2. 펀딩 정산 전후 가격 압력·베이시스 수렴, Hyperliquid 시간별 패턴

### Takeaway
정산 시각에 **거래량·변동성·스프레드가 커진다는 근거는 여러 개**(Hansen 외 2021, Ruan·Streltsov 워킹페이퍼). 그러나 **정산 전후 가격 방향 압력을 bp 단위로 측정해 비용 후 전략으로 만든 논문은 찾지 못했다.** 극단 펀딩 상태 조건부 사후 수익률 연구(Binance BTC 2019–2026)는 15분~8시간에서는 대부분 유의하지 않고 24시간에서만 극단 음수 펀딩 후 +0.506% — 즉 "수십 분~수 시간" 지평의 정산 알파 근거는 약함. Hyperliquid 정각 패턴 연구는 없음.

### Cited Findings
- **Memon, Anklesaria-Dalal, Mishra (2026), "Extreme Perpetual Futures Funding and Subsequent Bitcoin Returns: Intraday Evidence from Binance", Advanced International Journal of Multidisciplinary Research 4(4), DOI 10.62127/aijmr.2026.v04i04.1493** [전문, PDF 텍스트 추출]: Binance BTCUSDT 펀딩 2019-09-10~2026-08-10, 현물 15분봉. 정렬된 정산 이벤트 7,555개, 극단 음수 867·극단 양수 649(직전 180일 분포 하·상위 10%). — [PDF](https://www.aijmr.com/papers/2026/4/1493.pdf), [요약 페이지](https://scholarbro.com/p/241808-extreme-perpetual-futures-funding-and-subsequent-bitcoin-returns-intr)
  - 극단 음수 펀딩 후 평균 현물 수익률: 15분 −0.014%, 1시간 +0.019%, 4시간 +0.054%, 8시간 +0.133%(Wilcoxon p 0.036, FDR 후 비유의), **24시간 +0.506%(중앙값 +0.219%, 양수 비율 55.13%, t p<0.001, FDR 후 유의)**. HAC 회귀에서 중간 상태 대비 +0.491%p(직전 4시간 수익률 통제).
  - 극단 양수 펀딩 후: **15분 +0.040%(t p 0.016, FDR 후 t 비유의·Wilcoxon 유의)**, 1시간 +0.043%, 4시간 −0.052%, 8시간 ≈0, 24시간 +0.094% — 장기 반전·지속 모두 없음.
  - 저자 명시: 거래비용·진입시점·레버리지·청산·슬리피지 미모형 → **수익 전략을 입증하지 않음**. 단일 종목·단일 거래소. 학술지 수준이 높지 않은(덜 알려진) 저널임에 유의.
- **Ruan & Streltsov, "Perpetual Futures Contracts and Cryptocurrency Market Quality" (Cornell 워킹페이퍼, 2024-11 판)** [초록·요약]: 2017–2023 호가 데이터. 무기한선물이 현물 거래량은 늘리되 호가 스프레드를 넓힘; **정보거래가 펀딩 정산 시각과 펀딩 크기가 클 때 집중**; 8시간 펀딩 주기 안에서 거래량·스프레드가 U자형(정산 부근 스프레드 확대). 구체 bp 크기는 본문 PDF 링크가 404라 미확인. — [AFA 초록](https://afajof.org/management/viewp.php?n=169764), [Cornell 요약](https://business.cornell.edu/centers/2025/02/18/perpetual-futures-contracts-and-cryptocurrency/)
- **He, Manela, Ross, von Wachter, "Fundamentals of Perpetual Futures" (arXiv 2212.06888 v5, 2024-06)** [전문]: Binance 시간봉 BTC·ETH·BNB·DOGE·ADA, ~2024-03. 펀딩 = 직전 8시간 선물-현물 괴리의 시간가중 평균(정산에 가까운 관측일수록 가중↑, 5초 샘플). 차익 전략 수익은 대부분 **가격 수렴**에서 나오고 펀딩 몫은 줄어드는 추세(BTC 전체 14.32% = 수렴 10.16% + 펀딩 4.16%, 2022년 펀딩 몫 0.19%, 비용 전). 정산 시각 전후 가격 드리프트 분석은 이번에 읽은 v5 본문에서 **찾지 못함**(검색 요약에 나온 "펀딩 포착 1회 평균 1.5bp, 양수 펀딩 시 현물-무기한 수익률 하락" 문장은 이 버전에서 확인 불가 → 인용 보류). — [arXiv](https://arxiv.org/html/2212.06888v5)
- **Hyperliquid 펀딩 구조** [2차, 공식 문서 직접 미확인]: 매 정각 정산, 프리미엄을 5초마다 샘플해 1시간 평균, 상한 4%/시간, 기준 금리 0.00125%/시간(가이드별 8분할 표기 상충). 과거 펀딩 API는 최대 500건(약 20일). — [Hyperliquid docs](https://hyperliquid.gitbook.io/hyperliquid-docs/trading/funding), [Dwellir 가이드](https://www.dwellir.com/guides/hyperliquid-funding-rates)
- Kaiko(2021 보도): Binance·FTX BTC 무기한 거래량이 16:00 UTC 부근에 급증 [2차]. — [CoinDesk 2021](https://www.coindesk.com:443/markets/2021/08/10/changing-crypto-trading-patterns-reveal-the-markets-power-shift-to-the-west/)

### Inferences
- 펀딩이 정산 직전 가중이 큰 시간가중 평균이므로, 정산 직전 몇 분 동안 프리미엄을 밀어 펀딩을 조작할 유인은 제한적(Binance·Hyperliquid 모두 평균 구조). "정산 직전 청산 → 직후 재진입" 흐름이 있다면 0h·16h 거래량 급등으로 나타나며, Hansen 외 결과와 정합. 방향성 크기는 미측정.
- 이 저장소는 Binance 1분봉·펀딩 전체를 보유하므로 **정산 ±60분 1분 단위 이벤트 스터디(펀딩 부호·크기 분위별, 종목별)**를 직접 돌리는 것이 문헌보다 빠르다. 비교 기준: 왕복 메이커 3–4bp. 위 논문의 15분 +4bp(극단 양수) 같은 크기는 메이커 왕복 비용과 비슷한 수준이라 순이익은 불확실.
- 스프레드가 정산 부근 확대된다면 패시브 주문은 그 시각에 체결 시 스프레드를 더 많이 먹을 수 있지만 역선택도 큼 → 실행 측면 변수.

### Gaps
- 정산 전후 수십 분 단위 가격 압력(bp)과 비용 후 수익을 보고한 학술 연구 미발견.
- Hyperliquid 정각 펀딩 전후 가격·프리미엄 패턴 연구 미발견(직접 수집 필요; API 20일 한도).
- 알트코인 펀딩 정산 효과(유동성 낮은 종목에서 더 클 가능성) 근거 없음.

## 3. 주말·월요일 효과, 미국 증시 개장(13:30 UTC), ETF 자금 흐름 시각(2024+)

### Takeaway
요일 효과 근거는 2019년 전후 논문들 사이에서 엇갈리고(Aharon·Qadan: 존재, Caporale·Plastun: BTC 월요일 수익 높음, Baur 외: 지속 안 됨, Kinateder·Papavassiliou: 수익 효과 없고 주말 위험만 낮음). 2024년 ETF 이후 확실한 변화는 **유동성 구조**: 미국 시간대 거래 비중 상승(2024년 1–4월 46%, 2025년 55%+), 주말 거래 비중 13% 수준, ETF 출범 뒤 미국 마감(19–20 UTC)이 최대 거래 시간. 13:30 UTC 개장 효과·ETF 흐름 시각 효과를 체계적으로 검정한 연구는 찾지 못함.

### Cited Findings
- **Aharon & Qadan, "Bitcoin and the day-of-the-week effect", Finance Research Letters 31 (2019), DOI 10.1016/j.frl.2018.12.004** [초록]: 2010–2017 일별, OLS·GARCH로 수익률과 변동성 모두에서 요일 효과의 "초기 증거". — [IDEAS/RePEc](https://ideas.repec.org/a/eee/finlet/v31y2019ics1544612317307894.html)
- **Caporale & Plastun, "The day of the week effect in the cryptocurrency market", Finance Research Letters 31 (2019) 258–269** [2차]: BTC만 월요일 수익이 높고 LTC·XRP·DASH엔 효과 없음. DOI 미확인. — [Brunel 전문 색인](https://bura.brunel.ac.uk/bitstream/2438/17208/3/FullText.pdf)(직접 열지 않음)
- **Kinateder & Papavassiliou (2021), "Calendar effects in Bitcoin returns and volatility"** [2차]: 고전적 요일 수익 효과 없음, 주말 위험 유의하게 낮음, 주초 변동성 높음. — [UCD 저장소](https://researchrepository.ucd.ie/server/api/core/bitstreams/3fe12e0f-f1c4-4226-937e-b7fc034dfcd9/content)
- **Kaiko 데이터(보도 경유)** [2차]: 미국 시장시간 BTC 거래 비중 2024년 1–4월 누적 46%(사상 최고, Bloomberg 2024-05-21); 2025년 BTC-USD 거래의 55% 이상이 미국 시간(2020년 39%); ETF 출범 후 미국 마감 19:00–20:00 UTC가 최대 거래 시간, 목요일 비중 최대; 주말 거래 비중 2018년 24% → 2024년 13%(바닥 12.8%, 이후 13.3%); 2025-07 노트: 아시아·유럽 시간 USD 시장 유동성 공백. — [Bloomberg](https://www.bloomberg.com/news/articles/2024-05-21/share-of-bitcoin-volume-during-us-market-hours-surges-to-record), [The Block](https://www.theblock.co/news/markets/2024-02-27-bitcoin-weekend-trading-279353), [CryptoSlate](https://cryptoslate.com/how-institutions-made-bitcoin-a-weekday-market-so-retail-takes-on-all-the-weekend-risk/)
- 2025-12 보도: "미국 세션 동안 BTC 약세가 지속, 미국이 최대 매도자·아시아가 매수자"라는 애널리스트 차트 코멘트 — 체계적 분석 아님 [2차]. — [Cointelegraph](https://cointelegraph.com/news/bitcoin-etfs-lose-825m-in-five-days-us-biggest-seller-of-btc)
- 주말 저유동성 → ETF 월요일 갭 메커니즘(설명 기사) [2차]. — [CryptoSlate](https://cryptoslate.com/how-thin-weekend-liquidity-turns-minor-geopolitical-news-into-massive-monday-price-gaps-for-etf-holders/)

### Inferences
- 2024 이후 "미국 시간 약세 / 아시아 시간 강세" 류 주장은 시장 내러티브로 반복되지만 검정된 수치가 없음. 실제 검증하면 Wu·Pinsky처럼 비용 2bp에서 사라질 가능성이 큼.
- 주말은 거래 비중 13%로 얇아 패시브 체결 확률↓·충격비용↑. 주말엔 거래를 줄이거나 호가 대기 시간을 늘리는 실행 규칙이 수익 신호보다 근거가 탄탄.

### Gaps
- 13:30 UTC(미국 개장)·20:00 UTC(마감) 전후 분 단위 수익률 이벤트 스터디, ETF 일별 순유입과 다음 날 시간대 수익률 연결 연구 — 찾지 못함.
- Kaiko 원문 리포트는 직접 열지 못함(보도 경유 수치).

## 4. 비용(메이커 1.5–2bp, 테이커 4.5–5bp) 후 견고성과 최근 감쇠

### Takeaway
직접 비용을 반영한 몇 안 되는 연구(Wu·Pinsky 2026)는 BTC 세션 규칙 손익분기 2.1bp, ETH 5.6bp. Quantpedia 규칙은 비용 미반영에 2022–23 부진. 수익률 계절성은 "발견→감쇠" 패턴(Baur 외 2019), 반면 변동성·유동성 주기는 강화(Hansen 외 2021). 테이커 실행으로는 문헌상 어떤 시간대 수익 규칙도 살아남는다는 근거가 없음.

### Cited Findings
- 2bp 비용에서 BTC 초과 일수익 4.24bp → 0.14bp, SPA로 스누핑 기각 실패. — [MDPI](https://www.mdpi.com/1911-8074/19/9/692)
- 시간대 수익률 이상현상은 지속되지 않음. — [EconPapers](https://econpapers.repec.org/RePEc:eee:finlet:v:31:y:2019:i:c:p:78-92)
- 분 단위 주기성은 시간이 갈수록 강해짐. — [ar5iv](https://ar5iv.labs.arxiv.org/html/2109.12142)
- Quantpedia 21–23시 규칙 비용 미명시, 2022–23 낙폭. — [Quantpedia](https://quantpedia.com/the-seasonality-of-bitcoin/)
- 차익 수익에서 펀딩 몫 감소(2022 BTC 0.19%). — [arXiv](https://arxiv.org/html/2212.06888v5)
- 극단 펀딩 연구는 비용 미모형. — [AIJMR PDF](https://www.aijmr.com/papers/2026/4/1493.pdf)

### Inferences
- 목표(수십 분~수 시간 알파, 자주 거래, 패시브 1~4분)에 계절성을 "단독 알파"로 쓰는 근거는 문헌상 약함. 가장 그럴듯한 쓰임새: ① 크로스섹션/기타 신호의 실행 타이밍 필터(정각·펀딩 시각 회피 또는 활용), ② RL 체결 정책 상태 변수(분-of-hour, 펀딩까지 남은 분, 요일, 세션), ③ 극단 펀딩을 조건 변수로(24시간 지평).
- 자체 검증 시 필수: 2024–2026 표본 외, 종목별(SOL·알트), 메이커 체결 확률 반영(정각 변동성 폭발 시 체결은 역선택 편향).

### Gaps
- 메이커 체결 가정(체결 확률·역선택)까지 반영한 시간대 전략 연구는 찾지 못함.

## 5. 대학 도서관에서 전문을 읽을 유료 논문 목록

### Takeaway
아래는 이번에 초록만 보거나 본문 접근에 실패한 논문. DOI는 확인된 것만 적고, 미확인은 표시.

### Cited Findings
- Baur, D.G., Cahill, D., Godfrey, K., Liu, Z.F. (2019). Bitcoin time-of-day, day-of-week and month-of-year effects in returns and trading volume. *Finance Research Letters* 31, 78–92. DOI 10.1016/j.frl.2019.04.023 (확인). — [EconPapers](https://econpapers.repec.org/RePEc:eee:finlet:v:31:y:2019:i:c:p:78-92)
- Aharon, D.Y., Qadan, M. (2019). Bitcoin and the day-of-the-week effect. *Finance Research Letters* 31. DOI 10.1016/j.frl.2018.12.004 (확인). — [IDEAS](https://ideas.repec.org/a/eee/finlet/v31y2019ics1544612317307894.html)
- Caporale, G.M., Plastun, A. (2019). The day of the week effect in the cryptocurrency market. *Finance Research Letters* 31, 258–269. DOI 미확인. — [Brunel](https://bura.brunel.ac.uk/bitstream/2438/17208/3/FullText.pdf)(무료 사전판 있음)
- Eross, A., McGroarty, F., Urquhart, A., Wolfe, S. (2019). The intraday dynamics of bitcoin. *Research in International Business and Finance* 49. DOI 미확인. — [Southampton](https://eprints.soton.ac.uk/429352/)
- Shen, D., Urquhart, A., Wang, P. (2022). Bitcoin intraday time series momentum. *Financial Review* 57(2). DOI 미확인. — [Birmingham](https://research.birmingham.ac.uk/en/publications/bitcoin-intraday-time-series-momentum/)
- Kinateder, H., Papavassiliou, V.G. (2021). Calendar effects in Bitcoin returns and volatility. (저널·DOI 미확인) — [UCD](https://researchrepository.ucd.ie/server/api/core/bitstreams/3fe12e0f-f1c4-4226-937e-b7fc034dfcd9/content)
- Ruan, Q., Streltsov, A. Perpetual Futures Contracts and Cryptocurrency Market Quality (워킹페이퍼, 무료 사전판이 저자 홈페이지에 있었으나 현재 링크 404). — [AFA](https://afajof.org/management/viewp.php?n=169764)
- (무료·이미 전문 확인) Hansen, Kim, Kimbrough (2021) arXiv 2109.12142; He, Manela, Ross, von Wachter arXiv 2212.06888; Wu & Pinsky (2026) JRFM 19(9) 692(오픈액세스); Memon 외 (2026) AIJMR DOI 10.62127/aijmr.2026.v04i04.1493.

### Inferences
- 우선순위: Shen 외(2022, 장중 모멘텀 — 중빈도와 가장 가까움) > Ruan·Streltsov(정산 시각 스프레드 크기) > Eross 외(2019) > 요일 효과 3편(이미 감쇠 결론 다수라 낮음).

### Gaps
- Caporale·Plastun, Eross 외, Shen 외의 DOI는 이번에 확인하지 못함(도서관 검색 시 제목으로 조회).
