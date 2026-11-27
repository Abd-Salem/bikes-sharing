"""Loading, cleaning and feature engineering (same steps as the notebook)."""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

SEASONS = {1: "winter", 2: "spring", 3: "summer", 4: "fall"}
WEATHER = {1: "clear", 2: "mist", 3: "light rain/snow", 4: "heavy rain/snow"}
WEATHER3 = {1: "clear", 2: "mist", 3: "rain/snow"}  # heavy rain/snow (3 rows) merged
WEATHER3_ORDER = ["clear", "mist", "rain/snow"]
MONTHS = {1: "Jan", 2: "Feb", 3: "Mar", 4: "Apr", 5: "May", 6: "Jun",
          7: "Jul", 8: "Aug", 9: "Sep", 10: "Oct", 11: "Nov", 12: "Dec"}
MONTH_ORDER = list(MONTHS.values())
DOW_NAMES = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
SEASON_ORDER = ["winter", "spring", "summer", "fall"]
DAY_TYPES = ["working day", "non-working day"]


def load_raw(path: str | Path) -> pd.DataFrame:
    return pd.read_csv(path, parse_dates=["dteday"])


def _period(hr: int) -> str:
    if hr in (7, 8, 9):
        return "Morning rush (7-9)"
    if hr in (16, 17, 18, 19):
        return "Evening rush (16-19)"
    if 11 <= hr <= 14:
        return "Midday (11-14)"
    if hr >= 22 or hr <= 5:
        return "Night (22-5)"
    return "Other"


def clean(raw: pd.DataFrame) -> pd.DataFrame:
    df = raw.copy()
    df["season_name"] = df["season"].map(SEASONS)
    df["weather"] = df["weathersit"].map(WEATHER)
    df["weather3"] = df["weathersit"].clip(upper=3).map(WEATHER3)
    df["year"] = df["yr"].map({0: 2011, 1: 2012})
    df["month_name"] = df["mnth"].map(MONTHS)
    df["dow"] = df["dteday"].dt.dayofweek  # Mon=0 ... Sun=6
    df["day_name"] = df["dow"].map(dict(enumerate(DOW_NAMES)))
    df["day_type"] = np.where(df["workingday"] == 1, "working day", "non-working day")
    df["day_kind"] = np.where(
        df["holiday"] == 1, "holiday",
        np.where(df["workingday"] == 1, "working day", "weekend"))
    df["period"] = df["hr"].map(_period)

    # values are normalized in the dataset: convert back to real units
    df["temp_c"] = df["temp"] * 41
    df["hum_pct"] = df["hum"] * 100
    df["wind"] = df["windspeed"] * 67

    # 0% humidity is implausible: treat as missing and interpolate
    df["hum_pct"] = df["hum_pct"].replace(0, np.nan).interpolate()
    return df


def load_data(path: str | Path) -> pd.DataFrame:
    return clean(load_raw(path))


def missing_hours(df: pd.DataFrame) -> pd.DataFrame:
    """Hours absent from the file (almost certainly hours with zero rentals)."""
    days = pd.date_range(df["dteday"].min(), df["dteday"].max(), freq="D")
    expected = pd.MultiIndex.from_product([days, range(24)], names=["dteday", "hr"])
    present = pd.MultiIndex.from_frame(df[["dteday", "hr"]])
    return expected.difference(present).to_frame(index=False)
