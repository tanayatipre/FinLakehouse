{{ config(materialized='table') }}

with source_counts as (
    select
        'daily_prices' as dataset,
        count(*) as source_count
    from {{ source('silver', 'daily_prices_iceberg') }}

    union all

    select
        'company_facts',
        count(*)
    from {{ source('silver', 'company_facts_iceberg') }}

    union all

    select
        'filing_chunks',
        count(*)
    from {{ source('silver', 'filing_chunks_iceberg') }}
),

gold_counts as (
    select 'daily_prices' as dataset, count(*) as gold_count
    from {{ ref('fact_daily_market') }}

    union all

    select 'company_facts', count(*)
    from {{ ref('fact_financial_metrics') }}

    union all

    select 'filing_chunks', count(*)
    from {{ ref('stg_filing_chunks') }}
)

select
    s.dataset,
    s.source_count,
    g.gold_count,
    s.source_count - g.gold_count as difference,
    case
        when s.source_count = g.gold_count then 'PASS'
        else 'FAIL'
    end as validation_status
from source_counts s
join gold_counts g
    on s.dataset = g.dataset