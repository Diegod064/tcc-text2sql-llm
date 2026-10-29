-- TCC: a soma do valor líquido dos itens de cada pedido precisa bater com o subtotal do cabeçalho
with
    lines as (
        select
            sales_order_id
            , sum(net_amount) as net_amount
        from {{ ref('fct_sales_order_lines') }}
        group by sales_order_id
    )

    , header as (
        select
            sales_order_id
            , sub_total
        from {{ ref('stg_sales_order_header') }}
    )

select
    header.sales_order_id
    , header.sub_total
    , lines.net_amount
from header
left join lines
    on header.sales_order_id = lines.sales_order_id
where abs(coalesce(lines.net_amount, 0) - header.sub_total) > 0.01
