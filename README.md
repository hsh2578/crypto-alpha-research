# crypto-alpha-research

바이낸스 USDT 무기한선물 상위 50 종목에서 가격·펀딩·포지셔닝·호가 데이터를 팩터로 바꿔 크로스섹션 알파를 찾고, 비용과 과적합을 정직하게 반영해 검증하는 리서치 저장소.

> **주의.** 이 저장소의 모든 수치는 과거 데이터에 대한 백테스트 결과이며 표본 외 성과를 보장하지 않는다. 고정 설계 결과에는 설계를 사후에 고른 과적합이 포함돼 있다(아래 워크포워드 결과 참고). 투자 권유가 아니다.

## 무엇을 하는가

- **유니버스**: 바이낸스 USDT 무기한선물 중 코인 기초자산만(주식·FX·상품·지수 토큰, 스테이블·금 페그 제외), 상장 30일 이상, 전월 거래일 20일 이상, 전월 거래대금 상위 50. 월별 스냅샷을 상폐 종목까지 저장해 생존편향을 막는다(`research/universe_criteria.md`).
- **데이터 레이어**: 바이낸스 공개 아카이브·REST·WebSocket(캔들, 펀딩, OI·롱숏, 호가 깊이, 체결)과 보조 출처(CoinGecko 시총, Deribit DVOL, OKX 청산)를 Parquet로 저장하고 날짜×종목 패널을 만든다. API 키 없이 동작한다.
- **팩터 IC**: 모멘텀·사이즈·거래량·변동성·유동성 팩터를 유니버스 내 랭크로 표준화하고 스피어만 Rank IC(Newey-West t), 분위 수익, 합성 롱숏을 본다(`factors/`, `research/ic.py`, `research/m2_report.py`).
- **저변동+펀딩 시장중립 북**: 저변동 합성(30일 변동성·30일 최대수익·회전율) 70% + 당일 펀딩 30%, 상위 10 롱 / 하위 10 숏, 베타 중립, 변동성 타깃, 손절, 7요일 분할 리밸런싱. 수수료·스프레드·호가 충격·1분봉 손절 체결·상폐·실제 펀딩을 반영한 현실 비용 엔진으로 평가한다(`backtest/xs_book.py`, `backtest/xs_real.py`).
- **워크포워드 검증**: 매년 그 전 데이터만으로 팩터·손절을 다시 고르는 확장 창/롤링 창 워크포워드, 미사용 구간 홀드아웃, 디플레이티드 샤프(`research/wf.py`).
- **차익·체결 연구**: 펀딩 캐리(현물 롱+선물 숏), 거래소 간 펀딩·가격 차익과 지연별 수익성(Tardis 호가 재현 포함), 분기 베이시스, L1 틱 호가 집행 비교(지정가→시장가), 체결 방식별 비용 지도.

## 폴더 구조

```
collectors/      데이터 수집(아카이브 백필, REST, WebSocket, CoinGecko, 거래소 간), 유니버스, 패널, 일일 작업
factors/         팩터 1개 = 파일 1개, 공통 전처리·윈저화·랭크(_xs.py)
backtest/        시장중립 북·현실 비용 엔진, 펀딩 캐리, 거래소 간 차익, 베이시스, 추세
research/        IC·성과 지표, 워크포워드, 강건성 점검, 호가 집행, 거래소 간 지연 연구, 전처리·유니버스 명세(.md)
config/          데이터셋 정의, 팩터·전략 설정, 액면 조정 목록
scripts/         백필 큐, 데이터 정리, Windows 작업 스케줄러 등록
tests/           pytest (네트워크 테스트는 기본 제외)
results/         결과 보고서(.md)·그림(.png)·표(.csv)
reports/         주제별 종합 보고서
research_notes/  문헌·실무 조사 노트
docs/            로드맵, 거래소 간 차익 개요
```

## 설치

Python 3.12 이상.

```bash
python -m venv .venv
.venv/Scripts/activate          # macOS/Linux: source .venv/bin/activate
pip install -e .
pip install python-dotenv       # 선택: .env 자동 로드
cp .env.example .env            # CRYPTO_DATA_DIR(기본 ./data), 텔레그램 알림(선택)
```

데이터는 저장소 밖 `CRYPTO_DATA_DIR`(기본 `./data`)에 쌓인다. 전 종목 전체 이력은 수십 GB가 된다.

## 실행 순서

```bash
# 1) 데이터 수집 (바이낸스 아카이브 → $CRYPTO_DATA_DIR/raw)
python -m collectors.backfill --dataset um_klines_1d
python -m collectors.backfill --dataset um_funding      # 데이터셋 목록은 config/datasets.yaml
python -m collectors.daily_job                          # 매일 증분(아카이브·REST·CoinGecko·패널·검증)

# 2) 종목 이력·월별 유니버스 → 패널
python -m collectors.universe
python -m collectors.agg_daily                          # metrics·bookdepth 심볼별 일 집계
python -m collectors.panel --daily                      # → $CRYPTO_DATA_DIR/panel/daily.parquet

# 3) 팩터 IC 보고서
python -m research.m2_report                            # → results/m2_factors_v1.md

# 4) 백테스트·검증
python -m backtest.xs_real                              # 시장중립 북 현실 비용 → results/xs_real_v1.md
python -m research.wf                                   # 워크포워드(확장 창) → results/wf_v1.md
python -m research.wf --rolling                         # 2년 롤링 창
XS_EXEC=limit python -m research.wf                     # 지정가 집행
python -m backtest.funding_carry                        # 펀딩 캐리 → results/funding_carry_v1.md

# 테스트
python -m pytest -q
```

각 스크립트의 정확한 규칙·가정은 모듈 docstring과 해당 `results/*.md` 머리말에 적혀 있다.

## 주요 결과

아래 값은 `docs/ROADMAP.md`와 `results/*.md`에 기록된 백테스트 수치를 그대로 옮긴 것이다. **표본 외 성과를 보장하지 않는다.**

### 전략 비교

| 전략 | 조건 | 연율 | 샤프 | MDD | 비고 | 재현 |
|---|---|---|---|---|---|---|
| 펀딩 캐리 (현물롱+선물숏) | 2020-01~2026-10, 비용 반영 | +5.8% | – | −2.8% | 2022년 이후 연 1.3%, 레짐 베타 | `backtest/funding_carry.py` |
| 거래소 간 펀딩 차익 | 2020~2026, 지정가, 현실 비용 | +9.7% | 3.3 | −7.3% | 2025~26 ≈ 0 | `backtest/xex_real.py` |
| 시간 단위 펀딩 캐리 | 2023~, 실제 현물 헤지 | −2.5% | – | – | 개인 수수료로는 손해 | `backtest/hourly_carry.py` |
| 분기 베이시스 BTC | 2021~2026 | +7.6% | 1.79 | −5.4% | 2025~26 ≈ 0 | `backtest/basis_vrp.py` |
| 시장중립 북 — 고정 설계 | 2021-04~2026-11, 현실 비용, $10만 | +21.6% | 1.04 | −25.0% | **사후 설계 포함(과적합)** | `backtest/xs_real.py` |
| 시장중립 북 — 워크포워드(확장 창) | 2022~2026 표본 외 | +6.4% | 0.40 | −35.0% | 기대치 하단 | `research/wf.py` |
| 시장중립 북 — 워크포워드(2년 롤링) | 2022~2026 표본 외 | +10.3% | 0.57 | −35.0% | 기대치 상단 | `research/wf.py --rolling` |
| 시장중립 북 — 지정가 집행 | 워크포워드 확장 / 롤링, 2022~ | +7.0% / +10.9% | 0.43 / 0.60 | −33.8% | 연 비용 3.89%→2.85%(고정 설계) | `XS_EXEC=limit python -m research.wf` |

- 디플레이티드 샤프(시도 48개 반영)는 63%로, 95% 수준에서 유의하지 않다.
- 고정 설계와 워크포워드의 차이(연 +21.6% vs +6~10%)가 이 프로젝트의 핵심 교훈이다. 설계를 전체 데이터를 보고 고르면 표본 외 성과가 절반 이하로 떨어진다.

### 팩터 IC (상위 50, 1일 전방 Rank IC, 괄호는 Newey-West t, `results/m2_factors_v1.md`)

| 팩터 | 선택 구간(≤2023-12) | 검증 구간(≥2024-01) |
|---|---|---|
| ivol_30d (저변동 롱) | 0.0827 (10.1) | 0.1044 (12.4) |
| max_ret_30d (저MAX 롱) | 0.0724 (10.1) | 0.0921 (12.6) |
| turnover (저회전 롱) | 0.048 (5.9) | 0.0867 (11.3) |
| log_mcap | −0.0232 (−3.0) | −0.0795 (−11.2) |
| spread_cs (Corwin-Schultz) | −0.0691 (−9.1) | −0.096 (−11.6) |

- 사이즈·비유동성 팩터는 문헌과 부호가 반대였다(소형·고스프레드 코인이 다음 날 약함).
- 합성(turnover+ivol_30d+max_ret_30d) IC 0.0888(NW t 15.7). 단순 달러중립 롱숏은 알트 베타에 노출돼 전략 수익으로 볼 수 없어서, 시장중립 북에서 베타 중립·변동성 타깃을 추가했다.

### 거래소 간 가격 차익 (`results/xex_probe_v1.md`, `results/xex_tardis_v1.md`)

- 양쪽 시장가 차익은 지연 0이면 이익처럼 보이지만 200ms 지연을 넣으면 모든 날 손실이었다.
- 지정가+바이낸스 헤지는 지연 0이면 θ≥15bp에서 이익, 30ms만 돼도 손실(역선택). 손익분기 지연은 0~30ms 사이.
- 개인 인프라(100ms 이상)로는 2025~26 거래소 간 가격 차익에 엣지가 없었다.

## 강화학습 체결

하이퍼리퀴드 L3 주문 기록(2026년 7월)으로 호가창을 1초 단위로 복원하고, 1초마다 제출·유지·취소·시장가를 고르는 체결 정책(마감 240초)을 시장가·지정가·단순 규칙과 비교했다. 원자료부터 다시 계산해 기존 결과를 재현한 뒤, 주 1회 북의 주문 크기와 선물만 거래하는 조건으로 다시 쟀다. 자세한 내용: [`results/rl_exec_v1.md`](results/rl_exec_v1.md), 스크립트: [`rl_exec/`](rl_exec/).

선물만 기준, 선물 비용으로 다시 학습한 정책, 알트 5종(XRP·NEAR·WLD·ZEC·PUMP) 평균, 왕복 bp, 지연 500ms:

| 주문 금액 | 시장가 | 지정가 | 강화학습 | 지정가 − 강화학습 (t) |
|---|---|---|---|---|
| 아주 작음 | 11.24 | 6.76 | 6.41 | +0.35 (8.1) |
| $250 | 11.46 | 7.16 | 7.06 | +0.10 (2.1) |
| $1,000 | 12.38 | 7.81 | 8.41 | −0.60 (−8.3) |
| $3,000 | 14.00 | 8.92 | 11.00 | −2.07 (−15.4) |

주 1회 북(주문 중앙 $652)에 적용하면 시험 기간(2024~26) 연율이 시장가 +24.6% / 지정가 +25.6% / 강화학습 +25.4%다. 강화학습은 아주 작은 주문에서만 지정가를 이기고, 이 북의 주문 크기에서는 지정가로 충분하다.

## 데이터 출처

바이낸스 공개 API·data.binance.vision 아카이브, CoinGecko 공개 API, Deribit 공개 API, OKX 공개 WebSocket, Tardis.dev 무료 샘플(매월 1일). 모두 키 없이 받을 수 있다. 원본 데이터는 저장소에 포함하지 않는다.
