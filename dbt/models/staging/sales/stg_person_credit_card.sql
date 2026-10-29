with 
    source as (
        select 
            BusinessEntityID
            , CreditCardID
            , ModifiedDate
            , _ingest_timestamp
        from {{ source('raw', 'raw_db_sales_person_credit_card') }}
    )
    , final as (
        select
            cast(BusinessEntityID as string) as business_entity_id
            , cast(CreditCardID as string) as credit_card_id
            , cast(ModifiedDate as timestamp) as modified_date
            , cast(_ingest_timestamp as timestamp) as _ingest_timestamp
        from source
    )

select
    *
from final
