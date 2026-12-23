{{ config(materialized='view') }}

select
    ticker,
    cast(trade_date as date) as trade_date,
    cast(open as double) as open,
    cast(high as double) as high,
    cast(low as double) as low,
    cast(close as double) as close,
    cast(adj_close as double) as adj_close,
    cast(volume as bigint) as volume,
    cast(dividends as double) as dividends,
    cast(stock_splits as double) as stock_splits,
    source,
    ingested_at_utc

from {{ source('silver', 'daily_prices_iceberg') }}
