select
    interval_start::timestamp as interval_start,
    zone,
    available_mw::integer as available_mw,
    forecast_mw::integer as forecast_mw,
    export_limit_mw::integer as export_limit_mw
from read_csv('data/telemetry.csv', header = true)
