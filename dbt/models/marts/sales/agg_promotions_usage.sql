with 
    order_detail as (
        select
            sales_order_id
            , sales_order_detail_id
            , carrier_tracking_number
            , order_qty
            , product_id
            , special_offer_id
            , unit_price
            , unit_price_discount
            , line_total
            , rowguid
            , modified_date
            , _ingest_timestamp
        from {{ ref('stg_sales_order_detail') }}
    )

    , order_header as (
        select
            sales_order_id
            , revision_number
            , order_date
            , due_date
            , ship_date
            , status
            , online_order_flag
            , sales_order_number
            , purchase_order_number
            , account_number
            , customer_id
            , sales_person_id
            , territory_id
            , bill_to_address_id
            , ship_to_address_id
            , ship_method_id
            , credit_card_id
            , credit_card_approval_code
            , currency_rate_id
            , sub_total
            , tax_amt
            , freight
            , total_due
            , comment
            , rowguid
            , modified_date
            , _ingest_timestamp
        from {{ ref('stg_sales_order_header') }}
    )
    
    , special_offer as (
        select
            special_offer_id
            , product_id
            , rowguid
            , modified_date
            , _ingest_timestamp
        from {{ ref('stg_special_offer_product') }}
    )
    
    , person as (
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
    
    , final as (
        select
            {{ 
                dbt_utils.generate_surrogate_key([
                    'order_detail.sales_order_detail_id', 
                    'order_detail.special_offer_id'
                ]) 
            }} as agg_promotion_sk
            , order_detail.sales_order_id
            , order_detail.sales_order_detail_id
            , order_header.order_date
            , order_header.ship_date
            , order_header.due_date
            , order_header.customer_id
            , order_header.sales_person_id
            , order_header.territory_id
            , order_detail.product_id
            , order_detail.special_offer_id
            , order_detail.order_qty
            , order_detail.unit_price
            , order_detail.unit_price_discount
            , order_detail.unit_price * order_detail.unit_price_discount * order_detail.order_qty as discount_amount
            , order_detail.unit_price * order_detail.order_qty as gross_amount
            , order_detail.unit_price * (1 - order_detail.unit_price_discount) * order_detail.order_qty as net_amount
            -- , order_detail.extracted_at
        from order_detail
        join order_header
            on order_detail.sales_order_id = order_header.sales_order_id
        join special_offer
            on order_detail.special_offer_id = special_offer.special_offer_id
        and order_detail.product_id = special_offer.product_id

        where order_detail.special_offer_id > 1
    )

select *
from final
