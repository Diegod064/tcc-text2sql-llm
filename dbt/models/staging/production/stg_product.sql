with 
    source as (
        select 
            ProductID
            , Name
            , ProductNumber
            , MakeFlag
            , FinishedGoodsFlag
            , Color
            , SafetyStockLevel
            , ReorderPoint
            , StandardCost
            , ListPrice
            , Size
            , SizeUnitMeasureCode
            , WeightUnitMeasureCode
            , Weight
            , DaysToManufacture
            , ProductLine
            , Class
            , Style
            , ProductSubcategoryID
            , ProductModelID
            , SellStartDate
            , SellEndDate
            , DiscontinuedDate
            , rowguid
            , ModifiedDate
            , _ingest_timestamp
        from {{ source('raw', 'raw_db_production_product') }}
    )
    , final as (
        select
            cast(ProductID as string) as product_id
            , cast(Name as string) as product_name
            , cast(ProductNumber as string) as product_number
            , cast(MakeFlag as boolean) as make_flag
            , cast(FinishedGoodsFlag as boolean) as finished_goods_flag
            , cast(Color as string) as color
            , cast(SafetyStockLevel as bigint) as safety_stock_level
            , cast(ReorderPoint as bigint) as reorder_point
            , cast(StandardCost as double) as standard_cost
            , cast(ListPrice as double) as list_price
            , cast(Size as string) as product_size
            , cast(SizeUnitMeasureCode as string) as size_unit_measure_code
            , cast(WeightUnitMeasureCode as string) as weight_unit_measure_code
            , cast(Weight as double) as product_weight
            , cast(DaysToManufacture as bigint) as days_to_manufacture
            , cast(ProductLine as string) as product_line
            , cast(Class as string) as product_class
            , cast(Style as string) as product_style
            , cast(ProductSubcategoryID as string) as product_subcategory_id
            , cast(ProductModelID as string) as product_model_id
            , cast(SellStartDate as timestamp) as sell_start_date
            , cast(SellEndDate as timestamp) as sell_end_date
            , cast(DiscontinuedDate as timestamp) as discontinued_date
            , cast(rowguid as string) as rowguid
            , cast(ModifiedDate as timestamp) as modified_date
            , cast(_ingest_timestamp as timestamp) as _ingest_timestamp
        from source
    )

select
    *
from final
