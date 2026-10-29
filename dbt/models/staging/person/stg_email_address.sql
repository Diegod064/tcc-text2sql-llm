with 
    source as (
        select 
            BusinessEntityID
            , EmailAddressID
            , EmailAddress
            , rowguid
            , ModifiedDate
            , _ingest_timestamp
        from {{ source('raw', 'raw_db_person_email_address') }}
    )
    , final as (
        select
            cast(BusinessEntityID as string) as business_entity_id
            , cast(EmailAddressID as string) as email_address_id
            , cast(EmailAddress as string) as email_address
            , cast(rowguid as string) as rowguid
            , cast(ModifiedDate as timestamp) as modified_date
            , cast(_ingest_timestamp as timestamp) as _ingest_timestamp
        from source
    )

select
    *
from final
