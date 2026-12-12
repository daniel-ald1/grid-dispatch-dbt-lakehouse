# Grid Dispatch Replay

Replay renewable curtailment and transfer constraints across a synthetic three-zone grid with dbt, DuckDB, and Streamlit.

[![CI](https://github.com/daniel-ald1/grid-dispatch-dbt-lakehouse/actions/workflows/ci.yml/badge.svg)](https://github.com/daniel-ald1/grid-dispatch-dbt-lakehouse/actions/workflows/ci.yml)
[![MIT license](https://img.shields.io/badge/license-MIT-blue)](LICENSE)

## Business problem

A grid analyst needs to see when renewable output goes unused, where demand remains unmet, and which constraints to investigate first.

## Executive summary

- The seven-day replay curtailed 12,368.5 MWh.
- Coast curtailed 9,516.6 MWh, or 61.2% of its available renewable generation.
- Metro had the only unmet forecast, totaling 5.5 MWh over the week.

## Live dashboard

Start the local dashboard with the commands below to filter by zone and date. The preview shows July 1 across all zones.

![Grid replay showing energy metrics, a quarter-hour chart, zone totals, and dbt checks](assets/dispatch-replay.png)

## Recommendations

Start with Coast when testing higher export limits or flexible demand. Replay the Metro deficit intervals alongside available offers to see whether additional transfer capacity would help.

## Data & methodology

The fixed-seed generator creates 2,016 quarter-hour records across three zones and seven days. Export capacity drops during midday. Each zone has two tariff versions with a July 4 boundary.

The dispatch model meets local forecast first. It matches capped surplus offers and remaining deficits through a common pool, then allocates the matched energy proportionally. Available renewable output left after local use and exports counts as curtailment. Multiply quarter-hour MW by 0.25 to obtain MWh. A date-valid tariff values the curtailed energy, and daily curtailment share uses the ratio of summed energy.

## Quick start

Use Python 3.13 from the repository root in an activated virtual environment.

```shell
python -m pip install -r requirements.txt
python -m playwright install chromium
python verify.py
python -m streamlit run app.py
```

`verify.py` generates inputs, runs the dbt build and data checks, and runs pytest. To use an existing browser, set `CHROMIUM_EXECUTABLE` to its executable path.

## Limitations

The common pool simplifies grid topology, losses, ramp rates, and storage. The tariffs provide an indicative value for the scenario, with no settlement calculation.
