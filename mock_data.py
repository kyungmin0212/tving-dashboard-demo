"""
데모용 합성(가짜) 데이터 생성.

실제 TVING 클라이언트 데이터를 전혀 사용하지 않고, 대시보드가 기대하는 것과
동일한 컬럼 구조를 랜덤 값으로 채워 만든 목업 데이터입니다.
"""
import datetime

import numpy as np
import pandas as pd

SEGMENTS = ["상시_SA", "상시_BSA", "상시_구글", "상시_ASA"]
MEDIA = ["네이버", "구글"]
KEYWORDS = ["티빙", "티빙 요금제", "티빙 무료체험", "온리원", "예능 정주행"]

NUMERIC_COLS = [
    "Impression", "Click", "CPM", "CTR", "CPC", "Cost",
    "앱설치", "CVR_앱설치", "CPI_앱설치", "통합구매", "CVR_통합구매", "CPA_통합구매",
]


def _seeded_rng(date: datetime.date, segment: str) -> np.random.Generator:
    seed = hash((date.isoformat(), segment)) % (2**32)
    return np.random.default_rng(seed)


def get_segment_totals(date: datetime.date) -> pd.DataFrame:
    """실제 sheet_parser.get_segment_totals()와 동일한 형태의 DataFrame을 합성 데이터로 생성."""
    rows = []
    for seg in SEGMENTS:
        rng = _seeded_rng(date, seg)
        impression = int(rng.uniform(50000, 300000))
        click = int(impression * rng.uniform(0.01, 0.03))
        cost = int(click * rng.uniform(150, 400))
        install = int(click * rng.uniform(0.05, 0.15))
        purchase = int(install * rng.uniform(0.2, 0.5))
        row = {
            "segment": seg, "subgroup": "총계", "is_total": True, "grand_total": False,
            "Impression": impression, "Click": click,
            "CPM": round(cost / impression * 1000, 1) if impression else None,
            "CTR": round(click / impression, 4) if impression else None,
            "CPC": round(cost / click, 1) if click else None,
            "Cost": cost,
            "앱설치": install,
            "CVR_앱설치": round(install / click, 4) if click else None,
            "CPI_앱설치": round(cost / install, 1) if install else None,
            "통합구매": purchase,
            "CVR_통합구매": round(purchase / install, 4) if install else None,
            "CPA_통합구매": round(cost / purchase, 1) if purchase else None,
        }
        rows.append(row)

    total = {"segment": "전체", "subgroup": "총계", "is_total": False, "grand_total": True}
    for col in NUMERIC_COLS:
        total[col] = sum(r[col] for r in rows if r[col] is not None)
    rows.append(total)

    return pd.DataFrame(rows)


def get_keyword_df(as_of: datetime.date) -> pd.DataFrame:
    """실제 keyword_reader.load_raw()와 동일한 형태의 DataFrame을 합성 데이터로 생성."""
    rng = _seeded_rng(as_of, "keyword")
    records = []
    for media in MEDIA:
        for kw in KEYWORDS:
            impressions = int(rng.uniform(1000, 20000))
            clicks = int(impressions * rng.uniform(0.01, 0.05))
            cost = int(clicks * rng.uniform(200, 500))
            subscribe = int(clicks * rng.uniform(0.02, 0.1))
            records.append({
                "media": media, "device": rng.choice(["PC", "MO"]),
                "date": pd.Timestamp(as_of),
                "utm_campaign": f"{media}_CMP_01_일반KW",
                "utm_content": "TXT_일반_v1",
                "keyword": kw,
                "impressions": impressions, "clicks": clicks, "cost": cost,
                "rank_sum": round(rng.uniform(1, 5) * clicks, 1),
                "af_install": int(clicks * rng.uniform(0.05, 0.15)),
                "af_signup": int(clicks * rng.uniform(0.05, 0.15)),
                "af_subscribe": subscribe,
                "af_reengage": int(clicks * rng.uniform(0.01, 0.05)),
                "amp_signup": int(clicks * rng.uniform(0.05, 0.15)),
                "amp_subscribe": subscribe,
            })
    return pd.DataFrame(records)


def aggregate(df: pd.DataFrame, group_cols: list[str]) -> pd.DataFrame:
    agg = df.groupby(group_cols, as_index=False).agg(
        impressions=("impressions", "sum"),
        clicks=("clicks", "sum"),
        cost=("cost", "sum"),
        purchase=("af_subscribe", "sum"),
    )
    agg["ctr"] = (agg["clicks"] / agg["impressions"]).round(4)
    agg["cpa"] = (agg["cost"] / agg["purchase"]).round(0)
    return agg


def get_available_dates() -> list[datetime.date]:
    today = datetime.date(2026, 7, 16)
    return [today - datetime.timedelta(days=i) for i in range(14)]
