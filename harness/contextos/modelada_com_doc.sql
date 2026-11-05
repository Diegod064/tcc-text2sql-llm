CREATE TABLE tcc.marts.bdg_sales_reason (
  sales_order_id STRING COMMENT 'Identifier of sales order. Foreign key to fct_sales_order_lines.sales_order_id.',
  sales_reason_id STRING COMMENT 'Identifier of sales reason',
  reason_name STRING COMMENT 'Reason of the sales',
  reason_type STRING COMMENT 'Category or type of sales reason Valores possíveis: Other, Marketing, Promotion.'
)
COMMENT 'Bridge table between sales orders and the reasons customers gave for the purchase. Only online orders have reasons. An order can have several reasons, so joining this table to fct_sales_order_lines repeats each line item once per reason: to sum amounts by reason, aggregate the line items per order first, or join to fct_sales_orders (one row per order). Grain: one row per sales order and sales reason (sales_order_id + sales_reason_id); an order can have several reasons.';

CREATE TABLE tcc.marts.dim_address (
  address_id STRING COMMENT 'Primary key.',
  address_type STRING COMMENT 'Type of address. Valores possíveis: Home, Main Office, Shipping.',
  postal_code STRING COMMENT 'Postal code for the street address.',
  address_line1 STRING COMMENT 'First street address line.',
  address_line2 STRING COMMENT 'Second street address line.',
  city STRING COMMENT 'Name of the city.',
  state_province_name STRING COMMENT 'Name of the state or province.',
  country_region_name STRING COMMENT 'Name of the country or region.'
)
COMMENT 'Dimension table with the addresses used as ship-to address of the sales orders (fct_sales_order_lines.ship_to_address_id). Grain: one row per address (address_id).';

CREATE TABLE tcc.marts.dim_customer (
  customer_id STRING COMMENT 'Unique identifier for each customer.',
  business_entity_id STRING COMMENT 'Identifier of the person linked to the customer (null for customers that are stores without a person). Not a key to another table of this schema.',
  store_name STRING COMMENT 'Name of the store, for customers that are stores (resellers); null for individual customers.',
  customer_territory_name STRING COMMENT 'Sales territory where the customer is registered. For sales by territory, use the order''s territory (fct_sales_order_lines.territory_id joined to dim_territory); this column also covers customers without orders.',
  customer_territory_group STRING COMMENT 'Geographic group of the customer''s registered sales territory. Valores possíveis: North America, Europe, Pacific.',
  customer_country_region_code STRING COMMENT 'ISO code of the country or region of the customer''s registered sales territory.',
  account_number STRING COMMENT 'Customer account number.',
  first_name STRING COMMENT 'Customer''s first name.',
  middle_name STRING COMMENT 'Customer''s middle name.',
  last_name STRING COMMENT 'Customer''s last name.',
  suffix STRING COMMENT 'Suffix of the customer’s name (e.g., Jr., Sr., III).',
  full_name STRING COMMENT 'Concatenation of first, middle, and last names.',
  email_promotion BIGINT COMMENT 'Indicates if the customer receives email promotions.',
  email_address STRING COMMENT 'Customer''s email address.',
  person_type_description STRING COMMENT 'Type of the person linked to the customer. Null for customers that are stores without a person. Valores possíveis: Individual (retail) customer, Store Contact.'
)
COMMENT 'Dimension table containing customer information: name, contact data, the store (for store customers) and the sales territory where the customer is registered. Grain: one row per customer (customer_id).';

CREATE TABLE tcc.marts.dim_dates (
  date_key INT COMMENT 'Surrogate primary key in YYYYMMDD format.',
  full_date DATE COMMENT 'Full date value (DATE).',
  day_of_week_iso_number INT COMMENT 'ISO day of week number (Monday=1, Sunday=7).',
  day_of_week_name STRING COMMENT 'Full weekday name (e.g., Monday, Tuesday).',
  day_of_week_short_name STRING COMMENT 'Abbreviated weekday name (e.g., Mon, Tue).',
  day_of_month_number INT COMMENT 'Numeric day of the month (1-31).',
  day_of_year_number INT COMMENT 'Day number within the year (1-365/366).',
  week_of_year_number INT COMMENT 'Week number of the year.',
  week_start_date DATE COMMENT 'Start date of the week (Monday).',
  week_end_date DATE COMMENT 'End date of the week (Sunday).',
  month_number INT COMMENT 'Numeric month (1-12).',
  month_name STRING COMMENT 'Full month name (e.g., January).',
  month_short_name STRING COMMENT 'Abbreviated month name (e.g., Jan).',
  month_start_date DATE COMMENT 'First day of the month.',
  month_end_date DATE COMMENT 'Last day of the month.',
  week_number_in_month INT COMMENT 'Week number within the month.',
  is_first_day_of_month BOOLEAN COMMENT 'True if the date is the first day of the month.',
  is_last_day_of_month BOOLEAN COMMENT 'True if the date is the last day of the month.',
  quarter_number INT COMMENT 'Quarter of the year (1-4).',
  quarter_name STRING COMMENT 'Quarter label (e.g., Q1).',
  quarter_start_date DATE COMMENT 'First day of the quarter.',
  quarter_end_date DATE COMMENT 'Last day of the quarter.',
  semester_number INT COMMENT 'Semester of the year (1=H1, 2=H2).',
  semester_name STRING COMMENT 'Semester label (H1 or H2).',
  year_number INT COMMENT 'Year number.',
  year_start_date DATE COMMENT 'First day of the year.',
  year_end_date DATE COMMENT 'Last day of the year.',
  is_holiday BOOLEAN COMMENT 'True if the date is a holiday.',
  holiday_name STRING COMMENT 'Name of the holiday, if applicable.',
  is_business_day BOOLEAN COMMENT 'True if a business day (weekday and not holiday).',
  is_weekend BOOLEAN COMMENT 'True if the date is weekend (Saturday or Sunday).',
  year_month_string STRING COMMENT 'Year and month formatted as YYYY-MM.',
  year_month_numeric INT COMMENT 'Numeric year and month in YYYYMM format.',
  month_year_name STRING COMMENT 'Month and year as text (e.g., January 2025).',
  quarter_year_name STRING COMMENT 'Quarter and year as text (e.g., Q1-2025).',
  iso_week_day_string STRING COMMENT 'ISO week and weekday string (e.g., 2025-W29-2).'
)
COMMENT 'Date dimension containing daily, weekly, monthly, quarterly, semiannual, and yearly granularities. Includes holidays, weekends and business days. Day and month names are in English. The same dimension serves the three dates of a sales order: join full_date to fct_sales_order_lines.order_date, due_date or ship_date. Grain: one row per calendar day (full_date).';

CREATE TABLE tcc.marts.dim_offer_detail (
  special_offer_id STRING COMMENT 'Unique identifier for each special offer.',
  special_offer_description STRING COMMENT 'Textual description of the special offer.',
  special_offer_type STRING COMMENT 'Discount type category. Valores possíveis: Volume Discount, Seasonal Discount, Excess Inventory, New Product, Discontinued Product, No Discount.',
  special_offer_category STRING COMMENT 'Group the discount applies to. Valores possíveis: Reseller, Customer, No Discount.',
  special_offer_min_qty BIGINT COMMENT 'Minimum quantity required to apply the special offer.',
  special_offer_max_qty BIGINT COMMENT 'Maximum quantity allowed under the special offer.'
)
COMMENT 'Dimensional table containing detailed information about special offers. Grain: one row per special offer (special_offer_id).';

CREATE TABLE tcc.marts.dim_product (
  product_id STRING COMMENT 'Unique identifier for each product.',
  product_name STRING COMMENT 'Name of the product.',
  product_color STRING COMMENT 'Color of the product.',
  product_size STRING COMMENT 'Size of the product.',
  product_weight DOUBLE COMMENT 'Weight of the product.',
  subcategory_name STRING COMMENT 'Name of the product subcategory.',
  product_category_name STRING COMMENT 'Name of the product category.'
)
COMMENT 'Dimensional table containing product information, including category and subcategory details. Grain: one row per product (product_id).';

CREATE TABLE tcc.marts.dim_sales_person (
  business_entity_id STRING COMMENT 'Unique identifier for each sales person. Referenced by fct_sales_order_lines.sales_person_id.',
  first_name STRING COMMENT 'First name of the sales person.',
  middle_name STRING COMMENT 'Middle name or initial of the sales person.',
  last_name STRING COMMENT 'Last name of the sales person.',
  suffix STRING COMMENT 'Name suffix (e.g., Jr.).',
  full_name STRING COMMENT 'Full name of the sales person (first, middle and last name).',
  email_promotion BIGINT COMMENT 'Email promotion preference: 0 = does not wish to receive e-mail promotions; 1 = wishes to receive e-mail promotions from the company; 2 = wishes to receive e-mail promotions from the company and selected partners.',
  email_address STRING COMMENT 'E-mail address of the sales person.',
  job_title STRING COMMENT 'Job title of the sales person.',
  gender STRING COMMENT 'Gender of the sales person: M = Male, F = Female. Valores possíveis: M, F.',
  sales_quota DOUBLE COMMENT 'Sales quota assigned to the sales person.',
  commission_pct DOUBLE COMMENT 'Commission percentage for the sales person.'
)
COMMENT 'Dimensional table containing information about sales personnel. Grain: one row per sales person (business_entity_id).';

CREATE TABLE tcc.marts.dim_store (
  store_id STRING COMMENT 'Unique identifier for the store, converted to string.',
  store_name STRING COMMENT 'Name of the store.',
  assigned_sales_person_name STRING COMMENT 'Full name of the sales person responsible for the store account. It can differ from the sales person of each order (fct_sales_order_lines.sales_person_id).'
)
COMMENT 'Dimension table with the stores (resellers) that buy from the company. Grain: one row per store (store_id).';

CREATE TABLE tcc.marts.dim_territory (
  territory_id STRING COMMENT 'Unique identifier for the sales territory.',
  territory_name STRING COMMENT 'Name of the sales territory.',
  country_region_code STRING COMMENT 'Code representing the country or region of the territory.',
  territory_group STRING COMMENT 'Geographic area to which the sales territory belongs. Valores possíveis: North America, Europe, Pacific.'
)
COMMENT 'Dimensional model containing territory-related information for sales analysis. Grain: one row per sales territory (territory_id).';

CREATE TABLE tcc.marts.fct_sales_order_lines (
  sales_order_lines_sk STRING COMMENT 'Surrogate key for sales order line items, derived from the combination of ''sales_order_id'' and ''sales_order_detail_id''.',
  sales_order_id STRING COMMENT 'Identifier of the sales order; it repeats on every line item row of the same order.',
  sales_order_detail_id STRING COMMENT 'Identifier of the sales order line item, unique across all orders.',
  product_id STRING COMMENT 'Identifier for the product being sold. Foreign key to dim_product.product_id.',
  customer_id STRING COMMENT 'Identifier for the customer who placed the order. Foreign key to dim_customer.customer_id.',
  store_id STRING COMMENT 'Identifier of the store (reseller) that placed the order; null for orders of individual customers. Foreign key to dim_store.store_id.',
  sales_person_id STRING COMMENT 'Identifier of the sales person associated with the order; null for online orders. Foreign key to dim_sales_person.business_entity_id.',
  territory_id STRING COMMENT 'Identifier for the sales territory associated with the order. Foreign key to dim_territory.territory_id.',
  ship_to_address_id STRING COMMENT 'Identifier of the shipping address of the order. Foreign key to dim_address.address_id.',
  order_date DATE COMMENT 'Date when the order was placed. Joins to dim_dates.full_date.',
  due_date DATE COMMENT 'Date when the order is scheduled to be fulfilled. Joins to dim_dates.full_date.',
  ship_date DATE COMMENT 'Date when the order was shipped. Joins to dim_dates.full_date.',
  special_offer_id STRING COMMENT 'Identifier of the special offer applied to the line item. Foreign key to dim_offer_detail.special_offer_id.',
  order_qty BIGINT COMMENT 'Quantity of the product ordered.',
  unit_price DOUBLE COMMENT 'Price per unit of the product at the time of the order.',
  unit_price_discount DOUBLE COMMENT 'Discount on the unit price, as a fraction (0.02 = 2%).',
  gross_amount DOUBLE COMMENT 'Total amount before any additional charges or discounts (unit_price * order_qty).',
  net_amount DOUBLE COMMENT 'Net amount after applying the discount (order_qty * unit_price * (1 - unit_price_discount)).',
  carrier_tracking_number STRING COMMENT 'Tracking number provided by the carrier for shipment.',
  status STRING COMMENT 'Status of the sales order, decoded from the source status code. Valores possíveis: In process, Approved, Backordered, Rejected, Shipped, Cancelled, Unknown.',
  sales_channel STRING COMMENT 'Sales channel of the order (text, not boolean): ''Online'' when placed by the customer on the website, ''Sales person'' when placed by a sales person for a store. Valores possíveis: Online, Sales person, Unknown.',
  account_number STRING COMMENT 'Customer''s account number used for the transaction.',
  freight_allocated DOUBLE COMMENT 'Freight of the order allocated to the line item, proportionally to its net_amount; the sum over the items of an order equals the order freight.',
  tax_allocated DOUBLE COMMENT 'Tax of the order allocated to the line item, proportionally to its net_amount; the sum over the items of an order equals the order tax.',
  payment_type STRING COMMENT 'Payment type: ''Credit Card'' when the order has a credit card registered; ''Other'' when it has none (another payment method, not detailed in the source). Valores possíveis: Credit Card, Other.'
)
COMMENT 'Fact table of sales order line items, combining data from sales order headers and details. Grain: one row per sales order line item (sales_order_id + sales_order_detail_id); an order with several items appears in several rows, so to count orders use COUNT(DISTINCT sales_order_id). Order-level values (freight, tax) are allocated to the line items and can be summed. For order-level questions (counting orders, shares of orders, order totals) fct_sales_orders has one row per order.';

CREATE TABLE tcc.marts.fct_sales_orders (
  sales_orders_sk STRING COMMENT 'Surrogate key for sales orders, derived from ''sales_order_id''.',
  sales_order_id STRING COMMENT 'Identifier of the sales order, unique in this table (one row per order). Joins to fct_sales_order_lines.sales_order_id and bdg_sales_reason.sales_order_id.',
  customer_id STRING COMMENT 'Identifier for the customer who placed the order. Foreign key to dim_customer.customer_id.',
  store_id STRING COMMENT 'Identifier of the store (reseller) that placed the order; null for orders of individual customers. Foreign key to dim_store.store_id.',
  sales_person_id STRING COMMENT 'Identifier of the sales person associated with the order; null for online orders. Foreign key to dim_sales_person.business_entity_id.',
  territory_id STRING COMMENT 'Identifier for the sales territory associated with the order. Foreign key to dim_territory.territory_id.',
  ship_to_address_id STRING COMMENT 'Identifier of the shipping address of the order. Foreign key to dim_address.address_id.',
  order_date DATE COMMENT 'Date when the order was placed. Joins to dim_dates.full_date.',
  due_date DATE COMMENT 'Date when the order is scheduled to be fulfilled. Joins to dim_dates.full_date.',
  ship_date DATE COMMENT 'Date when the order was shipped. Joins to dim_dates.full_date.',
  status STRING COMMENT 'Status of the sales order, decoded from the source status code. Valores possíveis: In process, Approved, Backordered, Rejected, Shipped, Cancelled, Unknown.',
  sales_channel STRING COMMENT 'Sales channel of the order (text, not boolean): ''Online'' when placed by the customer on the website, ''Sales person'' when placed by a sales person for a store. Valores possíveis: Online, Sales person, Unknown.',
  payment_type STRING COMMENT 'Payment type: ''Credit Card'' when the order has a credit card registered; ''Other'' when it has none (another payment method, not detailed in the source). Valores possíveis: Credit Card, Other.',
  account_number STRING COMMENT 'Customer''s account number used for the transaction.',
  number_of_lines BIGINT COMMENT 'Number of line items in the order.',
  total_order_qty BIGINT COMMENT 'Total quantity of products in the order (sum of order_qty of its line items).',
  gross_amount DOUBLE COMMENT 'Gross amount of the order before discounts: sum of order_qty * unit_price of its line items.',
  discount_amount DOUBLE COMMENT 'Discount amount of the order: gross_amount - net_amount.',
  net_amount DOUBLE COMMENT 'Net amount of the order after discounts (sum of the line items'' net amount); equals the order subtotal, before tax and freight.',
  tax_amt DOUBLE COMMENT 'Tax amount of the order.',
  freight DOUBLE COMMENT 'Freight (shipping cost) of the order.',
  total_due DOUBLE COMMENT 'Total amount due for the order: net_amount + tax_amt + freight.'
)
COMMENT 'Fact table of sales orders at order level. Grain: one row per sales order (sales_order_id). Use it for order-level questions: counting orders, shares of orders, freight, tax and order totals. For questions by product or line item use fct_sales_order_lines, which has one row per line item of the same orders.';
