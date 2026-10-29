with 
    source as (
        select 
            ProductCategoryID
            , Name
            , rowguid
            , ModifiedDate
            , _ingest_timestamp
        from {{ source('raw', 'raw_db_production_product_category') }}
    )
    , final as (
        select
            cast(ProductCategoryID as string) as product_category_id
            , cast(Name as string) as product_category_name
            , cast(rowguid as string) as rowguid
            , cast(ModifiedDate as timestamp) as modified_date
            , cast(_ingest_timestamp as timestamp) as _ingest_timestamp
        from source
    )

select
    *
from final
