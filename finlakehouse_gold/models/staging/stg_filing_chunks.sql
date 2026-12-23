{{ config(materialized='view') }}

select
    chunk_id,
    ticker,
    cik,
    cast(filing_date as date) as filing_date,
    form_type,
    section,
    cast(chunk_index as integer) as chunk_index,
    source_file,
    cast(char_count as integer) as char_count,
    cast(word_count as integer) as word_count,
    text
from {{ source('silver', 'filing_chunks_iceberg') }}