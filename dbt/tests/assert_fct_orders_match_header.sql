-- TCC: todo pedido do cabeçalho aparece na fato, e a fato não tem pedido fora do cabeçalho
with
    lines as (
        select distinct
            sales_order_id
        from {{ ref('fct_sales_order_lines') }}
    )

    , header as (
        select
            sales_order_id
        from {{ ref('stg_sales_order_header') }}
    )

select
    coalesce(header.sales_order_id, lines.sales_order_id) as sales_order_id
from header
full outer join lines
    on header.sales_order_id = lines.sales_order_id
where header.sales_order_id is null
    or lines.sales_order_id is null
