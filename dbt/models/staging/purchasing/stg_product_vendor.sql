with 
    source as (
        select 
            ProductID
            , BusinessEntityID
            , AverageLeadTime
            , StandardPrice
            , LastReceiptCost
            , LastReceiptDate
            , MinOrderQty
            , MaxOrderQty
            , OnOrderQty
            , UnitMeasureCode
            , ModifiedDate
            , _ingest_timestamp
        from {{ source('raw', 'raw_db_purchasing_product_vendor') }}
    )
    , final as (
        select
            cast(ProductID as string) as product_id
            , cast(BusinessEntityID as string) as business_entity_id
            , cast(AverageLeadTime as bigint) as average_lead_time
            , cast(StandardPrice as double) as standard_price
            , cast(LastReceiptCost as double) as last_receipt_cost
            , cast(LastReceiptDate as string) as last_receipt_date
            , cast(MinOrderQty as bigint) as min_order_qty
            , cast(MaxOrderQty as bigint) as max_order_qty
            , cast(OnOrderQty as bigint) as on_order_qty
            , cast(UnitMeasureCode as string) as unit_measure_code
            , cast(ModifiedDate as timestamp) as modified_date
            , cast(_ingest_timestamp as timestamp) as _ingest_timestamp
        from source
    )

select
    *
from final
