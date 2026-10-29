with
    product as (
        select
            product_id
            , product_name
            , color as product_color
            , product_size
            , product_weight
            , product_subcategory_id
        from {{ ref('stg_product') }}
    )

    , product_subcategory as (
        select
            product_subcategory_id
            , product_category_id
            , product_subcategory_name
        from {{ ref('stg_product_subcategory')}}
    )

    , product_category as (
        select
            product_category_id
            , product_category_name
        from {{ ref('stg_product_category')}}
    )

    , product_product_subcategory as (
        select
            product.product_id
            , product.product_name
            , product.product_color
            , product.product_size
            , product.product_weight
            , product.product_subcategory_id
            , product_subcategory.product_category_id
            , product_subcategory.product_subcategory_name
        from product
        left join product_subcategory
            on product.product_subcategory_id = product_subcategory.product_subcategory_id
    )

    , product_product_subcategory_product_category as (
        select
            product_product_subcategory.product_id as product_id
            , product_product_subcategory.product_name as product_name
            , product_product_subcategory.product_color as product_color
            , product_product_subcategory.product_size as product_size
            , product_product_subcategory.product_weight as product_weight
            , product_product_subcategory.product_subcategory_id as product_subcategory_id
            , product_product_subcategory.product_category_id as product_category_id
            , product_product_subcategory.product_subcategory_name as subcategory_name
            , product_category.product_category_name as product_category_name
        from product_product_subcategory
        left join product_category
            on product_product_subcategory.product_category_id = product_category.product_category_id
    )

    , dim_product as (
        select 
            product_id
            , product_name
            , product_color
            , product_size
            , product_weight
            , subcategory_name
            , product_category_name
        from product_product_subcategory_product_category
    )

select *
from dim_product
