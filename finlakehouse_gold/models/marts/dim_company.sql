{{ config(materialized='table') }}

select
    cik,
    entity_name,
    min(filed_date) as first_filing_date,
    max(filed_date) as latest_filing_date,
    count(distinct accession_number) as total_filings

from {{ ref('stg_company_facts') }}

group by
    cik,
    entity_name
