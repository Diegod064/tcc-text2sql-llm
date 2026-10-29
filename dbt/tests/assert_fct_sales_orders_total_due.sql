-- TCC: total do pedido = valor líquido + imposto + frete
select
    sales_order_id
    , net_amount
    , tax_amt
    , freight
    , total_due
from {{ ref('fct_sales_orders') }}
where abs(net_amount + coalesce(tax_amt, 0) + coalesce(freight, 0) - total_due) > 0.01
