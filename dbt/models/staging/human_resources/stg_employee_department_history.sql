with 
    source as (
        select 
            BusinessEntityID
            , DepartmentID
            , ShiftID
            , StartDate
            , EndDate
            , ModifiedDate
            , _ingest_timestamp
        from {{ source('raw', 'raw_db_human_resources_employee_department_history') }}
    )
    , final as (
        select
            cast(BusinessEntityID as string) as business_entity_id
            , cast(DepartmentID as string) as department_id
            , cast(ShiftID as string) as shift_id
            , cast(StartDate as date) as start_date
            , cast(EndDate as date) as end_date
            , cast(ModifiedDate as timestamp) as modified_date
            , cast(_ingest_timestamp as timestamp) as _ingest_timestamp
        from source
    )

select
    *
from final
