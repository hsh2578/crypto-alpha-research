# 오픈소스·실무자 근거: 무기한선물 중빈도(1시간~1일) 크립토 전략 (2020–2026)

> 작성 2026-12-26. 직접 열어본 출처만 인용한다. "자체 보고"는 저자 본인이 낸 수치로 검증되지 않았다는 뜻이고, "검증"은 공개 온체인/API 데이터나 실시간 대회 결과처럼 제3자가 다시 확인할 수 있다는 뜻이다. 툴 호출 약 20회로 마감해서 빈 곳은 Gaps에 남겼다.

## Q1. G-Research Crypto Forecasting(2021–22) 상위 해법이 남긴 교훈

### Takeaway
상위 3팀 모두 LightGBM을 썼고 점수를 가른 것은 모델이 아니라 피처 엔지니어링이었다. 주최 측은 데이터를 "신호 적고 노이즈 많음"으로 규정했고, 리더보드가 크게 출렁였다. 대회 형식이 3개월 실시간 평가(표본 외)라 결과 자체는 믿을 만하지만, 비용 차감 수익으로 옮길 수 있다는 근거는 공개되지 않았다.

### Cited Findings
- 1위 Meme Lord Capital(Jose, Eduardo, 상금 5만 달러), 2위 Nathaniel Maddux, 3위 GABA. 상위 10팀이 12.5만 달러를 나눴다 — [G-Research 마무리 글](https://www.gresearch.com/news/wrapping-up-the-g-research-crypto-forecasting-competition/)
- 상위 3팀 모두 LightGBM. "피처 개발·검증이 모델 개발보다 최종 점수에 훨씬 큰 영향"이었다는 것이 우승자들의 소감이다. 신경망을 시도한 팀도 있었다 — [G-Research](https://www.gresearch.com/news/wrapping-up-the-g-research-crypto-forecasting-competition/)
- 과제: 코인 14개의 단기 수익률 예측. 지표는 가중 피어슨 상관. 팀당 모델 2개를 제출했고 최종 순위는 실시간 시장 데이터 3개월로 매겼다. 리더보드는 특히 초반에 큰 폭으로 뛰고 떨어졌다 — [G-Research](https://www.gresearch.com/news/wrapping-up-the-g-research-crypto-forecasting-competition/)
- 기간은 2021-11 ~ 2022-05. 시계열 API로 미래 데이터 참조를 막았다 — 검색 결과에 인용된 [G-Research](https://www.gresearch.com/news/wrapping-up-the-g-research-crypto-forecasting-competition/) 문구
- G-Research 글에는 신호 감쇠의 정량 분석, 거래 가능성, 누수(leakage) 이야기가 없다 — [G-Research](https://www.gresearch.com/news/wrapping-up-the-g-research-crypto-forecasting-competition/)

### Inferences
- "피처가 모델보다 중요하다"는 교훈은 이 프로젝트의 M2 결과(단순 랭크 팩터 합성 IC 0.09)와 방향이 같다. 모델을 키우기보다 피처를 다양하게 만드는 쪽에 시간을 쓰는 편이 낫다.
- 평가 지표가 상관이라 신호가 비용을 넘는지는 따지지 않는다. 15분 단위 상관 신호는 크기가 작아서 테이커 0.05%를 내면 거의 남지 않는다고 보는 게 안전하다. 메이커 체결과 묶어야 할 이유가 여기서 나온다(Q4).

### Gaps
- 1위 팀의 공식 해법 글(Kaggle Discussion)을 찾지 못했다. 피처 목록·룩백·검증 방식은 확인하지 못했다.
- "목표 변수 = 15분 후 시장 잔차 수익률"이라는 정의는 연 출처에서 확인하지 못했다(Kaggle 대회 페이지를 열지 않음).
- 3위 해법 코드라고 주장하는 Tencent Cloud 글(룩백 60·300·900, 7-fold)은 검색 요약으로만 봤고 열지 않았다. 원 출처를 확인하지 못한 상태다.
- 같은 계열 후속 대회인 DRW Crypto Market Prediction(Kaggle)이 있다는 것만 검색에서 봤고 열지 않았다.

## Q2. 오픈소스·블로그 전략 중 믿을 만한 중빈도 결과

### Takeaway
공개 자료 대부분은 비용 전(gross) 수치이거나 표본 내 결과다. 비용 후 수치와 회전율 통제를 함께 밝힌 것은 학술 논문 형식의 Zarattini·Pagani·Barbon(일봉 추세추종, 상위 20, 비용 후 샤프 1.5 이상)뿐이었다. Robot Wealth는 바이낸스 무기한선물 일봉으로 캐리·모멘텀·브레이크아웃 피처를 조합하는 방법을 보여주지만 성과 수치는 공개 부분에 없다. freqtrade 계열은 백테스트 함정 문서만 있고 표본 외 성과를 검증한 공개 자료는 찾지 못했다.

### Cited Findings
**Robot Wealth "Quantifying and Combining Crypto Alphas"**
- 바이낸스 USDT 무기한선물 일봉(2019년 말~). 피처 3개: 브레이크아웃(20일 고점 근접도, −9.5~+9.5 스케일, 시계열), 캐리(펀딩비, 횡단면), 모멘텀(10일 가격 변화, 횡단면). 캐리·모멘텀은 꼬리가 두꺼워서 매일 z점수 후 10분위로 나눈다. 30일 평균 거래대금 하위 20%는 뺀다. 전방 수익률은 다음 날 펀딩 + 가격 수익률이고 횡단면 평균을 뺀다 — [Robot Wealth](https://robotwealth.com/quantifying-and-combining-crypto-alphas)
- 열어본 앞부분(10만 자)에는 비용 가정·회전율·비용 전후 성과가 없다. 피처별 그림만 있고 학습/검증 분리도 보이지 않는다. 같은 문서의 모멘텀 코드에 연산자 우선순위 오류로 보이는 줄이 있다(`close - lag(close,10)/close`) — [Robot Wealth](https://robotwealth.com/quantifying-and-combining-crypto-alphas)
- 이 프로젝트의 즉시 백테스트용 CSV(`binance_perp_daily.csv`)가 이 연구의 데이터다.
- 2024-06 회원 업데이트에 "횡단면 모멘텀 기법·새 크립토 데이터"가 있지만 유료라 내용은 확인하지 못했다 — [Robot Wealth 주간 업데이트](https://robotwealth.com/rw-pro-weekly-update-28-june-2024-a-generic-quant-trading-system-cross-sectional-momentum-techniques-new-crypto-data-in-the-lab/)

**Zarattini·Pagani·Barbon "Catching Crypto Trends"(SFI 25-80, 2025)** — 자체 보고, 논문
- 생존편향 없는 전 코인 데이터(2015~). 룩백이 다른 Donchian 채널 추세 모델을 앙상블하고 변동성으로 비중을 정한다. 유동성 상위 20개를 로테이션한다. 비용 후 샤프 1.5 이상, BTC 대비 연 알파 약 10.8%(비용 후). 거래비용을 줄이는 "간단한 포트폴리오 기법"을 제안한다 — [IDEAS/RePEc 초록](https://ideas.repec.org/p/chf/rpseri/rp2580.html)
- Concretum 논문 페이지는 "비용 전 수익은 높지만 회전율이 문제라 Turnover Control 알고리즘으로 줄였다"고 설명한다(검색 요약) — [Concretum papers](https://concretumgroup.com/papers/)

**Concretum 비트코인 장중 모멘텀(유료 글)** — 자체 보고, 마케팅 성격
- 세션 3개 중 가장 좋은 것이 연 29.8%(비용 전), 샤프 1.33. 나머지 세션은 그 일부에 그쳤다. 비용 처리는 유료 구간이라 보지 못했다 — [Concretum](https://concretumgroup.com/bitcoin-intraday-momentum/)
- "세 개 중 최고"를 고른 수치라 다중 검정 위험이 크다.

**Quantpedia 비트코인 장중 계절성** — 비용 미보고
- Gemini 시간봉(2015–2022). 21:00–23:00 UTC 근처에 BTC를 보유하는 규칙. 연 33%, MDD −22.45%(이후 확장판 37.26%, −18.87%). 전략 페이지의 거래비용 항목은 "Not Reported" — [Quantpedia 전략 페이지](https://quantpedia.com/strategies/intraday-seasonality-in-bitcoin), [Quantpedia 글](https://quantpedia.com/are-there-seasonal-intraday-or-overnight-anomalies-in-bitcoin/)
- BTC·ETH 주간/야간 세션 지연 모멘텀·반전을 다룬 MDPI 연구는 0~2bp 비용이 슬리피지·충격·펀딩을 빼고 잡은 예시라고 밝혔고, 부트스트랩 검정에서 초과성과가 통계적으로 유의하지 않았다(검색 요약) — [MDPI](https://www.mdpi.com/1911-8074/19/9/692)

**freqtrade**
- 커뮤니티 문서가 꼽는 함정: 지정가 미체결(timeout), 슬리피지, 평균 수익이 작은 다수 거래(평균 0.5% 미만이면 주의), 미래 캔들 참조, OHLC만으로 계산한 봉 안 트레일링 스톱·ROI 체결(고가를 먼저 찍는다고 가정해서 과대평가), 스프레드보다 좁은 스톱 — [Backtesting Traps (brookmiles)](https://brookmiles.github.io/freqtrade-stuff/2021/04/12/backtesting-traps)
- hyperopt 과최적화 경고와 "백테스트 +25% vs 드라이런 −5%" 같은 사례는 튜토리얼에 나오는 예시일 뿐 측정 연구가 아니다(검색 요약) — [DEV 튜토리얼](https://dev.to/henry_lin_3ac6363747f45b4/lesson-20-freqtrade-simulated-trading-validation-3bca)

**Numerai Crypto**
- 크립토 메타모델은 사용자에게 무료로 돌려준다. Numerai 헤지펀드는 크립토를 거래하지 않고 이 메타모델도 쓰지 않는다 — [Numerai 문서](https://docs.numer.ai/numerai-crypto)(검색 요약)
- 포럼 글 "TB10"은 메타모델 상위10 롱/하위10 숏, 레버리지 1을 "대략적인 첫 시도"로 소개한다. 수치는 확인하지 못했다 — [Numerai 포럼](https://forum.numer.ai/t/numerai-crypto-tb10/7828)

### Inferences
- 비용 후 결과가 가장 그럴듯한 쪽은 일봉 추세추종에 회전율 통제를 더한 형태다. 시간 단위 장중 전략의 공개 수치는 거의 모두 비용 전이다.
- Robot Wealth의 캐리+모멘텀+브레이크아웃 구성은 이 프로젝트의 "저변동+펀딩 북"과 겹친다. 성과 수치는 없어서 비교 기준으로는 못 쓰고, 피처 스케일링(z점수→10분위) 방식만 참고할 만하다.
- 이 프로젝트 M2에서 모멘텀이 1일 전방으로는 반전, 5~10일 전방으로는 약한 양수였던 결과는 "일봉 이상 추세는 되고 짧은 지평은 반전"이라는 공개 근거와 어긋나지 않는다.

### Gaps
- hummingbot·Jesse·nautilus_trader 예제 전략의 표본 외 성과 자료는 이번 조사에서 열지 못했다. 성과를 공개하는 문화 자체가 약한 것으로 보이지만 근거로 단정하지는 않는다.
- algos.org 무료 미리보기는 열지 못했다.
- Coinbase Institutional "perpetual futures 체계적 전략" 글은 403으로 막혀서 수치를 확인하지 못했다.
- Robot Wealth 글의 나머지 34만 자(성과·비용 구간이 있을 수 있음)는 읽지 않았다.

## Q3. Hyperliquid 볼트: 공개 실적과 실제 운용 전략

### Takeaway
HLP는 공개 API로 검증할 수 있는 실적이 있다(2023-05 출시 후 누적 PnL 약 1.369억 달러). 다만 수익이 소수의 대형 청산 이벤트에 몰려 있다(2025-10-10, 2026-01-31 두 이벤트가 누적 이익의 약 41%). 사용자 볼트는 2,396개 중 평생 수익이 플러스인 비율이 약 20%였고, 이 분석을 쓴 쪽이 자기 볼트를 홍보하는 이해관계자다.

### Cited Findings
**HLP(프로토콜 소유 볼트)** — 공개 API로 검증 가능, 분석은 CoinGecko
- 수익원은 세 가지다: 무기한선물 100개 이상 마켓메이킹 스프레드, 펀딩 수취, 오더북이 못 받는 청산 포지션 인수(backstop). 성과보수는 없다 — [CoinGecko](https://www.coingecko.com/learn/hyperliquid-hlp-vault-analysis)
- 누적 PnL 1.369억 달러. TVL은 2025-09에 6.039억 달러로 정점을 찍고 2026-06에 약 2.686억 달러(−55% 이상)로 줄었다. 데이터는 Hyperliquid info API `vaultDetails`(주소 0xdfc24b…f303), 2026-06-30 조회, 2주 단위 리샘플 — [CoinGecko](https://www.coingecko.com/learn/hyperliquid-hlp-vault-analysis)
- 2025-10-10 급락 때 주말 하루 사이 약 4,000만~4,150만 달러(예치자 기준 약 10%), 2026-01-31 ETH 대형 롱 청산 때 약 1,500만 달러(5.8%). 두 이벤트가 2주도 안 되는 기간에 누적 이익의 약 41%를 냈다. 몇 주~몇 달 동안 거의 수익이 없는 구간이 있다 — [CoinGecko](https://www.coingecko.com/learn/hyperliquid-hlp-vault-analysis)
- 손실 사건: JELLYJELLY(2025-03-26) 미실현 손실 최대 1,200만~1,350만 달러. 밸리데이터가 상장폐지·강제정산한 뒤 약 70.3만 달러 이익으로 마감했다. POPCAT(2025-11-12) 부실채권 약 490만 달러(TVL의 1% 미만). 누적 PnL이 마이너스로 내려간 적은 없다 — [CoinGecko](https://www.coingecko.com/learn/hyperliquid-hlp-vault-analysis)
- 연도별 APR, 낙폭, 샤프는 CoinGecko 글에 없다. 다른 출처들의 "평생 CAGR 약 42%, 최근 12개월 약 22%", "2024년 50%" 같은 수치는 검색 요약으로만 봤다. 날짜·방법이 불분명하다 — 검색 결과 [KuCoin](https://www.kucoin.com/news/articles/maximizing-the-liquidation-alpha-how-hyperliquid-s-hlp-vault-converts-whale-losses-into-liquidity-provider-yield), [DEXTools](https://www.dextools.io/news/what-is-hyperliquid-hlp-vault-strategy-guide-2026) (열지 않음, 신뢰도 낮음)
- DefiLlama 월말 TVL: 2025-03-31 1.774억 달러, 2025-12-31 3.362억 달러(검색 요약) — [DefiLlama HLP](https://defillama.com/protocol/hyperliquid-hlp?denomination=ETH)

**사용자 볼트** — Growi.fi 분석, 이해상충 있음
- 열린 볼트 2,396개. 최근 30일 수익 볼트 16.2%, 평생 수익 플러스 20.1%. 상세 분석은 "6개월 이상, TVL 2만 달러 이상, 출시 후 수익"을 충족한 24개만 했다(생존편향 있음) — [Growi.fi Deepnote](https://deepnote.com/app/growifi/Analysis-of-HyperLiquid-Vaults-by-Growifi-team-068ab19f-5133-4a52-89c1-e42ecc39f1f7)
- 연 변동성 500%를 넘는 고수익 볼트도 있다. 저자 자신의 볼트 Growi HF를 "수익률 100% 이상, 변동성 약 19%, 분석 대상 중 샤프 최고"로 제시하고 투자를 권유한다 → 마케팅으로 분류. APR은 최근 30일 기준이고, API가 PnL/TVL 샘플만 줘서 변동성이 과소추정되며, 입출금 때문에 수치가 왜곡된다고 스스로 밝힌다 — [Growi.fi Deepnote](https://deepnote.com/app/growifi/Analysis-of-HyperLiquid-Vaults-by-Growifi-team-068ab19f-5133-4a52-89c1-e42ecc39f1f7)

### Inferences
- HLP 수익은 "방향성 신호"가 아니라 유동성 공급과 청산 인수에서 나온다. 이 프로젝트 같은 중빈도 신호 전략과 직접 비교할 대상이 아니다. 오히려 "청산 캐스케이드 역추세"(M5)가 실제로 돈이 되는 영역이라는 정황 증거다. 다만 그 수익은 극소수 이벤트에 몰려 있어서 표본이 매우 작다.
- 사용자 볼트 80%가 평생 손실이라는 수치(생존 볼트만 세었으니 실제로는 더 나쁠 수 있음)는 "공개 실적이 있는 리테일·소형 퀀트 전략은 대부분 진다"는 기준선으로 쓸 수 있다.

### Gaps
- 상위 사용자 볼트(예: 이름 있는 퀀트 볼트)의 전략 설명과 실현 성과는 직접 조회하지 않았다. Hyperliquid stats 페이지나 `vaultDetails` API를 직접 당기면 확인할 수 있다.
- Drift·Hyperliquid 트레이딩 대회 결과는 찾지 못했다.

## Q4. 중빈도 신호 + 지정가(메이커) 체결로 비용 줄이기 & 2024–26 실무 합의

### Takeaway
메이커 체결은 수수료를 아끼지만, "잘 체결되는 지정가일수록 체결 뒤 수익이 나쁘다"(역선택)는 근거가 바이낸스 BTC 무기한선물 실거래 실험으로 나와 있다. 신호 방향으로 지정가를 걸면 체결되는 경우가 주로 신호가 틀린 경우가 된다. 중빈도 신호와 메이커 체결을 묶을 때는 미체결 비용(기회 손실)과 체결 뒤 역선택을 수수료 절감과 같이 재야 한다. 비용 후 수치로 "2024–26에 이것이 된다"를 합의한 실무 자료는 찾지 못했다.

### Cited Findings
- Albers·Cucuringu·Howison·Shestopaloff "The Market Maker's Dilemma"(arXiv 2502.18625, v2 2025-11): 바이낸스 BTC 무기한선물 실거래 실험. 메이커 주문의 체결 확률과 체결 후 수익이 음의 상관이다. 흔히 인용되는 메이커 전략은 매우 비수익적이고, 실행 가능한 메이커 전략은 대개 오더북 불균형에 역행하는 역추세형이어야 한다 — [arXiv 초록](https://arxiv.org/abs/2502.18625)
- 같은 논문 본문: 최우선호가 큐의 메이커 주문은 다음 가격 변동이 불리하면 확률 1로 체결된다(역선택) — [arXiv HTML 검색 요약](https://arxiv.org/html/2502.18625v2)
- 생존분석 연구(arXiv 2307.04863): 정한 시간 지평 안에서 체결된 지정가 비율이 크립토 2%, 주식 4% — 검색 요약 [arXiv](https://arxiv.org/pdf/2307.04863) (열지 않음)
- 옥스퍼드 논문: 테이커 주문에도 일관된 불리함(역선택)이 있고, 체결 불확실성과 역선택을 무시한 백테스트는 결과를 과대평가한다 — 검색 요약 [ORA Oxford](https://ora.ox.ac.uk/objects/uuid:cdab1de2-7576-42e2-abae-ab12371eba76/files/rs4655j600) (열지 않음)
- Barone·Lillo(arXiv 2606.15715): Hyperliquid 공개 TWAP 46.5만 건 vs 비공개 분할 대형 주문 430만 건. 공개 주문은 체결 중 가격 충격이 약 10bp, 영구 충격이 약 5bp 작았다. 선행매매 증거는 거의 없다 — [arXiv 초록](https://arxiv.org/abs/2606.15715)
- 메이커/테이커 수수료 구조와 메이커 리베이트는 거래소마다 다르고, 시간이 갈수록 메이커 수수료를 낮추거나 음수로 두는 추세다(시장 구조 분석, 검색 요약) — [Deribit Insights](https://insights.deribit.com/market-research/maker-taker-fees-on-crypto-exchanges-a-market-structure-analysis/)
- "지정가로 비용 20~100% 절감" 같은 주장은 출처가 없는 리테일 해설이라 쓰지 않는다 — 검색 결과 요약

### Inferences
- 이 프로젝트의 L1 틱 체결 백테스트("지정가 5분 → 시장가 전환", 커밋 3cd8188)는 위 문헌의 핵심 위험을 측정하기에 맞는 구조다. 체결된 주문과 미체결 후 시장가로 바뀐 주문의 사후 수익을 따로 나눠 보면 역선택 크기를 직접 잴 수 있다.
- 일 1회 리밸런싱처럼 신호 지평이 길면(수 시간~1일) 체결 지연 5분 동안의 신호 감쇠는 작다. 그래서 메이커 체결의 이득(테이커 0.05% → 메이커 0.02%, 슬리피지 일부 회피)이 역선택보다 클 가능성이 시간 단위 신호보다 높다. 신호 지평이 짧을수록 반대가 된다. 이 부분은 추론이니 자체 데이터로 확인해야 한다.
- 실행 측면의 공개 근거로 쓸 만한 것은 "역추세 방향(호가 불균형 반대) 지정가가 상대적으로 낫다"는 하나뿐이다. 리밸런싱 주문을 넣을 때 OBI가 우리 방향과 반대인 종목부터 지정가로 걸고, 같은 방향인 종목은 바로 시장가로 내는 규칙을 실험해볼 수 있다.

### Gaps
- "2024–2026에 시간~일 단위로 비용 후에도 되는 것"에 대한 실무자 합의 자료(X 스레드, Substack 등)는 이번 조사에서 신뢰할 만한 원문을 찾지 못했다. 학술 쪽에서는 일봉 추세(Zarattini 외)와 펀딩 캐리가 반복해서 나오지만, 비용 후 2024–26 표본 외 성과를 공개한 실무 자료는 확인하지 못했다.
- Albers 외 논문의 정량 수치(체결률, 체결 후 수익 bp, 실험 기간)는 본문을 읽지 않아 확보하지 못했다.
- 메이커 체결로 비용을 얼마나 줄였는지를 실측해 공개한 중빈도 크립토 사례는 찾지 못했다.

---
### 출처 등급 요약
| 출처 | 유형 | 표본 외/실시간 | 비용 후 | 등급 |
|---|---|---|---|---|
| G-Research 대회 | 대회 | 실시간 3개월 | 해당 없음(상관 지표) | 검증 |
| HLP (CoinGecko, API) | 온체인 실적 | 실시간 | 실현 PnL | 검증(분석은 제3자) |
| Growi.fi 볼트 분석 | 블로그 | 실시간 볼트 데이터 | 30일 APR | 마케팅·이해상충 |
| Zarattini 외 2025 | 논문 | 백테스트 | 예(샤프>1.5) | 자체 보고 |
| Robot Wealth | 블로그 | 표본 내(공개 부분) | 미공개 | 방법론 참고용 |
| Concretum 장중 BTC | 유료 블로그 | 백테스트 | 아니오(비용 전 29.8%) | 마케팅 성격 |
| Quantpedia 장중 계절성 | 블로그 | 백테스트 | 미보고 | 자체 보고 |
| Albers 외 2025 | 논문 | 실거래 실험 | 해당 없음 | 학술·실거래 |
| Barone·Lillo 2026 | 논문 | 실데이터 | 해당 없음 | 학술 |
