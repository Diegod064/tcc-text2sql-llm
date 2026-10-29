with 
    source as (
        select 
            DepartmentID
            , Name
            , GroupName
            , ModifiedDate
            , _ingest_timestamp
        from {{ source('raw', 'raw_db_human_resources_department') }}
    )
    , final as (
        select
            cast(DepartmentID as string) as department_id
            , cast(Name as string) as department_name
            , cast(GroupName as string) as group_name
            , cast(ModifiedDate as timestamp) as modified_date
            , cast(_ingest_timestamp as timestamp) as _ingest_timestamp
        from source
    )

select
    *
from final
