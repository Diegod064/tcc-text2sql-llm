with 
    source as (
        select 
            CountryRegionCode
            , Name
            , ModifiedDate
            , _ingest_timestamp
        from {{ source('raw', 'raw_db_person_country_region') }}
    )
    , final as (
        select
            cast(CountryRegionCode as string) as country_region_code
            , cast(Name as string) as name
            , cast(ModifiedDate as timestamp) as modified_date
            , cast(_ingest_timestamp as timestamp) as _ingest_timestamp
        from source
    )

select
    *
from final
