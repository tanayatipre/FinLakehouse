
{{ config(materialized='table') }}

select
    company.cik,
    company.entity_name,

    dates.date_day as filing_date,
    dates.year as filing_year,
    dates.quarter as filing_quarter,

    risks.ticker,
    risks.form_type,
    risks.section,

    risks.chunk_id,
    risks.risk_domain,
    risks.risk_category,
    risks.severity,
    risks.risk_description,
    risks.evidence_quote,
    risks.risk_domain_reasoning

from {{ ref('stg_filing_risks') }} as risks

left join {{ ref('dim_company') }} as company
    on risks.cik = company.cik

left join {{ ref('dim_date') }} as dates
    on risks.filing_date = dates.date_day
