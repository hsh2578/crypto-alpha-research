"""data.binance.vision 아카이브: 목록 조회, 다운로드(체크섬 검증), zip→DataFrame 파싱.

규칙: 날짜를 추측하지 않고 S3 목록에 있는 파일만 받는다.
선물 캔들 CSV 는 헤더가 있고 현물은 없다 → 첫 줄 첫 글자가 숫자가 아니면 헤더.
"""
from __future__ import annotations

import hashlib
import io
import re
import time
import zipfile
from pathlib import Path

import polars as pl
import requests
import yaml

S3 = "https://s3-ap-northeast-1.amazonaws.com/data.binance.vision"
CDN = "https://data.binance.vision"
MARKET_PATH = {"um": "futures/um", "spot": "spot"}
DATASETS: dict = yaml.safe_load((Path(__file__).resolve().parents[1] / "config/datasets.yaml").read_text(encoding="utf-8"))

KLINE_COLS = ["ts", "open", "high", "low", "close", "volume", "close_ts",
              "quote_volume", "trades", "taker_buy_volume", "taker_buy_quote_volume"]
KLINE_TYPES = [pl.Int64, pl.Float64, pl.Float64, pl.Float64, pl.Float64, pl.Float64, pl.Int64,
               pl.Float64, pl.Int64, pl.Float64, pl.Float64]

_session = requests.Session()


class ChecksumError(Exception):
    pass


def _get(url: str, retries: int = 3) -> requests.Response:
    for i in range(retries):
        try:
            r = _session.get(url, timeout=60)
            if r.status_code == 404:
                raise FileNotFoundError(url)
            r.raise_for_status()
            return r
        except (requests.ConnectionError, requests.Timeout, requests.HTTPError) as e:
            if i == retries - 1:
                raise
            time.sleep(2 ** i)
    raise RuntimeError("unreachable")


def _list(prefix: str) -> tuple[list[str], list[str]]:
    """S3 ListObjects(v1) 로 prefix 아래 하위 폴더(CommonPrefixes)와 파일 키를 모두 모은다."""
    prefixes, keys, marker = [], [], None
    while True:
        url = f"{S3}?delimiter=/&prefix={prefix}" + (f"&marker={marker}" if marker else "")
        xml = _get(url).text
        prefixes += re.findall(r"<Prefix>([^<]+)</Prefix>", xml)[1:]  # 첫 Prefix 는 요청 자체
        keys += re.findall(r"<Key>([^<]+)</Key>", xml)
        if re.search(r"<IsTruncated>true</IsTruncated>", xml):
            m = re.search(r"<NextMarker>([^<]+)</NextMarker>", xml)
            marker = m.group(1) if m else (keys or prefixes)[-1]
        else:
            return prefixes, keys


def _base_prefix(market: str, kind: str, freq: str) -> str:
    return f"data/{MARKET_PATH[market]}/{freq}/{kind}/"


def list_symbols(market: str, kind: str, freq: str) -> list[str]:
    prefixes, _ = _list(_base_prefix(market, kind, freq))
    return [p.rstrip("/").rsplit("/", 1)[-1] for p in prefixes]


def list_files(market: str, kind: str, freq: str, symbol: str, interval: str | None) -> list[str]:
    prefix = _base_prefix(market, kind, freq) + symbol + "/" + (f"{interval}/" if interval else "")
    _, keys = _list(prefix)
    return [k for k in keys if k.endswith(".zip")]


def download(key: str) -> bytes:
    """CDN 에서 zip 을 받고 같은 키의 .CHECKSUM 과 sha256 을 대조한다."""
    body = _get(f"{CDN}/{key}").content
    try:
        expected = _get(f"{CDN}/{key}.CHECKSUM").text.split()[0]
    except FileNotFoundError:
        return body  # 체크섬 파일이 없는 옛 파일
    if hashlib.sha256(body).hexdigest() != expected:
        raise ChecksumError(key)
    return body


def _frame(raw_zip: bytes) -> pl.DataFrame:
    """zip 안의 CSV 를 전부 문자열 열로 읽는다(타입은 parse 에서 지정). 헤더 유무 자동 판별."""
    with zipfile.ZipFile(io.BytesIO(raw_zip)) as z:
        data = z.read(z.namelist()[0])
    has_header = not data[:1].isdigit()
    return pl.read_csv(io.BytesIO(data), has_header=has_header, infer_schema_length=0)


def _str_ts(col: str) -> pl.Expr:
    return (pl.col(col).str.strptime(pl.Datetime("ms"), "%Y-%m-%d %H:%M:%S")
            .dt.replace_time_zone("UTC").dt.epoch("ms").alias("ts"))


US_THRESHOLD = 10**14  # 이보다 크면 µs (2025년~ 현물 klines). ms 로는 서기 5138년


def _to_ms(col: str) -> pl.Expr:
    c = pl.col(col).cast(pl.Int64)
    return pl.when(c > US_THRESHOLD).then(c // 1000).otherwise(c).alias(col)


def aggregate_bookdepth(df: pl.DataFrame) -> pl.DataFrame:
    """25초 간격 원본(하루 34,560행·0.31MB, 전 종목 180GB)을 시간별·가격대별 평균으로 줄인다(하루 240행).
    E2 팩터(깊이 불균형 일평균, 1% 깊이/거래대금)는 일·시간 단위라 원본 해상도가 필요 없다. 멱등."""
    return (df.with_columns((pl.col("ts") // 3_600_000 * 3_600_000).alias("ts"))
              .group_by("ts", "pct").agg(pl.col("depth").mean(), pl.col("notional").mean())
              .sort("ts", "pct"))


def clean_metrics(df: pl.DataFrame) -> pl.DataFrame:
    """metrics 실파일 정리(11/17 BTC 도메인 검증에서 발견). scripts/clean_metrics.py 가 기존 파일에도 소급 적용.
    - 2020-09~2021-05 파일은 모든 행이 정확히 두 번 → ts 중복 제거
    - oi<=0 행(481행/24일): 미결제약정이 0일 수 없음 → oi·oi_value null (0 으로 두면 OI 변화율 ±100%)"""
    bad = pl.col("oi") <= 0
    return (df.unique(subset=["ts"], keep="first", maintain_order=True)
              .with_columns(pl.when(bad).then(None).otherwise(pl.col("oi")).alias("oi"),
                            pl.when(bad).then(None).otherwise(pl.col("oi_value")).alias("oi_value")))


def parse(dataset: str, raw_zip: bytes) -> pl.DataFrame:
    """모든 데이터셋: ts 는 UTC epoch ms, ts 오름차순 정렬. 실파일 특성은 각 분기 주석 참고."""
    kind = DATASETS[dataset]["kind"]
    df = _frame(raw_zip)
    if kind in ("klines", "markPriceKlines", "indexPriceKlines", "premiumIndexKlines"):
        df = df.select(df.columns[:11])
        df.columns = KLINE_COLS
        out = df.select([pl.col(c).cast(t) for c, t in zip(KLINE_COLS, KLINE_TYPES)])
        out = out.with_columns(_to_ms("ts"), _to_ms("close_ts"))
    elif kind == "fundingRate":
        df.columns = ["ts", "interval_hours", "funding_rate"]
        # 실파일 calc_time 은 정시에서 몇 ms 어긋남(…200001 등) → 시 단위로 내려 REST·패널 조인 키와 맞춘다
        out = df.select((pl.col("ts").cast(pl.Int64) // 3_600_000 * 3_600_000).alias("ts"),
                        pl.col("interval_hours").cast(pl.Int16), pl.col("funding_rate").cast(pl.Float64))
    elif kind == "metrics":
        df.columns = ["create_time", "symbol", "oi", "oi_value", "top_ls_account",
                      "top_ls_position", "global_ls_account", "taker_ls_vol"]
        num = ["oi", "oi_value", "top_ls_account", "top_ls_position", "global_ls_account", "taker_ls_vol"]
        # 저유동 종목(1000BTTCUSDT 2022 등)은 L/S 비율이 따옴표 빈 문자열 "" → null 로 둔다(0 채우기 금지)
        out = clean_metrics(df.select(_str_ts("create_time"), *[pl.col(c).replace("", None).cast(pl.Float64) for c in num]))
    elif kind == "bookDepth":
        df.columns = ["timestamp", "pct", "depth", "notional"]
        # percentage 는 "-5.00", "-0.20" 같은 소수 문자열 (±0.2/0.4/0.6/0.8/1~5%)
        out = aggregate_bookdepth(df.select(_str_ts("timestamp"), pl.col("pct").cast(pl.Float64),
                                            pl.col("depth").cast(pl.Float64), pl.col("notional").cast(pl.Float64)))
    elif kind == "aggTrades":
        df.columns = ["agg_id", "price", "qty", "first_id", "last_id", "ts", "is_buyer_maker"]
        out = df.select(pl.col("agg_id").cast(pl.Int64), pl.col("price").cast(pl.Float64),
                        pl.col("qty").cast(pl.Float64), pl.col("first_id").cast(pl.Int64),
                        pl.col("last_id").cast(pl.Int64), pl.col("ts").cast(pl.Int64),
                        pl.col("is_buyer_maker").str.to_lowercase() == "true")
    else:
        raise ValueError(f"unknown kind {kind}")
    return out.sort("ts", maintain_order=True)  # metrics 실파일은 행 순서가 뒤섞여 있음


def partition_for(dataset: str, key: str) -> dict[str, str]:
    name = key.rsplit("/", 1)[-1].removesuffix(".zip")
    m = re.match(r"(?P<symbol>.+?)-(?:[^-]+-)?(?P<date>\d{4}-\d{2}(?:-\d{2})?)$", name)
    if not m:
        raise ValueError(key)
    symbol, date = m.group("symbol"), m.group("date")
    if DATASETS[dataset]["freq"] == "daily":
        return {"symbol": symbol, "date": date}
    y, mo = date.split("-")[:2]
    return {"symbol": symbol, "year": y, "month": mo}
