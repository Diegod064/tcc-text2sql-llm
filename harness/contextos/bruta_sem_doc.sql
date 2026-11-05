CREATE TABLE tcc.staging.stg_address (
  address_id STRING,
  address_line1 STRING,
  address_line2 STRING,
  city STRING,
  state_province_id STRING,
  postal_code STRING,
  spatial_location STRING,
  rowguid STRING,
  modified_date TIMESTAMP,
  _ingest_timestamp TIMESTAMP
);

CREATE TABLE tcc.staging.stg_address_type (
  address_type_id STRING,
  name STRING,
  rowguid STRING,
  modified_date TIMESTAMP,
  _ingest_timestamp TIMESTAMP
);

CREATE TABLE tcc.staging.stg_business_entity (
  business_entity_id STRING,
  rowguid STRING,
  modified_date TIMESTAMP,
  _ingest_timestamp TIMESTAMP
);

CREATE TABLE tcc.staging.stg_business_entity_address (
  business_entity_id STRING,
  address_id STRING,
  address_type_id STRING,
  rowguid STRING,
  modified_date TIMESTAMP,
  _ingest_timestamp TIMESTAMP
);

CREATE TABLE tcc.staging.stg_business_entity_contact (
  business_entity_id STRING,
  person_id STRING,
  contact_type_id STRING,
  rowguid STRING,
  modified_date TIMESTAMP,
  _ingest_timestamp TIMESTAMP
);

CREATE TABLE tcc.staging.stg_contact_type (
  contact_type_id STRING,
  name STRING,
  modified_date TIMESTAMP,
  _ingest_timestamp TIMESTAMP
);

CREATE TABLE tcc.staging.stg_country_region (
  country_region_code STRING,
  name STRING,
  modified_date TIMESTAMP,
  _ingest_timestamp TIMESTAMP
);

CREATE TABLE tcc.staging.stg_country_region_currency (
  country_region_code STRING,
  currency_code STRING,
  modified_date TIMESTAMP,
  _ingest_timestamp TIMESTAMP
);

CREATE TABLE tcc.staging.stg_credit_card (
  credit_card_id STRING,
  card_type STRING,
  card_number STRING,
  exp_month BIGINT,
  exp_year BIGINT,
  modified_date TIMESTAMP,
  _ingest_timestamp TIMESTAMP
);

CREATE TABLE tcc.staging.stg_currency (
  currency_code STRING,
  name STRING,
  modified_date TIMESTAMP,
  _ingest_timestamp TIMESTAMP
);

CREATE TABLE tcc.staging.stg_currency_rate (
  currency_rate_id STRING,
  currency_rate_date STRING,
  from_currency_code STRING,
  to_currency_code STRING,
  average_rate DOUBLE,
  end_of_day_rate DOUBLE,
  modified_date TIMESTAMP,
  _ingest_timestamp TIMESTAMP
);

CREATE TABLE tcc.staging.stg_customer (
  customer_id STRING,
  person_id STRING,
  store_id STRING,
  territory_id STRING,
  account_number STRING,
  rowguid STRING,
  modified_date TIMESTAMP,
  _ingest_timestamp TIMESTAMP
);

CREATE TABLE tcc.staging.stg_department (
  department_id STRING,
  department_name STRING,
  group_name STRING,
  modified_date TIMESTAMP,
  _ingest_timestamp TIMESTAMP
);

CREATE TABLE tcc.staging.stg_email_address (
  business_entity_id STRING,
  email_address_id STRING,
  email_address STRING,
  rowguid STRING,
  modified_date TIMESTAMP,
  _ingest_timestamp TIMESTAMP
);

CREATE TABLE tcc.staging.stg_employee (
  business_entity_id STRING,
  national_id_number STRING,
  login_id STRING,
  organization_node STRING,
  organization_level BIGINT,
  job_title STRING,
  birth_date DATE,
  marital_status STRING,
  gender STRING,
  hire_date DATE,
  salaried_flag BOOLEAN,
  vacation_hours BIGINT,
  sick_leave_hours BIGINT,
  current_flag BOOLEAN,
  rowguid STRING,
  modified_date TIMESTAMP,
  _ingest_timestamp TIMESTAMP
);

CREATE TABLE tcc.staging.stg_employee_department_history (
  business_entity_id STRING,
  department_id STRING,
  shift_id STRING,
  start_date DATE,
  end_date DATE,
  modified_date TIMESTAMP,
  _ingest_timestamp TIMESTAMP
);

CREATE TABLE tcc.staging.stg_employee_pay_history (
  business_entity_id STRING,
  rate_change_date TIMESTAMP,
  rate DOUBLE,
  pay_frequency BIGINT,
  modified_date TIMESTAMP,
  _ingest_timestamp TIMESTAMP
);

CREATE TABLE tcc.staging.stg_holidays (
  holiday_date DATE,
  holiday_name STRING,
  season_category STRING,
  is_high_sales_impact BOOLEAN,
  is_federal_holiday BOOLEAN
);

CREATE TABLE tcc.staging.stg_job_candidate (
  job_candidate_id STRING,
  business_entity_id STRING,
  resume STRING,
  modified_date TIMESTAMP,
  _ingest_timestamp TIMESTAMP
);

CREATE TABLE tcc.staging.stg_person (
  business_entity_id STRING,
  person_type STRING,
  name_style BOOLEAN,
  title STRING,
  first_name STRING,
  middle_name STRING,
  last_name STRING,
  suffix STRING,
  email_promotion BIGINT,
  additional_contact_info STRING,
  demographics STRING,
  rowguid STRING,
  modified_date TIMESTAMP,
  _ingest_timestamp TIMESTAMP
);

CREATE TABLE tcc.staging.stg_person_credit_card (
  business_entity_id STRING,
  credit_card_id STRING,
  modified_date TIMESTAMP,
  _ingest_timestamp TIMESTAMP
);

CREATE TABLE tcc.staging.stg_person_phone (
  business_entity_id STRING,
  phone_number STRING,
  phone_number_type_id STRING,
  modified_date TIMESTAMP,
  _ingest_timestamp TIMESTAMP
);

CREATE TABLE tcc.staging.stg_phone_number_type (
  phone_number_type_id STRING,
  name STRING,
  modified_date TIMESTAMP,
  _ingest_timestamp TIMESTAMP
);

CREATE TABLE tcc.staging.stg_product (
  product_id STRING,
  product_name STRING,
  product_number STRING,
  make_flag BOOLEAN,
  finished_goods_flag BOOLEAN,
  color STRING,
  safety_stock_level BIGINT,
  reorder_point BIGINT,
  standard_cost DOUBLE,
  list_price DOUBLE,
  product_size STRING,
  size_unit_measure_code STRING,
  weight_unit_measure_code STRING,
  product_weight DOUBLE,
  days_to_manufacture BIGINT,
  product_line STRING,
  product_class STRING,
  product_style STRING,
  product_subcategory_id STRING,
  product_model_id STRING,
  sell_start_date TIMESTAMP,
  sell_end_date TIMESTAMP,
  discontinued_date TIMESTAMP,
  rowguid STRING,
  modified_date TIMESTAMP,
  _ingest_timestamp TIMESTAMP
);

CREATE TABLE tcc.staging.stg_product_category (
  product_category_id STRING,
  product_category_name STRING,
  rowguid STRING,
  modified_date TIMESTAMP,
  _ingest_timestamp TIMESTAMP
);

CREATE TABLE tcc.staging.stg_product_subcategory (
  product_subcategory_id STRING,
  product_category_id STRING,
  product_subcategory_name STRING,
  rowguid STRING,
  modified_date TIMESTAMP,
  _ingest_timestamp TIMESTAMP
);

CREATE TABLE tcc.staging.stg_product_vendor (
  product_id STRING,
  business_entity_id STRING,
  average_lead_time BIGINT,
  standard_price DOUBLE,
  last_receipt_cost DOUBLE,
  last_receipt_date STRING,
  min_order_qty BIGINT,
  max_order_qty BIGINT,
  on_order_qty BIGINT,
  unit_measure_code STRING,
  modified_date TIMESTAMP,
  _ingest_timestamp TIMESTAMP
);

CREATE TABLE tcc.staging.stg_purchase_order_detail (
  purchase_order_id STRING,
  purchase_order_detail_id STRING,
  due_date STRING,
  order_qty BIGINT,
  product_id STRING,
  unit_price DOUBLE,
  line_total DOUBLE,
  received_qty DOUBLE,
  rejected_qty DOUBLE,
  stocked_qty DOUBLE,
  modified_date TIMESTAMP,
  _ingest_timestamp TIMESTAMP
);

CREATE TABLE tcc.staging.stg_purchase_order_header (
  purchase_order_id STRING,
  revision_number BIGINT,
  status BIGINT,
  employee_id STRING,
  vendor_id STRING,
  ship_method_id STRING,
  order_date STRING,
  ship_date STRING,
  sub_total DOUBLE,
  tax_amt DOUBLE,
  freight DOUBLE,
  total_due DOUBLE,
  modified_date TIMESTAMP,
  _ingest_timestamp TIMESTAMP
);

CREATE TABLE tcc.staging.stg_sales_order_detail (
  sales_order_id STRING,
  sales_order_detail_id STRING,
  carrier_tracking_number STRING,
  order_qty BIGINT,
  product_id STRING,
  special_offer_id STRING,
  unit_price DOUBLE,
  unit_price_discount DOUBLE,
  line_total DOUBLE,
  rowguid STRING,
  modified_date TIMESTAMP,
  _ingest_timestamp TIMESTAMP
);

CREATE TABLE tcc.staging.stg_sales_order_header (
  sales_order_id STRING,
  revision_number BIGINT,
  order_date DATE,
  due_date DATE,
  ship_date DATE,
  status BIGINT,
  online_order_flag BOOLEAN,
  sales_order_number STRING,
  purchase_order_number STRING,
  account_number STRING,
  customer_id STRING,
  sales_person_id STRING,
  territory_id STRING,
  bill_to_address_id STRING,
  ship_to_address_id STRING,
  ship_method_id STRING,
  credit_card_id STRING,
  credit_card_approval_code STRING,
  currency_rate_id STRING,
  sub_total DOUBLE,
  tax_amt DOUBLE,
  freight DOUBLE,
  total_due DOUBLE,
  comment STRING,
  rowguid STRING,
  modified_date TIMESTAMP,
  _ingest_timestamp TIMESTAMP
);

CREATE TABLE tcc.staging.stg_sales_order_header_sales_reason (
  sales_order_id STRING,
  sales_reason_id STRING,
  modified_date TIMESTAMP,
  _ingest_timestamp TIMESTAMP
);

CREATE TABLE tcc.staging.stg_sales_person (
  business_entity_id STRING,
  territory_id STRING,
  sales_quota DOUBLE,
  bonus DOUBLE,
  commission_pct DOUBLE,
  sales_ytd DOUBLE,
  sales_last_year DOUBLE,
  rowguid STRING,
  modified_date TIMESTAMP,
  _ingest_timestamp TIMESTAMP
);

CREATE TABLE tcc.staging.stg_sales_reason (
  sales_reason_id STRING,
  reason_name STRING,
  reason_type STRING,
  modified_date TIMESTAMP,
  _ingest_timestamp TIMESTAMP
);

CREATE TABLE tcc.staging.stg_sales_territory (
  territory_id STRING,
  territory_name STRING,
  country_region_code STRING,
  territory_group STRING,
  territory_sales_ydt DOUBLE,
  territory_sales_last_year DOUBLE,
  territory_cost_ytd DOUBLE,
  territory_cost_last_year DOUBLE,
  rowguid STRING,
  modified_date TIMESTAMP,
  _ingest_timestamp TIMESTAMP
);

CREATE TABLE tcc.staging.stg_shift (
  shift_id STRING,
  shift_name STRING,
  start_time TIMESTAMP,
  end_time TIMESTAMP,
  modified_date TIMESTAMP,
  _ingest_timestamp TIMESTAMP
);

CREATE TABLE tcc.staging.stg_ship_method (
  ship_method_id STRING,
  name STRING,
  ship_base DOUBLE,
  ship_rate DOUBLE,
  rowguid STRING,
  modified_date TIMESTAMP,
  _ingest_timestamp TIMESTAMP
);

CREATE TABLE tcc.staging.stg_special_offer (
  special_offer_id STRING,
  special_offer_description STRING,
  special_offer_discount_pct DOUBLE,
  special_offer_type STRING,
  special_offer_category STRING,
  special_offer_start_date STRING,
  special_offer_end_date STRING,
  special_offer_min_qty BIGINT,
  special_offer_max_qty BIGINT,
  rowguid STRING,
  modified_date TIMESTAMP,
  _ingest_timestamp TIMESTAMP
);

CREATE TABLE tcc.staging.stg_special_offer_product (
  special_offer_id STRING,
  product_id STRING,
  rowguid STRING,
  modified_date TIMESTAMP,
  _ingest_timestamp TIMESTAMP
);

CREATE TABLE tcc.staging.stg_state_province (
  state_province_id STRING,
  state_province_code STRING,
  country_region_code STRING,
  is_only_state_province_flag BOOLEAN,
  name STRING,
  territory_id STRING,
  rowguid STRING,
  modified_date TIMESTAMP,
  _ingest_timestamp TIMESTAMP
);

CREATE TABLE tcc.staging.stg_store (
  store_id STRING,
  store_name STRING,
  sales_person_id STRING,
  demographics STRING,
  rowguid STRING,
  modified_date TIMESTAMP,
  _ingest_timestamp TIMESTAMP
);

CREATE TABLE tcc.staging.stg_vendor (
  business_entity_id STRING,
  account_number STRING,
  name STRING,
  credit_rating BIGINT,
  preferred_vendor_status BOOLEAN,
  active_flag BOOLEAN,
  purchasing_web_service_u_r_l STRING,
  modified_date TIMESTAMP,
  _ingest_timestamp TIMESTAMP
);
