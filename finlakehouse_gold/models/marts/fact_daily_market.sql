{{ config(materialized='table') }}

select
    p.ticker,
    c.cik,
    p.trade_date,
    p.open,
    p.high,
    p.low,
    p.close,
    p.adj_close,
    p.volume,
    p.dividends,
    p.stock_splits,
    p.source,
    p.ingested_at_utc

from {{ ref('stg_daily_prices') }} p

inner join {{ ref('dim_company') }} c
    on p.ticker = 'AAPL'
