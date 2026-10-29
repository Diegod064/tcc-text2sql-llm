with 
    source as (
        select 
            SalesOrderID
            , RevisionNumber
            , OrderDate
            , DueDate
            , ShipDate
            , Status
            , OnlineOrderFlag
            , SalesOrderNumber
            , PurchaseOrderNumber
            , AccountNumber
            , CustomerID
            , SalesPersonID
            , TerritoryID
            , BillToAddressID
            , ShipToAddressID
            , ShipMethodID
            , CreditCardID
            , CreditCardApprovalCode
            , CurrencyRateID
            , SubTotal
            , TaxAmt
            , Freight
            , TotalDue
            , Comment
            , rowguid
            , ModifiedDate
            , _ingest_timestamp
        from {{ source('raw', 'raw_db_sales_sales_order_header') }}
    )
    , final as (
        select
            cast(SalesOrderID as string) as sales_order_id
            , cast(RevisionNumber as bigint) as revision_number
            , cast(OrderDate as date) as order_date
            , cast(DueDate as date) as due_date
            , cast(ShipDate as date) as ship_date
            , cast(Status as bigint) as status
            , cast(OnlineOrderFlag as boolean) as online_order_flag
            , cast(SalesOrderNumber as string) as sales_order_number
            , cast(PurchaseOrderNumber as string) as purchase_order_number
            , cast(AccountNumber as string) as account_number
            , cast(CustomerID as string) as customer_id
            , cast(SalesPersonID as string) as sales_person_id
            , cast(TerritoryID as string) as territory_id
            , cast(BillToAddressID as string) as bill_to_address_id
            , cast(ShipToAddressID as string) as ship_to_address_id
            , cast(ShipMethodID as string) as ship_method_id
            , cast(CreditCardID as string) as credit_card_id
            , cast(CreditCardApprovalCode as string) as credit_card_approval_code
            , cast(CurrencyRateID as string) as currency_rate_id
            , cast(SubTotal as double) as sub_total
            , cast(TaxAmt as double) as tax_amt
            , cast(Freight as double) as freight
            , cast(TotalDue as double) as total_due
            , cast(Comment as string) as comment
            , cast(rowguid as string) as rowguid
            , cast(ModifiedDate as timestamp) as modified_date
            , cast(_ingest_timestamp as timestamp) as _ingest_timestamp
        from source
    )

select
    *
from final
