with 
    source as (
        select 
            CurrencyRateID
            , CurrencyRateDate
            , FromCurrencyCode
            , ToCurrencyCode
            , AverageRate
            , EndOfDayRate
            , ModifiedDate
            , _ingest_timestamp
        from {{ source('raw', 'raw_db_sales_currency_rate') }}
    )
    , final as (
        select
            cast(CurrencyRateID as string) as currency_rate_id
            , cast(CurrencyRateDate as string) as currency_rate_date
            , cast(FromCurrencyCode as string) as from_currency_code
            , cast(ToCurrencyCode as string) as to_currency_code
            , cast(AverageRate as double) as average_rate
            , cast(EndOfDayRate as double) as end_of_day_rate
            , cast(ModifiedDate as timestamp) as modified_date
            , cast(_ingest_timestamp as timestamp) as _ingest_timestamp
        from source
    )

select
    *
from final
