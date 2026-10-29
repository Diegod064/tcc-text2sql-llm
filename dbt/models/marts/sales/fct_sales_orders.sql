-- TCC: fato por pedido (uma linha por pedido de venda), ao lado da fato por item (fct_sales_order_lines)
with
    sales_order_header as (
        select
            sales_order_id
            , order_date
            , due_date
            , ship_date
            , status
            , online_order_flag
            , account_number
            , customer_id
            , sales_person_id
            , territory_id
            , ship_to_address_id
            , credit_card_id
            , tax_amt
            , freight
            , total_due
        from {{ ref('stg_sales_order_header') }}
    )

    , customer as (
        select
            customer_id
            , store_id
        from {{ ref('stg_customer') }}
    )

    , order_lines as (
        select
            sales_order_id
            , count(sales_order_detail_id) as number_of_lines
            , sum(order_qty) as total_order_qty
            , sum(order_qty * unit_price) as gross_amount
            , sum(order_qty * unit_price * (1 - unit_price_discount)) as net_amount
        from {{ ref('stg_sales_order_detail') }}
        group by sales_order_id
    )

    , final as (
        select
            {{ 
                dbt_utils.generate_surrogate_key([
                    'sales_order_header.sales_order_id'
                ]) 
            }} as sales_orders_sk
            , sales_order_header.sales_order_id
            , sales_order_header.customer_id
            , customer.store_id
            , sales_order_header.sales_person_id
            , sales_order_header.territory_id
            , sales_order_header.ship_to_address_id
            , sales_order_header.order_date
            , sales_order_header.due_date
            , sales_order_header.ship_date
            , case 
                when sales_order_header.status = 1 then 'In process'
                when sales_order_header.status = 2 then 'Approved'
                when sales_order_header.status = 3 then 'Backordered'
                when sales_order_header.status = 4 then 'Rejected'
                when sales_order_header.status = 5 then 'Shipped'
                when sales_order_header.status = 6 then 'Cancelled'
                else 'Unknown'
            end as status
            , case 
                when sales_order_header.online_order_flag is true then 'Online'
                when sales_order_header.online_order_flag is false then 'Sales person'
                else 'Unknown'
            end as sales_channel
            , case
                when sales_order_header.credit_card_id is null then 'Other'
                else 'Credit Card'
            end as payment_type
            , sales_order_header.account_number
            , order_lines.number_of_lines
            , order_lines.total_order_qty
            , order_lines.gross_amount
            , (order_lines.gross_amount - order_lines.net_amount) as discount_amount
            , order_lines.net_amount
            , sales_order_header.tax_amt
            , sales_order_header.freight
            , sales_order_header.total_due
        from sales_order_header
        left join customer
            on customer.customer_id = sales_order_header.customer_id
        left join order_lines
            on order_lines.sales_order_id = sales_order_header.sales_order_id
    )

select
    *
from final
