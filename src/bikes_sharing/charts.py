"""One function per chart. Each returns a Plotly figure (or None if not enough data)."""
from __future__ import annotations

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from .data import DOW_NAMES, MONTH_ORDER, SEASON_ORDER, WEATHER3_ORDER

TEMPLATE = "plotly_white"
PERIOD_ORDER = ["Morning rush (7-9)", "Midday (11-14)", "Evening rush (16-19)", "Night (22-5)"]


def _style(fig: go.Figure, title: str, x: str | None = None, y: str | None = None) -> go.Figure:
    fig.update_layout(title=title, template=TEMPLATE, margin=dict(l=10, r=10, t=50, b=10),
                      legend_title_text="")
    if x:
        fig.update_xaxes(title=x)
    if y:
        fig.update_yaxes(title=y)
    return fig


# ---------- Daily rhythm ----------
def hourly_profile(df):
    s = df.groupby("hr")["cnt"].mean().reset_index()
    fig = px.bar(s, x="hr", y="cnt")
    fig.update_xaxes(dtick=1)
    return _style(fig, "Average rentals by hour of day", "Hour", "Avg rentals")


def profile_by_kind(df, col="day_kind"):
    p = df.groupby([col, "hr"])["cnt"].mean().reset_index()
    fig = px.line(p, x="hr", y="cnt", color=col, markers=True)
    fig.update_xaxes(dtick=2)
    return _style(fig, "Hourly profile by day type", "Hour", "Avg rentals")


def weekday_hour_heatmap(df):
    hm = df.pivot_table(index="day_name", columns="hr", values="cnt", aggfunc="mean")
    hm = hm.reindex([d for d in DOW_NAMES if d in hm.index])
    fig = px.imshow(hm, aspect="auto", color_continuous_scale="Viridis",
                    labels=dict(x="Hour", y="Weekday", color="Avg rentals"))
    fig.update_xaxes(dtick=1)
    return _style(fig, "Average rentals by weekday and hour")


# ---------- Casual vs registered ----------
def users_by_hour(df):
    g = df.groupby(["day_type", "hr"])[["casual", "registered"]].mean().reset_index()
    g = g.melt(id_vars=["day_type", "hr"], var_name="user", value_name="rentals")
    fig = px.line(g, x="hr", y="rentals", color="user", facet_col="day_type", markers=True)
    fig.update_xaxes(dtick=4)
    fig.for_each_annotation(lambda a: a.update(text=a.text.split("=")[-1]))
    return _style(fig, "Casual vs registered by hour", "Hour", "Avg rentals")


def user_share_pie(df):
    t = df[["casual", "registered"]].sum().reset_index()
    t.columns = ["user", "rentals"]
    fig = px.pie(t, names="user", values="rentals", hole=0.5)
    return _style(fig, "Share of total rentals")


def users_growth_by_hour(df):
    if df["year"].nunique() < 2:
        return None
    g = df.groupby(["year", "hr"])[["casual", "registered"]].mean().unstack("year")
    out = pd.DataFrame({u: (g[u][2012] / g[u][2011] - 1) * 100 for u in ["casual", "registered"]})
    out = out.reset_index().melt("hr", var_name="user", value_name="growth")
    fig = px.line(out, x="hr", y="growth", color="user", markers=True)
    fig.add_hline(y=0, line_width=1, line_color="gray")
    fig.update_xaxes(dtick=2)
    return _style(fig, "Growth 2012 vs 2011 by hour and user type", "Hour", "% growth")


# ---------- Weather ----------
def weather_drop_by_user(df):
    w = df.groupby("weather3")[["casual", "registered", "cnt"]].mean()
    w = w.reindex([x for x in WEATHER3_ORDER if x in w.index])
    if "clear" not in w.index or len(w) < 2:
        return None
    d = (w / w.loc["clear"] - 1).drop(index="clear") * 100
    d = d.reset_index().melt("weather3", var_name="user", value_name="change")
    fig = px.bar(d, x="weather3", y="change", color="user", barmode="group")
    return _style(fig, "Change in rentals vs clear weather", "Weather", "% change")


def weather_by_hour(df, working_only=True):
    d = df[df["workingday"] == 1] if working_only else df
    p = d.groupby(["weather3", "hr"])["cnt"].mean().reset_index()
    fig = px.line(p, x="hr", y="cnt", color="weather3", markers=True,
                  category_orders={"weather3": WEATHER3_ORDER})
    fig.update_xaxes(dtick=2)
    return _style(fig, "Hourly rentals by weather (working days)", "Hour", "Avg rentals")


def temp_bins(df):
    b = pd.cut(df["temp_c"], [0, 10, 20, 30, 45], labels=["0-10", "10-20", "20-30", "30+"])
    s = df.groupby(b, observed=True)["cnt"].mean().reset_index()
    s.columns = ["temp_c", "cnt"]
    fig = px.bar(s, x="temp_c", y="cnt")
    return _style(fig, "Average rentals by temperature band", "Temperature (°C)", "Avg rentals")


def rush_resilience(df):
    wd = df[(df["workingday"] == 1) & (df["period"] != "Other")]
    t = wd.pivot_table(index="period", columns="weather3", values="cnt", aggfunc="mean")
    if "clear" not in t.columns or t.shape[1] < 2:
        return None
    d = (t.div(t["clear"], axis=0) - 1).drop(columns="clear") * 100
    d = d.reindex([p for p in PERIOD_ORDER if p in d.index]).reset_index()
    d = d.melt("period", var_name="weather", value_name="change")
    fig = px.bar(d, x="period", y="change", color="weather", barmode="group")
    return _style(fig, "Working days: drop vs clear weather by period", "", "% change")


# ---------- Seasonality & growth ----------
def monthly_by_year(df):
    m = df.groupby(["year", "month_name"])["cnt"].mean().reset_index()
    fig = px.line(m, x="month_name", y="cnt", color=m["year"].astype(str), markers=True,
                  category_orders={"month_name": MONTH_ORDER})
    return _style(fig, "Average hourly rentals by month", "Month", "Avg rentals")


def season_bar(df):
    s = df.groupby("season_name")["cnt"].mean().reindex(SEASON_ORDER).dropna().reset_index()
    fig = px.bar(s, x="season_name", y="cnt")
    return _style(fig, "Average hourly rentals by season", "Season", "Avg rentals")


def hour_month_heatmap(df):
    h = df.pivot_table(index="hr", columns="month_name", values="cnt", aggfunc="mean")
    h = h[[m for m in MONTH_ORDER if m in h.columns]]
    fig = px.imshow(h, aspect="auto", color_continuous_scale="Viridis",
                    labels=dict(x="Month", y="Hour", color="Avg rentals"))
    fig.update_yaxes(dtick=2)
    return _style(fig, "Season and time of day together")


# ---------- Peak hours & holidays ----------
def peak_hours(df, n=5):
    share = (df.groupby("hr")["cnt"].sum() / df["cnt"].sum()).sort_values(ascending=False)
    top = share.head(n).reset_index()
    top.columns = ["hr", "share"]
    top["hr"] = top["hr"].astype(str) + ":00"
    top["share"] *= 100
    fig = px.bar(top, x="hr", y="share", text=top["share"].round(1).astype(str) + "%")
    fig.update_xaxes(type="category")
    return _style(fig, f"Top {n} hours by share of all rentals", "Hour", "% of rentals")


# ---------- Data quality & extremes ----------
def missing_by_hour(missing: pd.DataFrame):
    s = missing["hr"].value_counts().reindex(range(24), fill_value=0).reset_index()
    s.columns = ["hr", "missing"]
    fig = px.bar(s, x="hr", y="missing", color_discrete_sequence=["#d62728"])
    fig.update_xaxes(dtick=1)
    return _style(fig, "Missing rows by hour of day", "Hour", "Missing rows")


def daily_totals(df):
    d = df.groupby("dteday")["cnt"].sum().reset_index()
    fig = px.line(d, x="dteday", y="cnt")
    return _style(fig, "Daily total rentals", "", "Rentals per day")


def extreme_days(df, n=5):
    daily = df.groupby("dteday").agg(
        rentals=("cnt", "sum"), temp_c=("temp_c", "mean"), wind=("wind", "max"),
        worst_weather=("weathersit", "max"), workingday=("workingday", "first")).round(1)
    return daily.nsmallest(n, "rentals"), daily.nlargest(n, "rentals")
