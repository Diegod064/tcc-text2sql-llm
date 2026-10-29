with 
    source as (
        select 
            PurchaseOrderID
            , PurchaseOrderDetailID
            , DueDate
            , OrderQty
            , ProductID
            , UnitPrice
            , LineTotal
            , ReceivedQty
            , RejectedQty
            , StockedQty
            , ModifiedDate
            , _ingest_timestamp
        from {{ source('raw', 'raw_db_purchasing_purchase_order_detail') }}
    )
    , final as (
        select
            cast(PurchaseOrderID as string) as purchase_order_id
            , cast(PurchaseOrderDetailID as string) as purchase_order_detail_id
            , cast(DueDate as string) as due_date
            , cast(OrderQty as bigint) as order_qty
            , cast(ProductID as string) as product_id
            , cast(UnitPrice as double) as unit_price
            , cast(LineTotal as double) as line_total
            , cast(ReceivedQty as double) as received_qty
            , cast(RejectedQty as double) as rejected_qty
            , cast(StockedQty as double) as stocked_qty
            , cast(ModifiedDate as timestamp) as modified_date
            , cast(_ingest_timestamp as timestamp) as _ingest_timestamp
        from source
    )

select
    *
from final
