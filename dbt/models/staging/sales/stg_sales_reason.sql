with 
    source as (
        select 
            SalesReasonID
            , Name
            , ReasonType
            , ModifiedDate
            , _ingest_timestamp
        from {{ source('raw', 'raw_db_sales_sales_reason') }}
    )
    , final as (
        select
            cast(SalesReasonID as string) as sales_reason_id
            , cast(Name as string) as reason_name
            , cast(ReasonType as string) as reason_type
            , cast(ModifiedDate as timestamp) as modified_date
            , cast(_ingest_timestamp as timestamp) as _ingest_timestamp
        from source
    )

select
    *
from final
