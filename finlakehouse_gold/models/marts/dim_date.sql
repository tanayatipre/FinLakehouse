
{{ config(materialized='table') }}

with dates as (

    select trade_date as date_day
    from {{ ref('stg_daily_prices') }}

    union

    select filed_date as date_day
    from {{ ref('stg_company_facts') }}
    where filed_date is not null

    union

    select filing_date as date_day
    from {{ ref('stg_filing_risks') }}
    where filing_date is not null

)

select
    date_day,
    year(date_day) as year,
    quarter(date_day) as quarter,
    month(date_day) as month,
    date_format(cast(date_day as timestamp), '%M') as month_name,
    day(date_day) as day_of_month,
    day_of_week(date_day) as day_of_week,
    day_of_year(date_day) as day_of_year

from dates
