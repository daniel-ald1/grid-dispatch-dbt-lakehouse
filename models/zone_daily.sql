select
    interval_start::date as dispatch_date,
    zone,
    sum(available_mwh) as available_mwh,
    sum(curtailed_mwh) as curtailed_mwh,
    sum(unmet_mwh) as unmet_mwh,
    sum(curtailed_value) as curtailed_value,
    sum(curtailed_mwh) / nullif(sum(available_mwh), 0) as curtailment_share
from {{ ref('dispatch') }}
group by dispatch_date, zone
