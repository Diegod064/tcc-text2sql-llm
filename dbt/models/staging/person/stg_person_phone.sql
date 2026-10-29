with 
    source as (
        select 
            BusinessEntityID
            , PhoneNumber
            , PhoneNumberTypeID
            , ModifiedDate
            , _ingest_timestamp
        from {{ source('raw', 'raw_db_person_person_phone') }}
    )
    , final as (
        select
            cast(BusinessEntityID as string) as business_entity_id
            , cast(PhoneNumber as string) as phone_number
            , cast(PhoneNumberTypeID as string) as phone_number_type_id
            , cast(ModifiedDate as timestamp) as modified_date
            , cast(_ingest_timestamp as timestamp) as _ingest_timestamp
        from source
    )

select
    *
from final
