with 
    source as (
        select 
            CreditCardID
            , CardType
            , CardNumber
            , ExpMonth
            , ExpYear
            , ModifiedDate
            , _ingest_timestamp
        from {{ source('raw', 'raw_db_sales_credit_card') }}
    )
    , final as (
        select
            cast(CreditCardID as string) as credit_card_id
            , cast(CardType as string) as card_type
            , cast(CardNumber as string) as card_number
            , cast(ExpMonth as bigint) as exp_month
            , cast(ExpYear as bigint) as exp_year
            , cast(ModifiedDate as timestamp) as modified_date
            , cast(_ingest_timestamp as timestamp) as _ingest_timestamp
        from source
    )

select
    *
from final
