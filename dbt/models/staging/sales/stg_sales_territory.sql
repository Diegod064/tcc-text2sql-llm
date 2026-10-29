with 
    source as (
        select 
            TerritoryID
            , Name
            , CountryRegionCode
            , Group
            , SalesYTD
            , SalesLastYear
            , CostYTD
            , CostLastYear
            , rowguid
            , ModifiedDate
            , _ingest_timestamp
        from {{ source('raw', 'raw_db_sales_sales_territory') }}
    )
    , final as (
        select
            cast(TerritoryID as string) as territory_id
            , cast(Name as string) as territory_name
            , cast(CountryRegionCode as string) as country_region_code
            , cast(Group as string) as territory_group
            , cast(SalesYTD as double) as territory_sales_ydt
            , cast(SalesLastYear as double) as territory_sales_last_year
            , cast(CostYTD as double) as territory_cost_ytd
            , cast(CostLastYear as double) as territory_cost_last_year
            , cast(rowguid as string) as rowguid
            , cast(ModifiedDate as timestamp) as modified_date
            , cast(_ingest_timestamp as timestamp) as _ingest_timestamp
        from source
    )

select
    *
from final
