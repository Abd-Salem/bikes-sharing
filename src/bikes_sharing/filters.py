"""Sidebar filters that drive every chart."""
from __future__ import annotations

import pandas as pd
import streamlit as st

from .data import DAY_TYPES, SEASON_ORDER


def apply_filters(df: pd.DataFrame, years, seasons, day_types) -> pd.DataFrame:
    mask = (
        df["year"].isin(years)
        & df["season_name"].isin(seasons)
        & df["day_type"].isin(day_types)
    )
    return df[mask]


def sidebar_filters(df: pd.DataFrame) -> pd.DataFrame:
    st.sidebar.header("Filters")
    years = st.sidebar.multiselect(
        "Year", sorted(df["year"].unique()), default=sorted(df["year"].unique()))
    seasons = st.sidebar.multiselect("Season", SEASON_ORDER, default=SEASON_ORDER)
    day_types = st.sidebar.multiselect("Day type", DAY_TYPES, default=DAY_TYPES)
    st.sidebar.caption(
        "Filters apply to every chart except the data-quality audit, "
        "which always uses the full dataset.")
    return apply_filters(df, years, seasons, day_types)
