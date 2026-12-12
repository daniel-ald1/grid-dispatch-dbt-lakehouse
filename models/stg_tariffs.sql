select
    zone,
    valid_from::timestamp as valid_from,
    valid_to::timestamp as valid_to,
    rate_per_mwh::decimal(8, 2) as rate_per_mwh
from read_csv('data/tariffs.csv', header = true)
