# Bike Sharing: Hourly Demand Analysis

An interactive dashboard and notebook that explain when, who and why people rent bikes, using 17,379 hourly records from the UCI Bike Sharing Dataset (Washington D.C., 2011 to 2012). This is an analysis project, with no predictive modeling.

**Live app:** [https://your-app-name.streamlit.app](https://bikes-sharing-dfcfgscrqetj7nz24xxhsu.streamlit.app/)

## Key numbers

| Metric | Value |
|---|---|
| Total rentals | 3.29 million over 731 days |
| Average demand | 189 rentals per hour |
| Busiest hour | 17:00, about 461 rentals per hour |
| Demand concentration | The top 5 hours hold 41% of all rentals |
| User mix | 81% registered, 19% casual |
| Growth, 2011 to 2012 | +63% average hourly rentals (143.8 to 234.7) |
| Seasonal gap | Summer 236 vs winter 111 rentals per hour |
| Weather impact | Mist -14%, rain/snow -46% versus clear weather |

## Main findings

- **Commuting drives demand.** Working days have two peaks (08:00 and 17:00). Non-working days have one midday peak at 13:00.
- **Registered and casual users behave differently.** Registered riders drive the commute peaks. Casual riders ride mostly at midday on non-working days.
- **Weather hits leisure riders harder.** In light rain/snow, casual rentals drop 60% versus 42% for registered riders.
- **Growth was led by registered riders.** They grew 67% versus 49% for casual riders. Casual growth is concentrated between 10:00 and 17:00.
- **Holidays behave like weekends.** Their hourly profile correlates 0.96 with weekends, and they are about 15% quieter.
- **Rush hours are slightly more resilient.** Rain/snow cuts rush-hour demand by 44% to 47%, versus 51% to 56% at midday and night.
- **The lowest day is a real event.** 2012-10-29 had only 22 rentals and matches Hurricane Sandy.

## What the app shows

The sidebar filters (year, season, day type) update every chart and the KPI row at the top.

| Tab | What it shows |
|---|---|
| Daily rhythm | Average rentals by hour, hourly profile for working vs non-working days, and a weekday by hour heatmap |
| Casual vs registered | Hourly profile by user type, share of total rentals, and growth by hour for each user type |
| Weather | Change in rentals by weather and user type, rentals by temperature band, hourly rentals by weather, and rush-hour resilience |
| Seasonality and growth | Monthly rentals for 2011 vs 2012, rentals by season, and an hour by month heatmap |
| Peak hours and holidays | Share of rentals in the top N hours (adjustable slider) and holiday vs weekend vs working day profiles |
| Data quality and extremes | Missing-hours audit, daily totals, and the lowest and highest days |

Each chart has a short caption with the key number, computed from the filtered data.

## Project structure

```
bikes-sharing/
├── app.py                     Streamlit entry point
├── pyproject.toml
├── .streamlit/config.toml     Theme and server settings
├── data/hour.csv              UCI hourly dataset
├── notebooks/
│   └── bike_sharing_hourly_analysis.ipynb   Full exploration (13 questions with insights)
└── src/bikes_sharing/
    ├── data.py                Loading, cleaning, feature engineering
    ├── filters.py             Sidebar filters
    ├── charts.py              Plotly charts, one function per chart
    └── stats.py               Numbers behind the captions
```

## Run locally

```bash
uv sync
uv run streamlit run app.py
```

## Deploy

1. Push the repository to GitHub, including `data/hour.csv` (about 1.2 MB).
2. Go to share.streamlit.io and sign in with GitHub.
3. Select the repository, branch `main`, and main file `app.py`.

## Data notes

- 165 hourly rows are missing (17,379 of 17,544). They are mostly hours with zero rentals between 02:00 and 05:00, so night averages are inflated by at most about 5%. Peak-hour averages are not affected.
- 22 rows with 0% humidity are treated as missing and interpolated.
- Heavy rain/snow has only 3 rows, so it is merged with light rain/snow.
- Temperature, humidity and wind are converted from normalized values back to real units.

## Limitations

- Two years of data from one city.
- Early-2011 growth is inflated by the system ramp-up, so real growth is closer to 40% to 70%.
- Only 21 holiday days, so holiday findings are indicative.

## Tech stack

Python, pandas, Plotly, Streamlit, managed with uv.

## Data source

[UCI Bike Sharing Dataset](https://archive.ics.uci.edu/dataset/275/bike+sharing+dataset)
