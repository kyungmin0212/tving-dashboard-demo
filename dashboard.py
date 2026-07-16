"""
TVING 데일리 코멘트 대시보드 — 데모 버전 (합성 데이터만 사용, 실제 클라이언트 데이터 없음)

실행:
    streamlit run dashboard.py
"""
import datetime

import pandas as pd
import plotly.express as px
import streamlit as st

import mock_data

st.set_page_config(page_title="TVING 데일리 코멘트 대시보드 (데모)", layout="wide")

ORANGE_SEQUENCE = ["#FF6600", "#FF8C1A", "#FFB347", "#FF4500", "#FFA07A", "#FF7F00"]
px.defaults.color_discrete_sequence = ORANGE_SEQUENCE
px.defaults.template = "plotly_dark"


def pct_change(curr, prev):
    if prev in (0, None) or pd.isna(prev):
        return None
    return (curr - prev) / prev


def fmt_pct(v):
    if v is None or pd.isna(v):
        return "N/A"
    return f"{v * 100:+.1f}%"


def fmt_num(v):
    if v is None or pd.isna(v):
        return "N/A"
    return f"{v:,.0f}"


st.title("📺 TVING 데일리 코멘트 대시보드 — 데모")
st.info(
    "⚠️ 이 페이지는 실제 광고 성과 데이터를 사용하지 않는 **데모 버전**입니다. "
    "모든 수치는 랜덤으로 생성된 합성 데이터이며, 실제 캠페인 성과와 무관합니다.",
    icon="⚠️",
)

available_dates = mock_data.get_available_dates()
selected_date = st.selectbox("기준일 (전일 데이터가 표시된 탭)", available_dates, index=0)
prev_day_date = selected_date - datetime.timedelta(days=1)
prev_week_date = selected_date - datetime.timedelta(days=7)

today_df = mock_data.get_segment_totals(prev_day_date)
prev_day_df = mock_data.get_segment_totals(prev_day_date - datetime.timedelta(days=1))
prev_week_df = mock_data.get_segment_totals(prev_week_date - datetime.timedelta(days=1))

segments = [s for s in today_df["segment"].tolist() if s != "전체"]

keyword_df = mock_data.get_keyword_df(prev_day_date)
st.caption(f"키워드 리포트 (데모): 기준일 {prev_day_date}")

tabs = st.tabs(segments)

for seg_name, tab in zip(segments, tabs):
    with tab:
        row_today = today_df[today_df["segment"] == seg_name].iloc[0]
        row_prev_day = prev_day_df[prev_day_df["segment"] == seg_name].iloc[0]
        row_prev_week = prev_week_df[prev_week_df["segment"] == seg_name].iloc[0]

        st.subheader(f"{seg_name} — 개요 (전일: {prev_day_date})")
        metrics = ["Impression", "Click", "Cost", "앱설치", "통합구매", "CPA_통합구매"]
        cols = st.columns(len(metrics))
        for col, metric in zip(cols, metrics):
            curr = row_today[metric]
            delta = fmt_pct(pct_change(curr, row_prev_day[metric]))
            col.metric(metric, fmt_num(curr), delta)

        st.caption(
            f"전주 동요일({prev_week_date}) 대비: 비용 {fmt_pct(pct_change(row_today['Cost'], row_prev_week['Cost']))}, "
            f"통합구매 {fmt_pct(pct_change(row_today['통합구매'], row_prev_week['통합구매']))}"
        )

        compare_df = pd.DataFrame({
            "구분": ["전주 동요일", "전전일", "전일"],
            "날짜": [prev_week_date, prev_day_date - datetime.timedelta(days=1), prev_day_date],
            "Cost": [row_prev_week["Cost"], row_prev_day["Cost"], row_today["Cost"]],
            "통합구매": [row_prev_week["통합구매"], row_prev_day["통합구매"], row_today["통합구매"]],
        })
        fig = px.bar(compare_df, x="구분", y=["Cost", "통합구매"], barmode="group", title=f"{seg_name} 비용/구매 비교 (데모 데이터)")
        st.plotly_chart(fig, use_container_width=True)

        st.divider()

        st.subheader("키워드 상세 (데모)")
        media_options = sorted(keyword_df["media"].unique().tolist())
        sel_media = st.multiselect(f"매체 필터 ({seg_name})", media_options, default=media_options, key=f"media_{seg_name}")
        scoped = keyword_df[keyword_df["media"].isin(sel_media)] if sel_media else keyword_df
        agg = mock_data.aggregate(scoped, ["media", "utm_campaign", "keyword"])
        st.dataframe(agg.sort_values("cost", ascending=False), use_container_width=True)

        st.divider()

        st.subheader("코멘트 초안 (데모)")
        cost_val = row_today["Cost"]
        purchase_val = row_today["통합구매"]
        cpa_val = row_today["CPA_통합구매"]
        cost_change_day = fmt_pct(pct_change(cost_val, row_prev_day["Cost"]))
        cost_change_week = fmt_pct(pct_change(cost_val, row_prev_week["Cost"]))

        draft = (
            f"- {seg_name}, \n"
            f"ㄴ \n"
            f"> \n"
            f"Total 전일 광고비 {fmt_num(cost_val)}원 소진, 통합구매 {fmt_num(purchase_val)}건, "
            f"CPA {fmt_num(cpa_val)}원 (직전일 대비 {cost_change_day}, 전주 동요일 대비 {cost_change_week})"
        )
        st.text_area(f"{seg_name} 코멘트 초안 (데모, 편집 가능)", value=draft, height=160, key=f"draft_{seg_name}")
