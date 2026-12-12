"""Explore the modeled grid dispatch and data quality checks."""
import json
from pathlib import Path

import duckdb
import streamlit as st


DB = Path("data/grid.duckdb")
st.set_page_config(page_title="Grid dispatch replay", layout="wide")
st.title("Grid dispatch replay")
st.caption("Synthetic quarter-hour dispatch across Coast, Metro, and Valley")

if not DB.exists():
    st.error("Run python verify.py to build the local data before opening the dashboard.")
    st.stop()

with duckdb.connect(str(DB), read_only=True) as connection:
    zones = [zone for (zone,) in connection.execute(
        "select distinct zone from dispatch order by zone"
    ).fetchall()]
    zone = st.selectbox("Zone", zones, index=None, placeholder="All zones")
    dates = [day for (day,) in connection.execute(
        "select distinct dispatch_date from zone_daily order by dispatch_date"
    ).fetchall()]
    day = st.selectbox("Replay date", dates)
    selected = connection.execute(
        """select interval_start, available_mwh, forecast_mwh, curtailed_mwh, unmet_mwh
           from dispatch where interval_start::date = ? and (? is null or zone = ?)
           order by interval_start""",
        [day, zone, zone],
    ).df()
    daily = connection.execute(
        """select zone, round(available_mwh, 1) as available_mwh,
                  round(curtailed_mwh, 1) as curtailed_mwh,
                  round(unmet_mwh, 1) as unmet_mwh,
                  round(100 * curtailment_share, 1) as curtailed_pct
           from zone_daily where dispatch_date = ? and (? is null or zone = ?) order by zone""",
        [day, zone, zone],
    ).df()

available, curtailed, unmet = st.columns(3)
available.metric("Renewable availability", f"{selected.available_mwh.sum():,.1f} MWh")
curtailed.metric("Renewable curtailment", f"{selected.curtailed_mwh.sum():,.1f} MWh")
unmet.metric("Unmet forecast", f"{selected.unmet_mwh.sum():,.1f} MWh")
st.subheader("Quarter-hour energy")
series = selected.groupby("interval_start").sum().rename(columns={
    "available_mwh": "Available", "forecast_mwh": "Forecast",
    "curtailed_mwh": "Curtailed", "unmet_mwh": "Unmet",
})
st.line_chart(series, x_label="Interval start (UTC)", y_label="Energy (MWh)", height=275)
st.subheader("Daily zone totals")
st.dataframe(daily, hide_index=True)

st.subheader("dbt test summary")
artifact = Path("target/run_results.json")
if artifact.exists():
    results = json.loads(artifact.read_text(encoding="utf-8"))["results"]
    tests = [result for result in results if result["unique_id"].startswith("test.")]
    passed = sum(result["status"] == "pass" for result in tests)
    st.write(f"{passed} of {len(tests)} checks passed in the latest dbt build.")
else:
    st.write("Build results will appear after the first dbt run.")
