with 
    dim_offer_detail as (
        select
            special_offer_id
            , special_offer_description
            , special_offer_type
            , special_offer_category
            , special_offer_min_qty
            , special_offer_max_qty
        from {{ ref('stg_special_offer') }}
    )

select *
from dim_offer_detail
