with 
    person_address as (
        select
            address_id
            , postal_code
            , address_line1
            , address_line2
            , city
            , state_province_id
        from {{ ref('stg_address') }}
    )

    , business_entity_address as (
        select
            address_id
            , address_type_id
        from {{ ref('stg_business_entity_address') }}
    )

    , address_type as (
        select
            address_type_id
            , name
        from {{ ref('stg_address_type') }}
    )

    , state_province as (
        select
            state_province_id
            , name
            , country_region_code
        from {{ ref('stg_state_province') }}
    )

    , country_region as (
        select
            country_region_code
            , name
        from {{ ref('stg_country_region') }}
    )

    , join_address (
        select
            business_entity_address.address_id
            , address_type.name as address_type
            , person_address.postal_code
            , person_address.address_line1
            , person_address.address_line2
            , person_address.city
            , state_province.name as state_province_name
            , country_region.name as country_region_name
        from business_entity_address
        left join person_address
            on business_entity_address.address_id = person_address.address_id
        left join address_type
            on business_entity_address.address_type_id = address_type.address_type_id
        left join state_province
            on person_address.state_province_id = state_province.state_province_id
        left join country_region
            on state_province.country_region_code = country_region.country_region_code
    )

select 
    *
from join_address