with 
    source as (
        select 
            StateProvinceID
            , StateProvinceCode
            , CountryRegionCode
            , IsOnlyStateProvinceFlag
            , Name
            , TerritoryID
            , rowguid
            , ModifiedDate
            , _ingest_timestamp
        from {{ source('raw', 'raw_db_person_state_province') }}
    )
    , final as (
        select
            cast(StateProvinceID as string) as state_province_id
            , cast(StateProvinceCode as string) as state_province_code
            , cast(CountryRegionCode as string) as country_region_code
            , cast(IsOnlyStateProvinceFlag as boolean) as is_only_state_province_flag
            , cast(Name as string) as name
            , cast(TerritoryID as string) as territory_id
            , cast(rowguid as string) as rowguid
            , cast(ModifiedDate as timestamp) as modified_date
            , cast(_ingest_timestamp as timestamp) as _ingest_timestamp
        from source
    )

select
    *
from final
