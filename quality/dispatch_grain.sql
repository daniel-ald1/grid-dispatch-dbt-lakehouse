select interval_start, zone
from {{ ref('dispatch') }}
group by interval_start, zone
having count(*) <> 1
