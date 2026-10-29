with 
    source as (
        select 
            ShipMethodID
            , Name
            , ShipBase
            , ShipRate
            , rowguid
            , ModifiedDate
            , _ingest_timestamp
        from {{ source('raw', 'raw_db_purchasing_ship_method') }}
    )
    , final as (
        select
            cast(ShipMethodID as string) as ship_method_id
            , cast(Name as string) as name
            , cast(ShipBase as double) as ship_base
            , cast(ShipRate as double) as ship_rate
            , cast(rowguid as string) as rowguid
            , cast(ModifiedDate as timestamp) as modified_date
            , cast(_ingest_timestamp as timestamp) as _ingest_timestamp
        from source
    )

select
    *
from final
