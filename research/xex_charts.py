"""요약 그래프 — results/fig_xex_*.png (흰 배경, 슬라이드용).
① 지정가+헤지: 지연별 체결당 손익(2026-11-26, 바이빗·OKX 체결 수 가중) ② 양쪽 시장가: 지연 0 vs 200ms(날짜별)
③ 거래소별 비용 초과 괴리 지속 사건 수(REST 30분, 또는 --ws 웹소켓 결과)
실행: python -m research.xex_charts"""
from __future__ import annotations

import glob
import re

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import polars as pl

plt.rcParams.update({"font.family": "Malgun Gothic", "axes.unicode_minus": False, "font.size": 12})
S1, S2, S3 = "#257de0", "#f47230", "#00b894"          # 범주 1~3 (검증 통과, 대비 경고 → 직접 라벨)
TXT, SUB, GRID = "#191919", "#666666", "#e6e6e6"
RAW = "D:/crypto-data/raw/xex_trades"


def _style(ax):
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color("#bbbbbb")
    ax.tick_params(colors=SUB)
    ax.grid(axis="y", color=GRID, lw=0.8)
    ax.set_axisbelow(True)
    ax.axhline(0, color="#888888", lw=1.2)


def wavg(d, n, b):
    return float((d[b].fill_nan(0) * d[n]).sum() / max(d[n].sum(), 1))


def fig_latency():
    pts = {}
    for f in glob.glob(f"{RAW}/probe_2026-11-26_lq*_lh*.parquet"):
        lq = int(re.search(r"_lq(\d+)_", f).group(1))
        d = pl.read_parquet(f)
        pts[lq] = {th: wavg(d, f"S3_{th}_n", f"S3_{th}_bp") for th in (15, 20, 30)}
    xs = sorted(pts)
    fig, ax = plt.subplots(figsize=(9, 5.2), dpi=200)
    _style(ax)
    for th, c in ((15, S1), (20, S2), (30, S3)):
        ys = [pts[x][th] for x in xs]
        ax.plot(xs, ys, color=c, lw=2, marker="o", ms=8, markeredgecolor="white", markeredgewidth=2)
        ax.annotate(f"기준폭 {th/100:.2f}%", (xs[-1], ys[-1]), xytext=(8, 0), textcoords="offset points", va="center", color=TXT, fontsize=11)
        ax.annotate(f"{ys[0]:+.1f}", (xs[0], ys[0]), xytext=(-10, 0), textcoords="offset points", ha="right", va="center", color=TXT, fontsize=10)
    ax.set_xticks(xs, [f"{x}ms" if x != 100 else "100ms\n(헤지 200ms)" for x in xs])
    ax.set_xlim(-12, max(xs) + 38)
    ax.set_ylabel("체결 1건당 순손익 (bp)", color=SUB)
    ax.set_title("지정가 + 바이낸스 헤지: 30ms만 늦어도 손실로 바뀐다", loc="left", color=TXT, fontsize=15, fontweight="bold", pad=26)
    ax.text(0, 1.02, "2026-11-26 · 14개 코인 · 바이빗·OKX에 지정가, 바이낸스에서 시장가 헤지 · VIP0 수수료", transform=ax.transAxes, color=SUB, fontsize=10, va="bottom")
    fig.tight_layout()
    fig.savefig("results/fig_xex_latency.png", facecolor="white")


def fig_taker():
    rows = []   # 바이빗·OKX 결과는 실행 로그에서(같은 이름 parquet 를 Gate 실행이 덮어씀)
    for f in glob.glob("logs/xp2_*.log"):
        for line in open(f, encoding="utf-8"):
            m = re.match(r"(\S+) (\S+) (bybit|okx) tk (\d+) (\S+)bp tl (\d+) (\S+)bp", line)
            if m:
                rows.append({"day": m.group(1), "tk_n": int(m.group(4)), "tk_bp": float(m.group(5)), "tl_n": int(m.group(6)), "tl_bp": float(m.group(7))})
    d = pl.DataFrame(rows)
    rows = [{"day": day[0], "t0": wavg(g, "tk_n", "tk_bp"), "t200": wavg(g, "tl_n", "tl_bp")} for day, g in d.group_by("day")]
    r = pl.DataFrame(rows).unique("day").sort("day")
    lab = {"2025-10-10": "2025-10-10\n(급락일)"}
    fig, ax = plt.subplots(figsize=(9, 5.2), dpi=200)
    _style(ax)
    x = range(r.height)
    w = 0.36
    b0 = ax.bar([i - w / 2 - 0.01 for i in x], r["t0"], w, color=S1)
    b1 = ax.bar([i + w / 2 + 0.01 for i in x], r["t200"], w, color=S2)
    for bars in (b0, b1):
        for b in bars:
            h = b.get_height()
            ax.annotate(f"{h:+.0f}", (b.get_x() + b.get_width() / 2, h), xytext=(0, 4 if h >= 0 else -14), textcoords="offset points", ha="center", color=TXT, fontsize=10)
    ax.set_xticks(list(x), [lab.get(d, d) for d in r["day"]])
    ax.set_ylabel("거래 1건당 순손익 (bp)", color=SUB)
    ax.legend([b0, b1], ["지연 0 (불가능한 이상)", "지연 200ms (현실)"], frameon=False, loc="upper right")
    ax.set_title("양쪽 시장가 차익: 지연을 넣으면 모든 날 손실", loc="left", color=TXT, fontsize=15, fontweight="bold", pad=26)
    ax.text(0, 1.02, "바이낸스 기준 · 바이빗·OKX· 14개 코인 · 왕복 수수료 약 0.21% 반영", transform=ax.transAxes, color=SUB, fontsize=10, va="bottom")
    fig.tight_layout()
    fig.savefig("results/fig_xex_taker.png", facecolor="white")


def fig_venues(md="results/xex_wide_v1.md", out="results/fig_xex_venues.png", sub="16개 거래소 공개 시세 30분(5초 간격) · 바이빗 기준 · 왕복 비용 약 0.22% 초과"):
    rows = []
    for line in open(md, encoding="utf-8"):
        m = re.match(r"\| (\w+) \| (\d+) \| (\d+) \| (\d+) \| (\d+) \|", line)
        if m:
            rows.append((m.group(1), int(m.group(4))))
    rows.sort(key=lambda t: t[1])
    name = {"gate": "Gate", "mexc": "MEXC", "xt": "XT", "htx": "HTX", "bingx": "BingX", "bitget": "비트겟", "okx": "OKX", "whitebit": "WhiteBIT"}
    fig, ax = plt.subplots(figsize=(9, 5.2), dpi=200)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.spines["left"].set_color("#bbbbbb"); ax.spines["bottom"].set_visible(False)
    ax.tick_params(colors=SUB, bottom=False, labelbottom=False)
    bars = ax.barh([name.get(r[0], r[0]) for r in rows], [r[1] for r in rows], color=S1, height=0.62)
    for b, r in zip(bars, rows):
        ax.annotate(f"{r[1]}", (b.get_width(), b.get_y() + b.get_height() / 2), xytext=(5, 0), textcoords="offset points", va="center", color=TXT, fontsize=11)
    ax.set_title("비용을 넘는 가격 차이가 5초 이상 이어진 횟수", loc="left", color=TXT, fontsize=15, fontweight="bold", pad=26)
    ax.text(0, 1.02, sub + " · 예비", transform=ax.transAxes, color=SUB, fontsize=10, va="bottom")
    fig.tight_layout()
    fig.savefig(out, facecolor="white")


if __name__ == "__main__":
    fig_latency(); fig_taker(); fig_venues()
    print("saved results/fig_xex_latency.png, fig_xex_taker.png, fig_xex_venues.png")


def fig_tardis():
    """④ 확인 검정(Tardis 매월 1일 23일): 규칙 코인, 거래소별 지연 → 거래당 순손익."""
    d = pl.read_parquet("D:/crypto-data/raw/xex_tardis/res_*.parquet").filter(pl.col("group") == "rule")
    a = d.group_by("venue", "lat").agg(((pl.col("bp").fill_nan(0) * pl.col("n")).sum() / pl.col("n").sum()).alias("bp")).sort("lat")
    fig, ax = plt.subplots(figsize=(9, 5.2), dpi=200)
    _style(ax)
    lab = {"bybit": "바이빗", "okx": "OKX", "gate": "Gate (2군)", "mexc": "MEXC (2군)"}
    for v, c in (("bybit", S1), ("okx", S2), ("gate", S3), ("mexc", "#f2a600")):
        x = a.filter(pl.col("venue") == v)
        xs, ys = x["lat"].to_list(), x["bp"].to_list()
        ax.plot(xs, ys, color=c, lw=2, marker="o", ms=8, markeredgecolor="white", markeredgewidth=2)
        ax.annotate(lab[v], (xs[-1], ys[-1]), xytext=(8, {"okx": 7, "bybit": -7}.get(v, 0)), textcoords="offset points", va="center", color=TXT, fontsize=11)
    ax.set_xticks([0, 100, 300, 1000], ["0ms", "100ms", "300ms", "1초"])
    ax.set_xlim(-40, 1250)
    ax.set_ylabel("거래 1건당 순손익 (bp)", color=SUB)
    ax.set_title("2군 거래소·신규 고변동 코인도 0.3초면 모든 거래소에서 손실", loc="left", color=TXT, fontsize=15, fontweight="bold", pad=26)
    ax.text(0, 1.02, "확인 검정 · Tardis 호가 · 2025-01~2026-11 매월 1일(23일) · 규칙으로 고른 코인 151종 · 양쪽 시장가 · VIP0",
            transform=ax.transAxes, color=SUB, fontsize=10, va="bottom")
    fig.tight_layout()
    fig.savefig("results/fig_xex_tardis.png", facecolor="white")
