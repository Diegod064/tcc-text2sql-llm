with 
    person as (
            select
                business_entity_id
                , first_name
                , middle_name
                , last_name
                , suffix
                , full_name
                , email_promotion
                , email_address
                -- , address_type
                -- , postal_code
                -- , address_line1
                -- , address_line2
                -- , spatial_location
                -- , city
                -- , state_province_name
                -- , country_region_name
                -- , territory_id
            from {{ ref('int_person') }}
        )

    , hr_employee as (
        select
            business_entity_id
            , national_id_number
            , login_id
            , organization_node
            , organization_level
            , job_title
            , birth_date
            , marital_status
            , gender
            , hire_date
            , salaried_flag
            , vacation_hours
            , sick_leave_hours
            , current_flag
            , rowguid
            , modified_date
            , _ingest_timestamp
        from {{ ref('stg_employee') }}
    )

    , s_salesperson as (
        select
            business_entity_id
            , territory_id
            , sales_quota
            , bonus
            , commission_pct
            , sales_ytd
            , sales_last_year
            , rowguid
            , modified_date
            , _ingest_timestamp
        from {{ ref('stg_sales_person') }}
    )

    , salesperson as (
        select 
            s_salesperson.business_entity_id
            , person.first_name
            , person.middle_name
            , person.last_name
            , person.suffix
            , person.full_name
            , person.email_promotion
            , person.email_address
            , hr_employee.job_title
            , hr_employee.gender
            , s_salesperson.commission_pct
            , s_salesperson.sales_quota
            , s_salesperson.modified_date
            , s_salesperson._ingest_timestamp
        from s_salesperson
        left join hr_employee
            on hr_employee.business_entity_id = s_salesperson.business_entity_id
        left join person
            on person.business_entity_id = s_salesperson.business_entity_id
    )

    , dim_salesperson as (
        select
            salesperson.business_entity_id
            , salesperson.first_name
            , salesperson.middle_name
            , salesperson.last_name
            , salesperson.suffix
            , salesperson.full_name
            , salesperson.email_promotion
            , salesperson.email_address
            , salesperson.job_title
            , salesperson.gender
            , salesperson.sales_quota
            , salesperson.commission_pct
        from salesperson
    )

select *
from dim_salesperson