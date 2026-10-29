with
    sales_data as (
        select
            int_sales_orders.order_date
            , int_sales_orders.product_id
            , coalesce(int_sales_orders.store_id, 'ONLINE') as store_id
            , int_sales_orders.order_qty
            , int_sales_orders.unit_price
            , int_sales_orders.unit_price_discount
            , int_sales_orders.territory_id
        from {{ ref('int_sales_orders') }}
        where int_sales_orders.order_date is not null
            and int_sales_orders.product_id is not null
    )
    , date_dimension as (
        select
            full_date
            , year_number
            , month_number
            , year_month_string
            , year_month_numeric
        from {{ ref('dim_dates') }}
    )
    , product_info as (
        select
            product_id
            , product_name
            , subcategory_name
            , product_category_name
        from {{ ref('dim_product') }}
    )
    , territory_info as (
        select
            territory_id
            , territory_name
            , country_region_code
            , case 
                when country_region_code = 'US' then 'USA'
                else 'REST_OF_WORLD'
            end as region_group
        from {{ ref('dim_territory') }}
    )
    , sales_enriched as (
        select
            sales_data.order_date
            , sales_data.product_id
            , sales_data.store_id
            , sales_data.order_qty
            , sales_data.unit_price
            , sales_data.unit_price_discount
            , sales_data.territory_id
            , date_dimension.year_number
            , date_dimension.month_number
            , date_dimension.year_month_string
            , date_dimension.year_month_numeric
            , product_info.product_name
            , product_info.subcategory_name
            , product_info.product_category_name
            , territory_info.territory_name
            , territory_info.country_region_code
            , territory_info.region_group
            , (sales_data.unit_price * sales_data.order_qty) as gross_revenue
            , (sales_data.unit_price * sales_data.order_qty * (1 - sales_data.unit_price_discount)) as net_revenue
            , case when product_info.subcategory_name = 'Gloves' then 1 else 0 end as is_glove_product
        from sales_data
        left join date_dimension on sales_data.order_date = date_dimension.full_date
        left join product_info on sales_data.product_id = product_info.product_id
        left join territory_info on sales_data.territory_id = territory_info.territory_id
    )
    , final_aggregation as (
        select
            year_month_string
            , year_month_numeric
            , year_number
            , month_number
            , product_id
            , product_name
            , subcategory_name
            , product_category_name
            , store_id
            , territory_id
            , territory_name
            , country_region_code
            , region_group
            , is_glove_product
            , sum(order_qty) as total_quantity_sold
            , count(distinct order_date) as days_with_sales
            , count(*) as total_transactions
            , sum(gross_revenue) as total_gross_revenue
            , sum(net_revenue) as total_net_revenue
            , avg(unit_price) as avg_unit_price
        from sales_enriched
        group by
            year_month_string
            , year_month_numeric
            , year_number
            , month_number
            , product_id
            , product_name
            , subcategory_name
            , product_category_name
            , store_id
            , territory_id
            , territory_name
            , country_region_code
            , region_group
            , is_glove_product
    )
select
    *
from final_aggregation
