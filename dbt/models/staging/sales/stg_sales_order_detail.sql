with 
    source as (
        select 
            SalesOrderID
            , SalesOrderDetailID
            , CarrierTrackingNumber
            , OrderQty
            , ProductID
            , SpecialOfferID
            , UnitPrice
            , UnitPriceDiscount
            , LineTotal
            , rowguid
            , ModifiedDate
            , _ingest_timestamp
        from {{ source('raw', 'raw_db_sales_sales_order_detail') }}
    )
    , final as (
        select
            cast(SalesOrderID as string) as sales_order_id
            , cast(SalesOrderDetailID as string) as sales_order_detail_id
            , cast(CarrierTrackingNumber as string) as carrier_tracking_number
            , cast(OrderQty as bigint) as order_qty
            , cast(ProductID as string) as product_id
            , cast(SpecialOfferID as string) as special_offer_id
            , cast(UnitPrice as double) as unit_price
            , cast(UnitPriceDiscount as double) as unit_price_discount
            , cast(LineTotal as double) as line_total
            , cast(rowguid as string) as rowguid
            , cast(ModifiedDate as timestamp) as modified_date
            , cast(_ingest_timestamp as timestamp) as _ingest_timestamp
        from source
    )

select
    *
from final
