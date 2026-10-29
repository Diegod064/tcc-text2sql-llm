with 
    source as (
        select 
            ShiftID
            , Name
            , StartTime
            , EndTime
            , ModifiedDate
            , _ingest_timestamp
        from {{ source('raw', 'raw_db_human_resources_shift') }}
    )
    , final as (
        select
            cast(ShiftID as string) as shift_id
            , cast(Name as string) as shift_name
            , cast(StartTime as timestamp) as start_time
            , cast(EndTime as timestamp) as end_time
            , cast(ModifiedDate as timestamp) as modified_date
            , cast(_ingest_timestamp as timestamp) as _ingest_timestamp
        from source
    )

select
    *
from final
