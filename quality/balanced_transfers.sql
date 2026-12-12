select interval_start
from {{ ref('dispatch') }}
group by interval_start
having abs(sum(export_mwh) - sum(import_mwh)) > 0.000001
