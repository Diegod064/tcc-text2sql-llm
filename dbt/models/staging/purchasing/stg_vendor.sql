with 
    source as (
        select 
            BusinessEntityID
            , AccountNumber
            , Name
            , CreditRating
            , PreferredVendorStatus
            , ActiveFlag
            , PurchasingWebServiceURL
            , ModifiedDate
            , _ingest_timestamp
        from {{ source('raw', 'raw_db_purchasing_vendor') }}
    )
    , final as (
        select
            cast(BusinessEntityID as string) as business_entity_id
            , cast(AccountNumber as string) as account_number
            , cast(Name as string) as name
            , cast(CreditRating as bigint) as credit_rating
            , cast(PreferredVendorStatus as boolean) as preferred_vendor_status
            , cast(ActiveFlag as boolean) as active_flag
            , cast(PurchasingWebServiceURL as string) as purchasing_web_service_u_r_l
            , cast(ModifiedDate as timestamp) as modified_date
            , cast(_ingest_timestamp as timestamp) as _ingest_timestamp
        from source
    )

select
    *
from final
