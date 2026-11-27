"""Bike sharing: hourly demand analysis (Streamlit dashboard, analysis only)."""
import sys
from pathlib import Path

ROOT = Path(__file__).parent
sys.path.insert(0, str(ROOT / "src"))  # works locally and on Streamlit Cloud without installing the package

import streamlit as st  # noqa: E402

from bikes_sharing import charts, stats  # noqa: E402
from bikes_sharing.data import load_data, missing_hours  # noqa: E402
from bikes_sharing.filters import sidebar_filters  # noqa: E402

st.set_page_config(page_title="Bike Sharing: Hourly Demand", page_icon="🚲", layout="wide")


@st.cache_data
def get_data():
    return load_data(ROOT / "data" / "hour.csv")


def show(fig, caption=None):
    if fig is None:
        st.info("Not enough data for this chart with the current filters.")
        return
    st.plotly_chart(fig, width="stretch")
    if caption:
        st.caption(caption)


full = get_data()
df = sidebar_filters(full)

st.title("🚲 Bike Sharing: Hourly Demand Analysis")
st.markdown("When, who and why people rent bikes. Data: UCI Bike Sharing Dataset "
            "(Washington D.C., 2011 to 2012, 17,379 hourly records).")

if df.empty:
    st.warning("No data for these filters. Select at least one option in each filter.")
    st.stop()

k = stats.kpis(df)
c1, c2, c3, c4 = st.columns(4)
c1.metric("Total rentals", f"{k['total']:,}")
c2.metric("Avg rentals per hour", f"{k['avg_hour']:.0f}")
c3.metric("Registered share", f"{k['registered_share']:.0%}")
c4.metric("Busiest hour", f"{k['peak_hour']}:00", f"{k['peak_value']:.0f} rentals/hr", delta_color="off")

tabs = st.tabs(["Daily rhythm", "Casual vs registered", "Weather", "Seasonality & growth",
                "Peak hours & holidays", "Data quality & extremes"])

with tabs[0]:
    st.subheader("When do people ride?")
    a, b = st.columns(2)
    with a:
        show(charts.hourly_profile(df))
    with b:
        show(charts.profile_by_kind(df, "day_type"), stats.rhythm_caption(df))
    show(charts.weekday_hour_heatmap(df),
         "Tuesday to Thursday have the strongest commute peaks; weekends show a broad midday plateau.")

with tabs[1]:
    st.subheader("Who rides?")
    a, b = st.columns([2, 1])
    with a:
        show(charts.users_by_hour(df), stats.users_caption(df))
    with b:
        show(charts.user_share_pie(df))
    show(charts.users_growth_by_hour(df),
         "Registered growth is broad across hours; casual growth is concentrated between 10:00 and 17:00.")

with tabs[2]:
    st.subheader("How much does weather matter?")
    a, b = st.columns(2)
    with a:
        show(charts.weather_drop_by_user(df), stats.weather_caption(df))
    with b:
        show(charts.temp_bins(df), "Demand rises with temperature and flattens in the warm range.")
    a, b = st.columns(2)
    with a:
        show(charts.weather_by_hour(df))
    with b:
        show(charts.rush_resilience(df),
             "Rain/snow cuts rush-hour demand somewhat less than midday and night, but not by much.")
    st.caption("Heavy rain/snow has only 3 hourly records, so it is merged into rain/snow.")

with tabs[3]:
    st.subheader("Seasonality and growth")
    a, b = st.columns([2, 1])
    with a:
        show(charts.monthly_by_year(df), stats.growth_caption(df))
    with b:
        show(charts.season_bar(df))
    show(charts.hour_month_heatmap(df))

with tabs[4]:
    st.subheader("How concentrated is demand?")
    n = st.slider("Number of top hours", 3, 10, 5)
    show(charts.peak_hours(df, n), stats.peak_caption(df, n))
    st.subheader("Do holidays look like weekends or weekdays?")
    show(charts.profile_by_kind(df, "day_kind"), stats.holiday_caption(df))

with tabs[5]:
    st.subheader("Data quality (full dataset)")
    miss = missing_hours(full)
    st.markdown(f"**{len(miss)} hourly rows are missing** across {miss['dteday'].nunique()} days. "
                "They are almost certainly hours with zero rentals, mostly between 02:00 and 05:00, "
                "so night averages are inflated by at most about 5%. Peak-hour averages are unaffected.")
    show(charts.missing_by_hour(miss))
    st.subheader("Extreme days (filtered data)")
    show(charts.daily_totals(df))
    low, high = charts.extreme_days(df)
    a, b = st.columns(2)
    a.markdown("**Lowest days**"); a.dataframe(low)
    b.markdown("**Highest days**"); b.dataframe(high)
    st.caption("The lowest day, 2012-10-29 (22 rentals), matches Hurricane Sandy: a real event, not a data error.")

st.divider()
st.caption("Analysis only, no predictive modeling. Source code and notebook are in the GitHub repo.")
