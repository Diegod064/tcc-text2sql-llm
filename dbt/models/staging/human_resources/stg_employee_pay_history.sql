with 
    source as (
        select 
            BusinessEntityID
            , RateChangeDate
            , Rate
            , PayFrequency
            , ModifiedDate
            , _ingest_timestamp
        from {{ source('raw', 'raw_db_human_resources_employee_pay_history') }}
    )
    , final as (
        select
            cast(BusinessEntityID as string) as business_entity_id
            , cast(RateChangeDate as timestamp) as rate_change_date
            , cast(Rate as double) as rate
            , cast(PayFrequency as bigint) as pay_frequency
            , cast(ModifiedDate as timestamp) as modified_date
            , cast(_ingest_timestamp as timestamp) as _ingest_timestamp
        from source
    )

select
    *
from final
