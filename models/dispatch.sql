with balances as (
    select *,
        least(available_mw, forecast_mw) as local_mw,
        greatest(forecast_mw - available_mw, 0) as deficit_mw,
        least(greatest(available_mw - forecast_mw, 0), export_limit_mw) as offer_mw
    from {{ ref('stg_telemetry') }}
), pool as (
    select *,
        sum(offer_mw) over (partition by interval_start) as total_offer,
        sum(deficit_mw) over (partition by interval_start) as total_deficit
    from balances
), flows as (
    select *,
        coalesce(offer_mw * least(total_offer, total_deficit) / nullif(total_offer, 0), 0) as export_mw,
        coalesce(deficit_mw * least(total_offer, total_deficit) / nullif(total_deficit, 0), 0) as import_mw
    from pool
)
select
    f.interval_start,
    f.zone,
    available_mw / 4.0 as available_mwh,
    forecast_mw / 4.0 as forecast_mwh,
    local_mw / 4.0 as local_mwh,
    export_mw / 4.0 as export_mwh,
    import_mw / 4.0 as import_mwh,
    (available_mw - local_mw - export_mw) / 4.0 as curtailed_mwh,
    (deficit_mw - import_mw) / 4.0 as unmet_mwh,
    t.rate_per_mwh,
    (available_mw - local_mw - export_mw) / 4.0 * t.rate_per_mwh as curtailed_value
from flows f
left join {{ ref('stg_tariffs') }} t
    on f.zone = t.zone
    and f.interval_start >= t.valid_from
    and (f.interval_start < t.valid_to or t.valid_to is null)
