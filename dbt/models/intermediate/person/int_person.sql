with
    person as (
        select
            business_entity_id
            , first_name
            , middle_name
            , last_name
            , suffix
            , concat_ws(' ', first_name, middle_name, last_name, suffix) AS full_name
            , email_promotion
            , person_type
        from {{ ref('stg_person') }}
    )

    , email_address as (
        select
            business_entity_id
            , email_address
        from {{ ref('stg_email_address') }}
    )

    -- , person_address as (
    --     select
    --         address_id
    --         , postal_code
    --         , address_line1
    --         , address_line2
    --         , city
    --         , state_province_id
    --         , spatial_location
    --     from {{ ref('stg_address') }}
    -- )

    -- , business_entity_address as (
    --     select
    --         business_entity_id
    --         , address_id
    --         , address_type_id
    --     from {{ ref('stg_business_entity_address') }}
    -- )

    -- , address_type as (
    --     select
    --         address_type_id
    --         , name
    --     from {{ ref('stg_address_type') }}
    -- )

    -- , state_province as (
    --     select
    --         state_province_id
    --         , name
    --         , territory_id
    --         , country_region_code
    --     from {{ ref('stg_state_province') }}
    -- )

    -- , country_region as (
    --     select
    --         country_region_code
    --         , name
    --     from {{ ref('stg_country_region') }}
    -- )

    -- , join_address (
    --     select
    --         business_entity_address.business_entity_id
    --         , address_type.name as address_type
    --         , person_address.postal_code
    --         , person_address.address_line1
    --         , person_address.address_line2
    --         , person_address.spatial_location
    --         , person_address.city
    --         , state_province.territory_id
    --         , state_province.name as state_province_name
    --         , country_region.name as country_region_name
    --         , row_number() over (
    --         partition by business_entity_address.business_entity_id 
    --         order by business_entity_address.address_id desc
    --     ) as rn
    --     from business_entity_address
    --     left join person_address
    --         on business_entity_address.address_id = person_address.address_id
    --     left join address_type
    --         on business_entity_address.address_type_id = address_type.address_type_id
    --     left join state_province
    --         on person_address.state_province_id = state_province.state_province_id
    --     left join country_region
    --         on state_province.country_region_code = country_region.country_region_code
    --     qualify rn = 1
    -- )

    , final as (
        select
            person.business_entity_id
            , person.first_name
            , person.middle_name
            , person.last_name
            , person.suffix
            , person.full_name
            , person.email_promotion
            , person.person_type
            , case
                when person.person_type = 'SC' then 'Store Contact'
                when person.person_type = 'IN' then 'Individual (retail) customer'
                when person.person_type = 'SP' then 'Sales person'
                when person.person_type = 'EM' then 'Employee (non-sales)'
                when person.person_type = 'VC' then 'Vendor contact'
                when person.person_type = 'GC' then 'General contact'
                else 'Unknown'
            end as person_type_description
            , email_address.email_address
            -- , join_address.address_type
            -- , join_address.postal_code
            -- , join_address.address_line1
            -- , join_address.address_line2
            -- , join_address.spatial_location
            -- , join_address.city
            -- , join_address.state_province_name
            -- , join_address.country_region_name
            -- , join_address.territory_id
        from person
        left join email_address
            on person.business_entity_id = email_address.business_entity_id
        -- left join join_address
        --     on person.business_entity_id = join_address.business_entity_id
    )

select
    *
from final

