with windows as (
    select *,
        lead(valid_from) over (partition by zone order by valid_from) as next_start
    from {{ ref('stg_tariffs') }}
)
select *
from windows
where valid_from is null or rate_per_mwh <= 0
    or (next_start is not null and valid_to is distinct from next_start)
    or (next_start is null and valid_to is not null)
    or valid_to <= valid_from
