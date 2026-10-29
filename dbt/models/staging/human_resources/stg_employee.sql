with 
    source as (
        select 
            BusinessEntityID
            , NationalIDNumber
            , LoginID
            , OrganizationNode
            , OrganizationLevel
            , JobTitle
            , BirthDate
            , MaritalStatus
            , Gender
            , HireDate
            , SalariedFlag
            , VacationHours
            , SickLeaveHours
            , CurrentFlag
            , rowguid
            , ModifiedDate
            , _ingest_timestamp
        from {{ source('raw', 'raw_db_human_resources_employee') }}
    )
    , final as (
        select
            cast(BusinessEntityID as string) as business_entity_id
            , cast(NationalIDNumber as string) as national_id_number
            , cast(LoginID as string) as login_id
            , cast(OrganizationNode as string) as organization_node
            , cast(OrganizationLevel as bigint) as organization_level
            , cast(JobTitle as string) as job_title
            , cast(BirthDate as date) as birth_date
            , cast(MaritalStatus as string) as marital_status
            , cast(Gender as string) as gender
            , cast(HireDate as date) as hire_date
            , cast(SalariedFlag as boolean) as salaried_flag
            , cast(VacationHours as bigint) as vacation_hours
            , cast(SickLeaveHours as bigint) as sick_leave_hours
            , cast(CurrentFlag as boolean) as current_flag
            , cast(rowguid as string) as rowguid
            , cast(ModifiedDate as timestamp) as modified_date
            , cast(_ingest_timestamp as timestamp) as _ingest_timestamp
        from source
    )

select
    *
from final
