with 
    holidays as (
        select
            holiday_date
            , holiday_name
        from {{ ref('stg_holidays') }}
    )

    , date_spine_data as (
        select
            sequence(
                to_date('2011-01-01')
                , date_add(current_date(), 3650)
                , interval 1 day
            ) as dates_array
    )

    , date_spine_expanded as (
        select
            explode(dates_array) as date_day
        from date_spine_data
    )

    , dim_dates as (
        select
            cast(date_format(date_spine_expanded.date_day, 'yyyyMMdd') as int) as date_key
            , date_spine_expanded.date_day as full_date
    
            , case when dayofweek(date_spine_expanded.date_day) = 1 then 7 else dayofweek(date_spine_expanded.date_day) - 1 end as day_of_week_iso_number
            , case dayofweek(date_spine_expanded.date_day)
                    when 1 then 'Sunday'
                    when 2 then 'Monday'
                    when 3 then 'Tuesday'
                    when 4 then 'Wednesday'
                    when 5 then 'Thursday'
                    when 6 then 'Friday'
                    when 7 then 'Saturday'
                end as day_of_week_name
            , date_format(date_spine_expanded.date_day, 'E') as day_of_week_short_name
            , day(date_spine_expanded.date_day) as day_of_month_number
            , dayofyear(date_spine_expanded.date_day) as day_of_year_number
    
            , weekofyear(date_spine_expanded.date_day) as week_of_year_number
            , next_day(date_spine_expanded.date_day - interval 7 days, 'Monday') as week_start_date
            , next_day(date_spine_expanded.date_day, 'Sunday') as week_end_date
    
            , month(date_spine_expanded.date_day) as month_number
            , date_format(date_spine_expanded.date_day, 'MMMM') as month_name
            , date_format(date_spine_expanded.date_day, 'MMM') as month_short_name
            , trunc(date_spine_expanded.date_day, 'MM') as month_start_date
            , last_day(date_spine_expanded.date_day) as month_end_date
            , case
                    when day(date_spine_expanded.date_day) <= 7 then 1
                    when day(date_spine_expanded.date_day) <= 14 then 2
                    when day(date_spine_expanded.date_day) <= 21 then 3
                    when day(date_spine_expanded.date_day) <= 28 then 4
                    else 5
                end as week_number_in_month
            , (date_spine_expanded.date_day = trunc(date_spine_expanded.date_day, 'MM')) as is_first_day_of_month
            , (date_spine_expanded.date_day = last_day(date_spine_expanded.date_day)) as is_last_day_of_month
    
            , quarter(date_spine_expanded.date_day) as quarter_number
            , concat('Q', quarter(date_spine_expanded.date_day)) as quarter_name
            , trunc(date_spine_expanded.date_day, 'Q') as quarter_start_date
            , last_day(add_months(trunc(date_spine_expanded.date_day, 'Q'), 2)) as quarter_end_date
    
            , case when month(date_spine_expanded.date_day) <= 6 then 1 else 2 end as semester_number
            , case when month(date_spine_expanded.date_day) <= 6 then 'H1' else 'H2' end as semester_name
    
            , year(date_spine_expanded.date_day) as year_number
            , make_date(year(date_spine_expanded.date_day), 1, 1) as year_start_date
            , make_date(year(date_spine_expanded.date_day), 12, 31) as year_end_date
    
            , (holidays.holiday_name is not null) as is_holiday
            , holidays.holiday_name
            , ((dayofweek(date_spine_expanded.date_day) not in (1, 7)) and (holidays.holiday_name is null)) as is_business_day
            , (dayofweek(date_spine_expanded.date_day) in (1, 7)) as is_weekend
    
            , date_format(date_spine_expanded.date_day, 'yyyy-MM') as year_month_string
            , cast(date_format(date_spine_expanded.date_day, 'yyyyMM') as int) as year_month_numeric
            , concat(date_format(date_spine_expanded.date_day, 'MMMM'), ' ', year(date_spine_expanded.date_day)) as month_year_name
            , concat('Q', quarter(date_spine_expanded.date_day), '-', year(date_spine_expanded.date_day)) as quarter_year_name
    
            , concat(
                year(date_spine_expanded.date_day), '-W'
                , lpad(cast(extract(week from date_spine_expanded.date_day) as string), 2, '0'), '-'
                , case when dayofweek(date_spine_expanded.date_day) = 1 then 7 else dayofweek(date_spine_expanded.date_day) - 1 end
            ) as iso_week_day_string

        from date_spine_expanded
        left join holidays
        on date_spine_expanded.date_day = holidays.holiday_date
    )

select 
    * 
from dim_dates
order by full_date
