with 
    source as (
        select
            store_id
            , store_name
            , sales_person_id
        from {{ ref('stg_store') }}
    )

    , person as (
        select
            business_entity_id
            , full_name
        from {{ ref('int_person') }}
    )

    , final as (
        select
            source.store_id
            , source.store_name
            , person.full_name as assigned_sales_person_name
        from source
        left join person
            on source.sales_person_id = person.business_entity_id
    )

select
    *
from final
