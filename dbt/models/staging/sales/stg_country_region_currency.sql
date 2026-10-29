with 
    source as (
        select 
            CountryRegionCode
            , CurrencyCode
            , ModifiedDate
            , _ingest_timestamp
        from {{ source('raw', 'raw_db_sales_country_region_currency') }}
    )
    , final as (
        select
            cast(CountryRegionCode as string) as country_region_code
            , cast(CurrencyCode as string) as currency_code
            , cast(ModifiedDate as timestamp) as modified_date
            , cast(_ingest_timestamp as timestamp) as _ingest_timestamp
        from source
    )

select
    *
from final
