with 
    source as (
        select 
            CurrencyCode
            , Name
            , ModifiedDate
            , _ingest_timestamp
        from {{ source('raw', 'raw_db_sales_currency') }}
    )
    , final as (
        select
            cast(CurrencyCode as string) as currency_code
            , cast(Name as string) as name
            , cast(ModifiedDate as timestamp) as modified_date
            , cast(_ingest_timestamp as timestamp) as _ingest_timestamp
        from source
    )

select
    *
from final
