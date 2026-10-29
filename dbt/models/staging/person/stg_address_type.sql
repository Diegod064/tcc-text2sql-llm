with 
    source as (
        select 
            AddressTypeID
            , Name
            , rowguid
            , ModifiedDate
            , _ingest_timestamp
        from {{ source('raw', 'raw_db_person_address_type') }}
    )
    , final as (
        select
            cast(AddressTypeID as string) as address_type_id
            , cast(Name as string) as name
            , cast(rowguid as string) as rowguid
            , cast(ModifiedDate as timestamp) as modified_date
            , cast(_ingest_timestamp as timestamp) as _ingest_timestamp
        from source
    )

select
    *
from final
