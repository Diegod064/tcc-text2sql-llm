with 
    source as (
        select 
            ContactTypeID
            , Name
            , ModifiedDate
            , _ingest_timestamp
        from {{ source('raw', 'raw_db_person_contact_type') }}
    )
    , final as (
        select
            cast(ContactTypeID as string) as contact_type_id
            , cast(Name as string) as name
            , cast(ModifiedDate as timestamp) as modified_date
            , cast(_ingest_timestamp as timestamp) as _ingest_timestamp
        from source
    )

select
    *
from final
