with 
    source as (
        select 
            SpecialOfferID
            , Description
            , DiscountPct
            , Type
            , Category
            , StartDate
            , EndDate
            , MinQty
            , MaxQty
            , rowguid
            , ModifiedDate
            , _ingest_timestamp
        from {{ source('raw', 'raw_db_sales_special_offer') }}
    )
    , final as (
        select
            cast(SpecialOfferID as string) as special_offer_id
            , cast(Description as string) as special_offer_description
            , cast(DiscountPct as double) as special_offer_discount_pct
            , cast(Type as string) as special_offer_type
            , cast(Category as string) as special_offer_category
            , cast(StartDate as string) as special_offer_start_date
            , cast(EndDate as string) as special_offer_end_date
            , cast(MinQty as bigint) as special_offer_min_qty
            , cast(MaxQty as bigint) as special_offer_max_qty
            , cast(rowguid as string) as rowguid
            , cast(ModifiedDate as timestamp) as modified_date
            , cast(_ingest_timestamp as timestamp) as _ingest_timestamp
        from source
    )

select
    *
from final
