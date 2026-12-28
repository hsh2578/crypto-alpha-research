"""새 코인에서 주문 크기별 체결 비용. 인자: 회계방식(pair|perp) 코인..."""

from paths import DATA, RESULTS, SRC

# fill_assumptions.py 의 주문 크기 시나리오를 새 코인(walk_forward_newcoins 설정)에 적용한다. 재학습 없음.
# pair: 원 연구와 같은 회계(선물+현물 두 다리, 현물 수수료 10bp)
# perp: 선물 다리만(현물 가격 차이·수수료 제외: 비용 − 현물 차이, 현물 수수료 0) — 선물만 거래하는 북의 체결 비용
import sys
import pandas as pd
from walk_forward_newcoins import *
from order_detail import rund, NO_

USD = (0, 250, 500, 1000, 2000, 3000, 10000)  # 0 = 원 연구의 아주 작은 주문
MODE = sys.argv[1]
BKS = {11: 15, 16: 20, 21: 25, 26: 30}

out = []
for coin in sys.argv[2:]:
    for a, b in BKS.items():
        dt_ = [a - 1] + list(range(a, b + 1))
        K = setupx(coin, dt_)
        X = [np.load(f"{FEAT[0]}{coin}_{d:02d}.npz") for d in dt_]
        g = lambda k: np.concatenate([x[k] for x in X]).astype("f4") * np.float32(QN[coin])
        K["bqb"], K["bqa"], K["fz"] = g("bqb"), g("bqa"), g("fz")
        L.extra(p(K["bqb"]), p(K["bqa"]), p(K["fz"]))
        if MODE == "perp":
            L.oneleg(C.c_int(1))
            L.fees(f8(1.5), f8(4.5), f8(0.0))
        px = float(np.median(K["mid"]))
        z = np.load(f"{DATA}/newcoins/out/{coin}_{a}.npz")
        s = z["s"]
        S = np.concatenate([s, s]).astype("i8")
        A = np.repeat([1, 0], len(s)).astype("u1")
        m = len(s)
        for d in (500, 900):
            k = int(d)
            f, kap = z[f"rule{k}"]
            th = np.ascontiguousarray(np.load(f"{DATA}/newcoins/pol/{coin}_{a}_{k}.npy"))
            for usd in USD:
                L.opts(f8(usd / px * QN[coin]), C.c_int(0), C.c_int(0))
                r = {"A": rund(0, S, A, d), "B": rund(1, S, A, d)}
                L.rule(f8(float(kap)), C.c_int(int(f)), f8(1e9), C.c_int(0))
                r["C"] = rund(2, S, A, d)
                cfg(ALL, OWN)
                L.policy(p(th), C.c_int(H))
                r["R"] = rund(3, S, A, d)
                if usd == 0 and (MODE == "pair") == ("hl_l3p" not in DATA):  # 원 결과(같은 회계로 학습·평가한 것)와 같은지 확인
                    cc = {q: v[:, 0] - v[:, 3] if MODE == "perp" else v[:, 0] for q, v in r.items()}
                    gap = {q: float(np.abs(v[:m] + v[m:] - z[f"{q}{k}"]).max()) for q, v in cc.items()}
                    print(coin, a, d, "gap to saved", {q: "%.1e" % x for q, x in gap.items()}, flush=True)
                for q in np.unique(z["day"]):
                    w = np.concatenate([z["day"] == q] * 2)
                    for pol, v in r.items():
                        c = v[w, 0] - v[w, 3] if MODE == "perp" else v[w, 0]  # rund 은 oneleg 와 무관하게 현물 차이(열 3)를 넣으므로 직접 뺀다
                        out.append((coin, int(q), d, usd, pol, 2 * c.mean(), 2 * v[w, 2].mean(), 2 * v[w, 3].mean(), 2 * v[w, 1].mean(), v[w, 6].mean(), v[w, 9].mean()))
        L.opts(f8(0.0), C.c_int(0), C.c_int(0))
        K = None
        KEEP.clear()
        print(coin, a, MODE, "done", flush=True)
pd.DataFrame(out, columns=["coin", "day", "latency", "usd", "policy", "roundtrip_bp", "perp_slip", "spot_slip", "fee", "maker", "forced"]).to_csv(
    f"{DATA}/analysis/size_{MODE}_{'_'.join(sys.argv[2:])}.csv", index=False
)
