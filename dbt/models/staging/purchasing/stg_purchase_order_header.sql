with 
    source as (
        select 
            PurchaseOrderID
            , RevisionNumber
            , Status
            , EmployeeID
            , VendorID
            , ShipMethodID
            , OrderDate
            , ShipDate
            , SubTotal
            , TaxAmt
            , Freight
            , TotalDue
            , ModifiedDate
            , _ingest_timestamp
        from {{ source('raw', 'raw_db_purchasing_purchase_order_header') }}
    )
    , final as (
        select
            cast(PurchaseOrderID as string) as purchase_order_id
            , cast(RevisionNumber as bigint) as revision_number
            , cast(Status as bigint) as status
            , cast(EmployeeID as string) as employee_id
            , cast(VendorID as string) as vendor_id
            , cast(ShipMethodID as string) as ship_method_id
            , cast(OrderDate as string) as order_date
            , cast(ShipDate as string) as ship_date
            , cast(SubTotal as double) as sub_total
            , cast(TaxAmt as double) as tax_amt
            , cast(Freight as double) as freight
            , cast(TotalDue as double) as total_due
            , cast(ModifiedDate as timestamp) as modified_date
            , cast(_ingest_timestamp as timestamp) as _ingest_timestamp
        from source
    )

select
    *
from final
