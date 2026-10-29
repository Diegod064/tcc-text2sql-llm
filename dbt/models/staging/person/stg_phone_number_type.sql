with 
    source as (
        select 
            PhoneNumberTypeID
            , Name
            , ModifiedDate
            , _ingest_timestamp
        from {{ source('raw', 'raw_db_person_phone_number_type') }}
    )
    , final as (
        select
            cast(PhoneNumberTypeID as string) as phone_number_type_id
            , cast(Name as string) as name
            , cast(ModifiedDate as timestamp) as modified_date
            , cast(_ingest_timestamp as timestamp) as _ingest_timestamp
        from source
    )

select
    *
from final
