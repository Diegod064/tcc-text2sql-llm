with 
    source as (
        select 
            BusinessEntityID
            , TerritoryID
            , SalesQuota
            , Bonus
            , CommissionPct
            , SalesYTD
            , SalesLastYear
            , rowguid
            , ModifiedDate
            , _ingest_timestamp
        from {{ source('raw', 'raw_db_sales_sales_person') }}
    )
    , final as (
        select
            cast(BusinessEntityID as string) as business_entity_id
            , cast(TerritoryID as string) as territory_id
            , cast(SalesQuota as double) as sales_quota
            , cast(Bonus as double) as bonus
            , cast(CommissionPct as double) as commission_pct
            , cast(SalesYTD as double) as sales_ytd
            , cast(SalesLastYear as double) as sales_last_year
            , cast(rowguid as string) as rowguid
            , cast(ModifiedDate as timestamp) as modified_date
            , cast(_ingest_timestamp as timestamp) as _ingest_timestamp
        from source
    )

select
    *
from final
