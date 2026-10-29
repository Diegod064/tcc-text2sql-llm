with 
    stg_customer as (
        select 
            customer_id
            , person_id
            , store_id
            , territory_id
            , account_number
            , rowguid
            , modified_date
            , _ingest_timestamp
        from {{ ref('stg_customer') }}
    )

    , store as (
        select
            store_id
            , store_name
        from {{ ref('stg_store') }}
    )

    , sales_territory as (
        select
            territory_id
            , territory_name
            , territory_group
            , country_region_code
        from {{ ref('stg_sales_territory') }}
    )

    , person as (
        select
            business_entity_id
            , first_name
            , middle_name
            , last_name
            , suffix
            , full_name
            , email_promotion
            , email_address
            , person_type
            , person_type_description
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

    , final as (
        select
            stg_customer.customer_id
            , person.business_entity_id
            , store.store_name
            , sales_territory.territory_name as customer_territory_name
            , sales_territory.territory_group as customer_territory_group
            , sales_territory.country_region_code as customer_country_region_code
            , stg_customer.account_number
            , person.first_name
            , person.middle_name
            , person.last_name
            , person.suffix
            , person.full_name
            , person.email_promotion
            , person.email_address
            , person.person_type_description as person_type_description
            -- , person.address_type
            -- , person.postal_code
            -- , person.address_line1
            -- , person.address_line2
            -- , person.spatial_location
            -- , person.city
            -- , person.state_province_name
            -- , person.country_region_name
        from stg_customer
        left join person
            on stg_customer.person_id = person.business_entity_id
        left join store
            on stg_customer.store_id = store.store_id
        left join sales_territory
            on stg_customer.territory_id = sales_territory.territory_id
    )

select
    *
from final
