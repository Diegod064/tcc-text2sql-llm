with 
    source as (
        select 
            SpecialOfferID
            , ProductID
            , rowguid
            , ModifiedDate
            , _ingest_timestamp
        from {{ source('raw', 'raw_db_sales_special_offer_product') }}
    )
    , final as (
        select
            cast(SpecialOfferID as string) as special_offer_id
            , cast(ProductID as string) as product_id
            , cast(rowguid as string) as rowguid
            , cast(ModifiedDate as timestamp) as modified_date
            , cast(_ingest_timestamp as timestamp) as _ingest_timestamp
        from source
    )

select
    *
from final
