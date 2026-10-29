with 
    source as (
        select 
            CustomerID
            , PersonID
            , StoreID
            , TerritoryID
            , AccountNumber
            , rowguid
            , ModifiedDate
            , _ingest_timestamp
        from {{ source('raw', 'raw_db_sales_customer') }}
    )
    , final as (
        select
            cast(CustomerID as string) as customer_id
            , cast(PersonID as string) as person_id
            , cast(StoreID as string) as store_id
            , cast(TerritoryID as string) as territory_id
            , cast(AccountNumber as string) as account_number
            , cast(rowguid as string) as rowguid
            , cast(ModifiedDate as timestamp) as modified_date
            , cast(_ingest_timestamp as timestamp) as _ingest_timestamp
        from source
    )

select
    *
from final
