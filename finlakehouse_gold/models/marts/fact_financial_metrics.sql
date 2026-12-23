{{ config(materialized='table') }}

select
    f.cik,
    c.entity_name,
    f.taxonomy,
    f.concept,
    f.label,
    f.unit,
    f.value,
    f.start_date,
    f.end_date,
    f.accession_number,
    f.fiscal_year,
    f.fiscal_period,
    f.form,
    f.filed_date,
    f.frame,
    f.source,
    f.ingested_at_utc

from {{ ref('stg_company_facts') }} f

inner join {{ ref('dim_company') }} c
    on f.cik = c.cik
