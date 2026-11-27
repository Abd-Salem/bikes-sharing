"""Numbers behind the one-line findings shown under each chart."""
from __future__ import annotations

import pandas as pd


def kpis(df: pd.DataFrame) -> dict:
    by_hr = df.groupby("hr")["cnt"].mean()
    return {
        "total": int(df["cnt"].sum()),
        "avg_hour": df["cnt"].mean(),
        "registered_share": df["registered"].sum() / df["cnt"].sum(),
        "peak_hour": int(by_hr.idxmax()),
        "peak_value": by_hr.max(),
    }


def rhythm_caption(df) -> str:
    p = df.groupby(["day_type", "hr"])["cnt"].mean()
    parts = []
    for kind in ("working day", "non-working day"):
        if kind in p.index.get_level_values(0):
            s = p.loc[kind]
            parts.append(f"{kind}s peak at {int(s.idxmax())}:00 (about {s.max():.0f} rentals/hour)")
    return "; ".join(parts).capitalize() + "." if parts else ""


def users_caption(df) -> str:
    share = df[["casual", "registered"]].sum() / df["cnt"].sum()
    return (f"Registered riders make up {share['registered']:.0%} of rentals and casual riders "
            f"{share['casual']:.0%}. Registered riders drive the commute peaks; casual riders "
            f"ride mostly at midday on non-working days.")


def weather_caption(df) -> str:
    w = df.groupby("weather3")["cnt"].mean()
    if "clear" not in w.index:
        return ""
    bits = [f"{k}: {w[k] / w['clear'] - 1:+.0%}" for k in ("mist", "rain/snow") if k in w.index]
    return ("Versus clear weather (" + f"{w['clear']:.0f} rentals/hour), " + ", ".join(bits) +
            ". Casual riders are about twice as sensitive as registered riders.")


def growth_caption(df) -> str:
    if df["year"].nunique() < 2:
        return "Select both years in the sidebar to see year-over-year growth."
    y = df.groupby("year")["cnt"].mean()
    return (f"Average hourly rentals grew {y[2012] / y[2011] - 1:.0%} "
            f"({y[2011]:.1f} to {y[2012]:.1f}). Early-2011 months are inflated by the system ramp-up.")


def peak_caption(df, n) -> str:
    share = (df.groupby("hr")["cnt"].sum() / df["cnt"].sum()).sort_values(ascending=False)
    return f"The top {n} hours carry {share.head(n).sum():.1%} of all rentals."


def holiday_caption(df) -> str:
    p = df.pivot_table(index="hr", columns="day_kind", values="cnt", aggfunc="mean")
    if "holiday" not in p.columns:
        return ""
    corr = p.corr()["holiday"].drop("holiday")
    daily = df.groupby(["dteday", "day_kind"])["cnt"].sum().groupby("day_kind").mean()
    txt = "Holiday hourly profile correlation: " + ", ".join(f"{k} {v:.2f}" for k, v in corr.items())
    txt += ". Average rentals per day: " + ", ".join(f"{k} {v:,.0f}" for k, v in daily.items())
    return txt + f" (only {df.loc[df['day_kind'] == 'holiday', 'dteday'].nunique()} holiday days)."
