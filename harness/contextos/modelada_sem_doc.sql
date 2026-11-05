CREATE TABLE tcc.marts.bdg_sales_reason (
  sales_order_id STRING,
  sales_reason_id STRING,
  reason_name STRING,
  reason_type STRING
);

CREATE TABLE tcc.marts.dim_address (
  address_id STRING,
  address_type STRING,
  postal_code STRING,
  address_line1 STRING,
  address_line2 STRING,
  city STRING,
  state_province_name STRING,
  country_region_name STRING
);

CREATE TABLE tcc.marts.dim_customer (
  customer_id STRING,
  business_entity_id STRING,
  store_name STRING,
  customer_territory_name STRING,
  customer_territory_group STRING,
  customer_country_region_code STRING,
  account_number STRING,
  first_name STRING,
  middle_name STRING,
  last_name STRING,
  suffix STRING,
  full_name STRING,
  email_promotion BIGINT,
  email_address STRING,
  person_type_description STRING
);

CREATE TABLE tcc.marts.dim_dates (
  date_key INT,
  full_date DATE,
  day_of_week_iso_number INT,
  day_of_week_name STRING,
  day_of_week_short_name STRING,
  day_of_month_number INT,
  day_of_year_number INT,
  week_of_year_number INT,
  week_start_date DATE,
  week_end_date DATE,
  month_number INT,
  month_name STRING,
  month_short_name STRING,
  month_start_date DATE,
  month_end_date DATE,
  week_number_in_month INT,
  is_first_day_of_month BOOLEAN,
  is_last_day_of_month BOOLEAN,
  quarter_number INT,
  quarter_name STRING,
  quarter_start_date DATE,
  quarter_end_date DATE,
  semester_number INT,
  semester_name STRING,
  year_number INT,
  year_start_date DATE,
  year_end_date DATE,
  is_holiday BOOLEAN,
  holiday_name STRING,
  is_business_day BOOLEAN,
  is_weekend BOOLEAN,
  year_month_string STRING,
  year_month_numeric INT,
  month_year_name STRING,
  quarter_year_name STRING,
  iso_week_day_string STRING
);

CREATE TABLE tcc.marts.dim_offer_detail (
  special_offer_id STRING,
  special_offer_description STRING,
  special_offer_type STRING,
  special_offer_category STRING,
  special_offer_min_qty BIGINT,
  special_offer_max_qty BIGINT
);

CREATE TABLE tcc.marts.dim_product (
  product_id STRING,
  product_name STRING,
  product_color STRING,
  product_size STRING,
  product_weight DOUBLE,
  subcategory_name STRING,
  product_category_name STRING
);

CREATE TABLE tcc.marts.dim_sales_person (
  business_entity_id STRING,
  first_name STRING,
  middle_name STRING,
  last_name STRING,
  suffix STRING,
  full_name STRING,
  email_promotion BIGINT,
  email_address STRING,
  job_title STRING,
  gender STRING,
  sales_quota DOUBLE,
  commission_pct DOUBLE
);

CREATE TABLE tcc.marts.dim_store (
  store_id STRING,
  store_name STRING,
  assigned_sales_person_name STRING
);

CREATE TABLE tcc.marts.dim_territory (
  territory_id STRING,
  territory_name STRING,
  country_region_code STRING,
  territory_group STRING
);

CREATE TABLE tcc.marts.fct_sales_order_lines (
  sales_order_lines_sk STRING,
  sales_order_id STRING,
  sales_order_detail_id STRING,
  product_id STRING,
  customer_id STRING,
  store_id STRING,
  sales_person_id STRING,
  territory_id STRING,
  ship_to_address_id STRING,
  order_date DATE,
  due_date DATE,
  ship_date DATE,
  special_offer_id STRING,
  order_qty BIGINT,
  unit_price DOUBLE,
  unit_price_discount DOUBLE,
  gross_amount DOUBLE,
  net_amount DOUBLE,
  carrier_tracking_number STRING,
  status STRING,
  sales_channel STRING,
  account_number STRING,
  freight_allocated DOUBLE,
  tax_allocated DOUBLE,
  payment_type STRING
);

CREATE TABLE tcc.marts.fct_sales_orders (
  sales_orders_sk STRING,
  sales_order_id STRING,
  customer_id STRING,
  store_id STRING,
  sales_person_id STRING,
  territory_id STRING,
  ship_to_address_id STRING,
  order_date DATE,
  due_date DATE,
  ship_date DATE,
  status STRING,
  sales_channel STRING,
  payment_type STRING,
  account_number STRING,
  number_of_lines BIGINT,
  total_order_qty BIGINT,
  gross_amount DOUBLE,
  discount_amount DOUBLE,
  net_amount DOUBLE,
  tax_amt DOUBLE,
  freight DOUBLE,
  total_due DOUBLE
);
