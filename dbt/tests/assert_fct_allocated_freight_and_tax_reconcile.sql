-- TCC: o frete e o imposto rateados entre os itens precisam somar o valor do pedido
with
    lines as (
        select
            sales_order_id
            , sum(freight_allocated) as freight_allocated
            , sum(tax_allocated) as tax_allocated
        from {{ ref('fct_sales_order_lines') }}
        group by sales_order_id
    )

    , header as (
        select
            sales_order_id
            , freight
            , tax_amt
        from {{ ref('stg_sales_order_header') }}
    )

select
    header.sales_order_id
    , header.freight
    , lines.freight_allocated
    , header.tax_amt
    , lines.tax_allocated
from header
left join lines
    on header.sales_order_id = lines.sales_order_id
where abs(coalesce(lines.freight_allocated, 0) - coalesce(header.freight, 0)) > 0.01
    or abs(coalesce(lines.tax_allocated, 0) - coalesce(header.tax_amt, 0)) > 0.01
