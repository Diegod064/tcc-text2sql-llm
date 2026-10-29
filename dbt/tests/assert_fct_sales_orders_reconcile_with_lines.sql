-- TCC: a fato por pedido precisa bater com a fato por item (itens, valor líquido, frete e imposto de cada pedido)
with
    lines as (
        select
            sales_order_id
            , count(*) as number_of_lines
            , sum(net_amount) as net_amount
            , sum(freight_allocated) as freight
            , sum(tax_allocated) as tax_amt
        from {{ ref('fct_sales_order_lines') }}
        group by sales_order_id
    )

    , orders as (
        select
            sales_order_id
            , number_of_lines
            , net_amount
            , freight
            , tax_amt
        from {{ ref('fct_sales_orders') }}
    )

select
    orders.sales_order_id
    , orders.number_of_lines
    , lines.number_of_lines as lines_number_of_lines
    , orders.net_amount
    , lines.net_amount as lines_net_amount
from orders
full outer join lines
    on orders.sales_order_id = lines.sales_order_id
where orders.sales_order_id is null
    or lines.sales_order_id is null
    or orders.number_of_lines <> lines.number_of_lines
    or abs(orders.net_amount - lines.net_amount) > 0.01
    or abs(coalesce(orders.freight, 0) - coalesce(lines.freight, 0)) > 0.01
    or abs(coalesce(orders.tax_amt, 0) - coalesce(lines.tax_amt, 0)) > 0.01
