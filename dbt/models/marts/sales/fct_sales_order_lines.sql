with
    source as (
        select
            sales_order_id
            , sales_order_detail_id
            , product_id
            , customer_id
            , store_id
            , sales_person_id
            , territory_id
            , ship_to_address_id
            , order_date
            , due_date
            , ship_date
            , special_offer_id
            , order_qty
            , unit_price
            , unit_price_discount
            , carrier_tracking_number
            , status
            , online_order_flag
            , account_number
            , freight
            , tax_amt
            , currency_rate_id
            , credit_card_id
            , credit_card_approval_code
            -- , reason_name
            -- , reason_type
        from {{ ref('int_sales_orders') }}
    )

    , final as (
        select
            {{ 
                dbt_utils.generate_surrogate_key([
                    'sales_order_id ', 
                    'sales_order_detail_id'
                ]) 
            }} as sales_order_lines_sk
            , sales_order_id
            , sales_order_detail_id
            , product_id
            , customer_id
            , store_id
            , sales_person_id
            , territory_id
            , ship_to_address_id
            , order_date
            , due_date
            , ship_date
            , special_offer_id
            , order_qty
            , unit_price
            , unit_price_discount
            , (order_qty * unit_price) as gross_amount
            , (order_qty * unit_price * (1 - unit_price_discount)) as net_amount
            , carrier_tracking_number
            , case 
                when status = 1 then 'In process'
                when status = 2 then 'Approved'
                when status = 3 then 'Backordered'
                when status = 4 then 'Rejected'
                when status = 5 then 'Shipped'
                when status = 6 then 'Cancelled'
                else 'Unknown'
            end as status
            , case 
                when online_order_flag is true then 'Online'
                when online_order_flag is false then 'Sales person'
                else 'Unknown'
            end as sales_channel
            , account_number
            -- TCC: frete e imposto são do pedido: rateados entre os itens, proporcionalmente ao valor líquido de cada item
            , (
                freight * (order_qty * unit_price * (1 - unit_price_discount))
                / nullif(sum(order_qty * unit_price * (1 - unit_price_discount)) over (partition by sales_order_id), 0)
            ) as freight_allocated
            , (
                tax_amt * (order_qty * unit_price * (1 - unit_price_discount))
                / nullif(sum(order_qty * unit_price * (1 - unit_price_discount)) over (partition by sales_order_id), 0)
            ) as tax_allocated
            , case
                when credit_card_id is null then 'Other'
                else 'Credit Card'
            end as payment_type
            -- , reason_name
            -- , reason_type
        from source
    )

select
    *
from final
