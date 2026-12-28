# rl_exec — 강화학습 체결 실험 스크립트

하이퍼리퀴드 L3 주문 기록으로 호가창을 복원해 체결 정책(시장가 / 지정가 / 단순 규칙 / 강화학습)을 비교하는 실험의 추가 스크립트다. 결과 요약은 `results/rl_exec_v1.md`.

## 필요한 것

- 체결 엔진(팀 공동 개발): [rl-order-execution](https://github.com/minjunxjang/rl-order-execution) (모의체결기 C 코드, 호가창 복원, 학습기). 이 폴더의 스크립트를 엔진의 `src/` 에 복사해 실행한다.
- 자료: Zenodo 24563234 의 2026년 7월 `trades_202607.tar`, `{coin}_orders_202607.tar`(SOL·BTC·XRP·NEAR·WLD·ZEC·PUMP), 바이낸스 현물 aggTrades(엔진의 `spot_*.py`가 받음). 약 21GB.

## 파일

| 파일 | 하는 일 |
|---|---|
| `size_newcoins.py` | 학습된 정책을 주문 금액(0–1만 달러)별로 다시 평가. `pair`=선물+현물 두 다리, `perp`=선물 다리만 |
| `perp_newcoins.py` | 비용을 선물 다리만으로 계산해 같은 설정으로 다시 학습·평가 (`RL_DATA` 를 별도 폴더로) |
| `seqpool.py` | Windows용: fork 기반 `multiprocessing.Pool` 대신 같은 순서로 차례 실행 |

## Windows에서 돌릴 때 바꾼 것

1. C 코드의 `long` 을 `int64_t` 로 바꿔 컴파일(Windows는 `long` 이 32비트). MinGW-w64 gcc, 엔진 Makefile 과 같은 옵션.
2. 파이썬 ctypes 의 `c_long` 을 `c_int64` 로.
3. `multiprocessing.Pool` 을 `seqpool.Pool` 로(학습마다 시드를 다시 정하므로 결과 동일, 시간만 늘어남).

이렇게 바꾼 뒤 SOL·알트 5종의 하루 비용이 기존 결과와 소수점 12자리까지 같았다(SOL 900ms 정책 1개만 부동소수점 끝자리 차이).

## 순서

```
python download.py jul2026 <파일>
python trades_jul2026.py && python trades_newcoins.py
python rebuild_jul2026.py SOL && python rebuild_jul2026.py BTC
python rebuild_newcoins.py XRP   # NEAR WLD ZEC PUMP
python walk_forward_newcoins.py XRP 11 15   # 16 20 / 21 25 / 26 30
python size_newcoins.py pair XRP && python size_newcoins.py perp XRP
RL_DATA=<별도 폴더> python perp_newcoins.py XRP 11 15
RL_DATA=<별도 폴더> python size_newcoins.py perp XRP
```

북 적용: 이 저장소 루트에서 `python -m research.rl_book results/rl_exec_size_perp_trained.csv 500`.
