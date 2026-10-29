with 
    source as (
        select 
            SalesOrderID
            , SalesReasonID
            , ModifiedDate
            , _ingest_timestamp
        from {{ source('raw', 'raw_db_sales_sales_order_header_sales_reason') }}
    )
    , final as (
        select
            cast(SalesOrderID as string) as sales_order_id
            , cast(SalesReasonID as string) as sales_reason_id
            , cast(ModifiedDate as timestamp) as modified_date
            , cast(_ingest_timestamp as timestamp) as _ingest_timestamp
        from source
    )

select
    *
from final
