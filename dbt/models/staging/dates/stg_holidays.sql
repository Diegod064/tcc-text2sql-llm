with
    holiday_data as (
        select
            cast(holiday_date_string as date) as holiday_date
            , holiday_name
        from (
            values
                ('2011-01-01', 'New Year''s Day')
                , ('2011-01-17', 'Martin Luther King Jr. Day')
                , ('2011-02-21', 'Presidents'' Day')
                , ('2011-05-30', 'Memorial Day')
                , ('2011-07-04', 'Independence Day')
                , ('2011-09-05', 'Labor Day')
                , ('2011-10-10', 'Columbus Day')
                , ('2011-11-11', 'Veterans Day')
                , ('2011-11-24', 'Thanksgiving')
                , ('2011-11-25', 'Black Friday')
                , ('2011-12-25', 'Christmas Day')

                , ('2012-01-01', 'New Year''s Day')
                , ('2012-01-16', 'Martin Luther King Jr. Day')
                , ('2012-02-20', 'Presidents'' Day')
                , ('2012-05-28', 'Memorial Day')
                , ('2012-07-04', 'Independence Day')
                , ('2012-09-03', 'Labor Day')
                , ('2012-10-08', 'Columbus Day')
                , ('2012-11-11', 'Veterans Day')
                , ('2012-11-22', 'Thanksgiving')
                , ('2012-11-23', 'Black Friday')
                , ('2012-12-25', 'Christmas Day')

                , ('2013-01-01', 'New Year''s Day')
                , ('2013-01-21', 'Martin Luther King Jr. Day')
                , ('2013-02-18', 'Presidents'' Day')
                , ('2013-05-27', 'Memorial Day')
                , ('2013-07-04', 'Independence Day')
                , ('2013-09-02', 'Labor Day')
                , ('2013-10-14', 'Columbus Day')
                , ('2013-11-11', 'Veterans Day')
                , ('2013-11-28', 'Thanksgiving')
                , ('2013-11-29', 'Black Friday')
                , ('2013-12-25', 'Christmas Day')

                , ('2014-01-01', 'New Year''s Day')
                , ('2014-01-20', 'Martin Luther King Jr. Day')
                , ('2014-02-17', 'Presidents'' Day')
                , ('2014-05-26', 'Memorial Day')
                , ('2014-07-04', 'Independence Day')
                , ('2014-09-01', 'Labor Day')
                , ('2014-10-13', 'Columbus Day')
                , ('2014-11-11', 'Veterans Day')
                , ('2014-11-27', 'Thanksgiving')
                , ('2014-11-28', 'Black Friday')
                , ('2014-12-25', 'Christmas Day')

                , ('2015-01-01', 'New Year''s Day')
                , ('2015-01-19', 'Martin Luther King Jr. Day')
                , ('2015-02-16', 'Presidents'' Day')
                , ('2015-05-25', 'Memorial Day')
                , ('2015-07-04', 'Independence Day')
                , ('2015-09-07', 'Labor Day')
                , ('2015-10-12', 'Columbus Day')
                , ('2015-11-11', 'Veterans Day')
                , ('2015-11-26', 'Thanksgiving')
                , ('2015-11-27', 'Black Friday')
                , ('2015-12-25', 'Christmas Day')

                , ('2016-01-01', 'New Year''s Day')
                , ('2016-01-18', 'Martin Luther King Jr. Day')
                , ('2016-02-15', 'Presidents'' Day')
                , ('2016-05-30', 'Memorial Day')
                , ('2016-07-04', 'Independence Day')
                , ('2016-09-05', 'Labor Day')
                , ('2016-10-10', 'Columbus Day')
                , ('2016-11-11', 'Veterans Day')
                , ('2016-11-24', 'Thanksgiving')
                , ('2016-11-25', 'Black Friday')
                , ('2016-12-25', 'Christmas Day')

                , ('2017-01-01', 'New Year''s Day')
                , ('2017-01-16', 'Martin Luther King Jr. Day')
                , ('2017-02-20', 'Presidents'' Day')
                , ('2017-05-29', 'Memorial Day')
                , ('2017-07-04', 'Independence Day')
                , ('2017-09-04', 'Labor Day')
                , ('2017-10-09', 'Columbus Day')
                , ('2017-11-11', 'Veterans Day')
                , ('2017-11-23', 'Thanksgiving')
                , ('2017-11-24', 'Black Friday')
                , ('2017-12-25', 'Christmas Day')

                , ('2018-01-01', 'New Year''s Day')
                , ('2018-01-15', 'Martin Luther King Jr. Day')
                , ('2018-02-19', 'Presidents'' Day')
                , ('2018-05-28', 'Memorial Day')
                , ('2018-07-04', 'Independence Day')
                , ('2018-09-03', 'Labor Day')
                , ('2018-10-08', 'Columbus Day')
                , ('2018-11-11', 'Veterans Day')
                , ('2018-11-22', 'Thanksgiving')
                , ('2018-11-23', 'Black Friday')
                , ('2018-12-25', 'Christmas Day')

                , ('2019-01-01', 'New Year''s Day')
                , ('2019-01-21', 'Martin Luther King Jr. Day')
                , ('2019-02-18', 'Presidents'' Day')
                , ('2019-05-27', 'Memorial Day')
                , ('2019-07-04', 'Independence Day')
                , ('2019-09-02', 'Labor Day')
                , ('2019-10-14', 'Columbus Day')
                , ('2019-11-11', 'Veterans Day')
                , ('2019-11-28', 'Thanksgiving')
                , ('2019-11-29', 'Black Friday')
                , ('2019-12-25', 'Christmas Day')

                , ('2020-01-01', 'New Year''s Day')
                , ('2020-01-20', 'Martin Luther King Jr. Day')
                , ('2020-02-17', 'Presidents'' Day')
                , ('2020-05-25', 'Memorial Day')
                , ('2020-07-04', 'Independence Day')
                , ('2020-09-07', 'Labor Day')
                , ('2020-10-12', 'Columbus Day')
                , ('2020-11-11', 'Veterans Day')
                , ('2020-11-26', 'Thanksgiving')
                , ('2020-11-27', 'Black Friday')
                , ('2020-12-25', 'Christmas Day')

                , ('2021-01-01', 'New Year''s Day')
                , ('2021-01-18', 'Martin Luther King Jr. Day')
                , ('2021-02-15', 'Presidents'' Day')
                , ('2021-05-31', 'Memorial Day')
                , ('2021-07-04', 'Independence Day')
                , ('2021-09-06', 'Labor Day')
                , ('2021-10-11', 'Columbus Day')
                , ('2021-11-11', 'Veterans Day')
                , ('2021-11-25', 'Thanksgiving')
                , ('2021-11-26', 'Black Friday')
                , ('2021-12-25', 'Christmas Day')

                , ('2022-01-01', 'New Year''s Day')
                , ('2022-01-17', 'Martin Luther King Jr. Day')
                , ('2022-02-21', 'Presidents'' Day')
                , ('2022-05-30', 'Memorial Day')
                , ('2022-07-04', 'Independence Day')
                , ('2022-09-05', 'Labor Day')
                , ('2022-10-10', 'Columbus Day')
                , ('2022-11-11', 'Veterans Day')
                , ('2022-11-24', 'Thanksgiving')
                , ('2022-11-25', 'Black Friday')
                , ('2022-12-25', 'Christmas Day')

                , ('2023-01-01', 'New Year''s Day')
                , ('2023-01-16', 'Martin Luther King Jr. Day')
                , ('2023-02-20', 'Presidents'' Day')
                , ('2023-05-29', 'Memorial Day')
                , ('2023-07-04', 'Independence Day')
                , ('2023-09-04', 'Labor Day')
                , ('2023-10-09', 'Columbus Day')
                , ('2023-11-11', 'Veterans Day')
                , ('2023-11-23', 'Thanksgiving')
                , ('2023-11-24', 'Black Friday')
                , ('2023-12-25', 'Christmas Day')

                , ('2024-01-01', 'New Year''s Day')
                , ('2024-01-15', 'Martin Luther King Jr. Day')
                , ('2024-02-19', 'Presidents'' Day')
                , ('2024-05-27', 'Memorial Day')
                , ('2024-07-04', 'Independence Day')
                , ('2024-09-02', 'Labor Day')
                , ('2024-10-14', 'Columbus Day')
                , ('2024-11-11', 'Veterans Day')
                , ('2024-11-28', 'Thanksgiving')
                , ('2024-11-29', 'Black Friday')
                , ('2024-12-25', 'Christmas Day')

                , ('2025-01-01', 'New Year''s Day')
                , ('2025-01-20', 'Martin Luther King Jr. Day')
                , ('2025-02-17', 'Presidents'' Day')
                , ('2025-05-26', 'Memorial Day')
                , ('2025-07-04', 'Independence Day')
                , ('2025-09-01', 'Labor Day')
                , ('2025-10-13', 'Columbus Day')
                , ('2025-11-11', 'Veterans Day')
                , ('2025-11-27', 'Thanksgiving')
                , ('2025-11-28', 'Black Friday')
                , ('2025-12-25', 'Christmas Day')

                , ('2026-01-01', 'New Year''s Day')
                , ('2026-01-19', 'Martin Luther King Jr. Day')
                , ('2026-02-16', 'Presidents'' Day')
                , ('2026-05-25', 'Memorial Day')
                , ('2026-07-04', 'Independence Day')
                , ('2026-09-07', 'Labor Day')
                , ('2026-10-12', 'Columbus Day')
                , ('2026-11-11', 'Veterans Day')
                , ('2026-11-26', 'Thanksgiving')
                , ('2026-11-27', 'Black Friday')
                , ('2026-12-25', 'Christmas Day')

                , ('2027-01-01', 'New Year''s Day')
                , ('2027-01-18', 'Martin Luther King Jr. Day')
                , ('2027-02-15', 'Presidents'' Day')
                , ('2027-05-31', 'Memorial Day')
                , ('2027-07-04', 'Independence Day')
                , ('2027-09-06', 'Labor Day')
                , ('2027-10-11', 'Columbus Day')
                , ('2027-11-11', 'Veterans Day')
                , ('2027-11-25', 'Thanksgiving')
                , ('2027-11-26', 'Black Friday')
                , ('2027-12-25', 'Christmas Day')
        ) as t(holiday_date_string, holiday_name)
    )

    , seasonal_events as (
        select
            holiday_date
            , holiday_name
            , case
                  when holiday_name in ('Memorial Day', 'Independence Day', 'Labor Day') then 'Summer Season'
                  when holiday_name in ('Black Friday', 'Christmas Day') then 'Holiday Season'
                  when holiday_name in ('New Year''s Day', 'Martin Luther King Jr. Day', 'Presidents'' Day') then 'Winter Season'
                  when holiday_name in ('Columbus Day', 'Veterans Day', 'Thanksgiving') then 'Fall Season'
                  else 'Other'
              end as season_category
            , case
                  when holiday_name in ('Black Friday', 'Christmas Day', 'Memorial Day', 'Independence Day', 'Labor Day') then true
                  else false
              end as is_high_sales_impact
            , case
                  when holiday_name in ('Thanksgiving', 'Christmas Day', 'New Year''s Day', 'Independence Day') then true
                  else false
              end as is_federal_holiday
        from holiday_data
    )

select
    holiday_date
    , holiday_name
    , season_category
    , is_high_sales_impact
    , is_federal_holiday
from seasonal_events
order by holiday_date
