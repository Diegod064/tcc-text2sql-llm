with
    sales_reason as (
        select
            sales_reason_id
            , reason_name
            , reason_type
        from {{ ref('stg_sales_reason') }}
    )

    , order_reason as (
        select
            sales_order_id
            , sales_reason_id
        from {{ ref('stg_sales_order_header_sales_reason') }}
    )

    , final as (
        select
            order_reason.sales_order_id
            , sales_reason.sales_reason_id
            , sales_reason.reason_name
            , sales_reason.reason_type
        from order_reason
        left join sales_reason
            on order_reason.sales_reason_id = sales_reason.sales_reason_id
    )

select *
from final