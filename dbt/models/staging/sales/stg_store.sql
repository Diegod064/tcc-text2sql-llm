with 
    source as (
        select 
            BusinessEntityID
            , Name
            , SalesPersonID
            , Demographics
            , rowguid
            , ModifiedDate
            , _ingest_timestamp
        from {{ source('raw', 'raw_db_sales_store') }}
    )
    , final as (
        select
            cast(BusinessEntityID as string) as store_id
            , cast(Name as string) as store_name
            , cast(SalesPersonID as string) as sales_person_id
            , cast(Demographics as string) as demographics
            , cast(rowguid as string) as rowguid
            , cast(ModifiedDate as timestamp) as modified_date
            , cast(_ingest_timestamp as timestamp) as _ingest_timestamp
        from source
    )

select
    *
from final
