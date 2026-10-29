with 
    source as (
        select 
            AddressID
            , AddressLine1
            , AddressLine2
            , City
            , StateProvinceID
            , PostalCode
            , SpatialLocation
            , rowguid
            , ModifiedDate
            , _ingest_timestamp
        from {{ source('raw', 'raw_db_person_address') }}
    )
    , final as (
        select
            cast(AddressID as string) as address_id
            , cast(AddressLine1 as string) as address_line1
            , cast(AddressLine2 as string) as address_line2
            , cast(City as string) as city
            , cast(StateProvinceID as string) as state_province_id
            , cast(PostalCode as string) as postal_code
            , cast(SpatialLocation as string) as spatial_location
            , cast(rowguid as string) as rowguid
            , cast(ModifiedDate as timestamp) as modified_date
            , cast(_ingest_timestamp as timestamp) as _ingest_timestamp
        from source
    )

select
    *
from final
