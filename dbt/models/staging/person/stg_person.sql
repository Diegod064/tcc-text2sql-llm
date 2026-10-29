with 
    source as (
        select 
            BusinessEntityID
            , PersonType
            , NameStyle
            , Title
            , FirstName
            , MiddleName
            , LastName
            , Suffix
            , EmailPromotion
            , AdditionalContactInfo
            , Demographics
            , rowguid
            , ModifiedDate
            , _ingest_timestamp
        from {{ source('raw', 'raw_db_person_person') }}
    )
    , final as (
        select
            cast(BusinessEntityID as string) as business_entity_id
            , cast(PersonType as string) as person_type
            , cast(NameStyle as boolean) as name_style
            , cast(Title as string) as title
            , cast(FirstName as string) as first_name
            , cast(MiddleName as string) as middle_name
            , cast(LastName as string) as last_name
            , cast(Suffix as string) as suffix
            , cast(EmailPromotion as bigint) as email_promotion
            , cast(AdditionalContactInfo as string) as additional_contact_info
            , cast(Demographics as string) as demographics
            , cast(rowguid as string) as rowguid
            , cast(ModifiedDate as timestamp) as modified_date
            , cast(_ingest_timestamp as timestamp) as _ingest_timestamp
        from source
    )

select
    *
from final
