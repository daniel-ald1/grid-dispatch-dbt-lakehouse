select d.interval_start, d.zone
from {{ ref('dispatch') }} d
join {{ ref('stg_telemetry') }} t using (interval_start, zone)
where d.export_mwh > t.export_limit_mw / 4.0 + 0.000001
