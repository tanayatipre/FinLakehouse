{{ config(materialized='view') }}

select
    cik,
    entity_name,
    taxonomy,
    concept,
    label,
    description,
    unit,
    cast(value as double) as value,
    cast(start_date as date) as start_date,
    cast(end_date as date) as end_date,
    accession_number,
    cast(fiscal_year as integer) as fiscal_year,
    fiscal_period,
    form,
    cast(filed_date as date) as filed_date,
    frame,
    source,
    ingested_at_utc

from {{ source('silver', 'company_facts_iceberg') }}
