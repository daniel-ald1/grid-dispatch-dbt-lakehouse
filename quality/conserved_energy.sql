select interval_start, zone
from {{ ref('dispatch') }}
where abs(available_mwh - local_mwh - export_mwh - curtailed_mwh) > 0.000001
    or abs(forecast_mwh - local_mwh - import_mwh - unmet_mwh) > 0.000001
    or least(export_mwh, import_mwh, curtailed_mwh, unmet_mwh) < -0.000001
