with 
    source as (
        select 
            BusinessEntityID
            , AddressID
            , AddressTypeID
            , rowguid
            , ModifiedDate
            , _ingest_timestamp
        from {{ source('raw', 'raw_db_person_business_entity_address') }}
    )
    , final as (
        select
            cast(BusinessEntityID as string) as business_entity_id
            , cast(AddressID as string) as address_id
            , cast(AddressTypeID as string) as address_type_id
            , cast(rowguid as string) as rowguid
            , cast(ModifiedDate as timestamp) as modified_date
            , cast(_ingest_timestamp as timestamp) as _ingest_timestamp
        from source
    )

select
    *
from final
