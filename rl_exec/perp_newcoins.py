"""(추가 분석) 선물 다리만을 목표로 새 코인 학습·평가. walk_forward_newcoins 와 같고 회계만 다르다.
인자: 코인 시험시작 시험끝. RL_DATA 는 별도 폴더(결과가 원 결과를 덮지 않게)."""
import sys
import time
import walk_forward_newcoins as W
from environment import L, C, f8

_setupx = W.setupx


def setup_perp(coin, days):
    K = _setupx(coin, days)
    L.oneleg(C.c_int(1))  # 비용 = 선물 체결가 − 도착 시점 선물 중간가 (현물 다리 없음)
    L.fees(f8(1.5), f8(4.5), f8(0.0))
    return K


W.setupx = setup_perp
if __name__ == "__main__":
    t = time.time()
    W.go(sys.argv[1], int(sys.argv[2]), int(sys.argv[3]))
    print(sys.argv[1], sys.argv[2], "perp saved %.0fs" % (time.time() - t), flush=True)
