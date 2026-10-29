with
    sales_order_header as (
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

    , sales_order_detail as (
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

    , customer (
        select
            customer_id
            , store_id
        from {{ ref('stg_customer') }}
    )

    , final as (
        select
            sales_order_header.sales_order_id
            , sales_order_detail.sales_order_detail_id
            , sales_order_detail.product_id
            , sales_order_header.customer_id
            , customer.store_id
            , sales_order_header.sales_person_id
            , sales_order_header.territory_id
            , sales_order_header.ship_to_address_id
            , sales_order_header.order_date
            , sales_order_header.due_date
            , sales_order_header.ship_date
            , sales_order_detail.special_offer_id
            , sales_order_detail.order_qty
            , sales_order_detail.unit_price
            , sales_order_detail.unit_price_discount
            , sales_order_detail.carrier_tracking_number
            , sales_order_header.status
            , sales_order_header.online_order_flag
            , sales_order_header.account_number
            , sales_order_header.freight
            , sales_order_header.tax_amt
            , sales_order_header.currency_rate_id
            , sales_order_header.credit_card_id
            , sales_order_header.credit_card_approval_code
            , sales_order_header.modified_date as sales_order_header_modified_date
            , sales_order_header._ingest_timestamp as sales_order_header_ingest_timestamp
            , sales_order_detail.modified_date as sales_order_detail_modified_date
            , sales_order_detail._ingest_timestamp as sales_order_detail_ingest_timestamp
        from sales_order_header
        left join sales_order_detail
            on sales_order_header.sales_order_id = sales_order_detail.sales_order_id
        left join customer
            on sales_order_header.customer_id = customer.customer_id
    )

select
    *
from final
