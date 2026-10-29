with 
    source as (
        select 
            BusinessEntityID
            , PersonID
            , ContactTypeID
            , rowguid
            , ModifiedDate
            , _ingest_timestamp
        from {{ source('raw', 'raw_db_person_business_entity_contact') }}
    )
    , final as (
        select
            cast(BusinessEntityID as string) as business_entity_id
            , cast(PersonID as string) as person_id
            , cast(ContactTypeID as string) as contact_type_id
            , cast(rowguid as string) as rowguid
            , cast(ModifiedDate as timestamp) as modified_date
            , cast(_ingest_timestamp as timestamp) as _ingest_timestamp
        from source
    )

select
    *
from final
