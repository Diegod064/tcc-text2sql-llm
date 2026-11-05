CREATE TABLE tcc.staging.stg_address (
  address_id STRING COMMENT 'Primary key.',
  address_line1 STRING COMMENT 'First street address line.',
  address_line2 STRING COMMENT 'Second street address line.',
  city STRING COMMENT 'Name of the city.',
  state_province_id STRING COMMENT 'Unique identification number for the state or province. Foreign key to stg_state_province.state_province_id.',
  postal_code STRING COMMENT 'Postal code for the street address.',
  spatial_location STRING COMMENT 'Latitude and longitude of this address.',
  rowguid STRING COMMENT 'ROWGUIDCOL number uniquely identifying the record. Used to support a merge replication sample.',
  modified_date TIMESTAMP COMMENT 'Date and time the record was last updated.',
  _ingest_timestamp TIMESTAMP COMMENT 'Date and time the data was extracted'
)
COMMENT 'Street address information for customers, employees, and vendors. Grain: one row per address (address_id).';

CREATE TABLE tcc.staging.stg_address_type (
  address_type_id STRING COMMENT 'Primary key.',
  name STRING COMMENT 'Address type description. For example, Billing, Home, or Shipping.',
  rowguid STRING COMMENT 'ROWGUIDCOL number uniquely identifying the record. Used to support a merge replication sample.',
  modified_date TIMESTAMP COMMENT 'Date and time the record was last updated.',
  _ingest_timestamp TIMESTAMP COMMENT 'Date and time the data was extracted'
)
COMMENT 'Types of addresses stored in the address table. Grain: one row per address type (address_type_id).';

CREATE TABLE tcc.staging.stg_business_entity (
  business_entity_id STRING COMMENT 'Primary key for all customers, vendors, and employees.',
  rowguid STRING COMMENT 'ROWGUIDCOL number uniquely identifying the record. Used to support a merge replication sample.',
  modified_date TIMESTAMP COMMENT 'Date and time the record was last updated.',
  _ingest_timestamp TIMESTAMP COMMENT 'Date and time the data was extracted'
)
COMMENT 'Source of the ID that connects vendors, customers, and employees with address and contact information. Grain: one row per business entity (business_entity_id).';

CREATE TABLE tcc.staging.stg_business_entity_address (
  business_entity_id STRING COMMENT 'Primary key. Foreign key to stg_business_entity.business_entity_id.',
  address_id STRING COMMENT 'Primary key. Foreign key to stg_address.address_id.',
  address_type_id STRING COMMENT 'Primary key. Foreign key to stg_address_type.address_type_id.',
  rowguid STRING COMMENT 'ROWGUIDCOL number uniquely identifying the record. Used to support a merge replication sample.',
  modified_date TIMESTAMP COMMENT 'Date and time the record was last updated.',
  _ingest_timestamp TIMESTAMP COMMENT 'Date and time the data was extracted'
)
COMMENT 'Staging table linking business entities to addresses. Grain: one row per business entity, address and address type (business_entity_id + address_id + address_type_id).';

CREATE TABLE tcc.staging.stg_business_entity_contact (
  business_entity_id STRING COMMENT 'Primary key. Foreign key to stg_business_entity.business_entity_id.',
  person_id STRING COMMENT 'Primary key. Foreign key to stg_person.business_entity_id.',
  contact_type_id STRING COMMENT 'Primary key. Foreign key to stg_contact_type.contact_type_id.',
  rowguid STRING COMMENT 'ROWGUIDCOL number uniquely identifying the record. Used to support a merge replication sample.',
  modified_date TIMESTAMP COMMENT 'Date and time the record was last updated.',
  _ingest_timestamp TIMESTAMP COMMENT 'Date and time the data was extracted'
)
COMMENT 'Cross-reference table mapping stores, vendors, and employees to people. Grain: one row per business entity, contact person and contact type (business_entity_id + person_id + contact_type_id).';

CREATE TABLE tcc.staging.stg_contact_type (
  contact_type_id STRING COMMENT 'Primary key.',
  name STRING COMMENT 'Contact type description.',
  modified_date TIMESTAMP COMMENT 'Date and time the record was last updated.',
  _ingest_timestamp TIMESTAMP COMMENT 'Date and time the data was extracted'
)
COMMENT 'Lookup table containing the types of business entity contacts. Grain: one row per contact type (contact_type_id).';

CREATE TABLE tcc.staging.stg_country_region (
  country_region_code STRING COMMENT 'ISO standard code for countries and regions.',
  name STRING COMMENT 'Country or region name.',
  modified_date TIMESTAMP COMMENT 'Date and time the record was last updated.',
  _ingest_timestamp TIMESTAMP COMMENT 'Date and time the data was extracted'
)
COMMENT 'Lookup table containing the ISO standard codes for countries and regions. Grain: one row per country or region (country_region_code).';

CREATE TABLE tcc.staging.stg_country_region_currency (
  country_region_code STRING COMMENT 'Code that identifies a country or region.',
  currency_code STRING COMMENT 'Code of the currency used in the corresponding country or region.',
  modified_date TIMESTAMP COMMENT 'Date when the record was last modified in the source system.',
  _ingest_timestamp TIMESTAMP COMMENT 'Date and time the data was extracted.'
)
COMMENT 'Staging model for the relationship between countries/regions and their associated currencies. Grain: one row per country or region and currency (country_region_code + currency_code).';

CREATE TABLE tcc.staging.stg_credit_card (
  credit_card_id STRING COMMENT 'Unique identifier for the credit card.',
  card_type STRING COMMENT 'Credit card name. Valores possíveis: SuperiorCard, Distinguish, ColonialVoice, Vista.',
  card_number STRING COMMENT 'Credit card number (partially masked or hashed in production environments).',
  exp_month BIGINT COMMENT 'Expiration month of the credit card.',
  exp_year BIGINT COMMENT 'Expiration year of the credit card.',
  modified_date TIMESTAMP COMMENT 'Date when the credit card information was last updated in the source system.',
  _ingest_timestamp TIMESTAMP COMMENT 'Date and time the data was extracted.'
)
COMMENT 'Staging model containing credit card information used by customers. Grain: one row per credit card (credit_card_id).';

CREATE TABLE tcc.staging.stg_currency (
  currency_code STRING COMMENT 'Three-letter ISO code that uniquely identifies the currency.',
  name STRING COMMENT 'Full name of the currency (e.g., ''US Dollar'', ''Euro'').',
  modified_date TIMESTAMP COMMENT 'Date when the currency information was last updated in the source system.',
  _ingest_timestamp TIMESTAMP COMMENT 'Date and time the data was extracted.'
)
COMMENT 'Staging model containing reference data for currencies. Grain: one row per currency (currency_code).';

CREATE TABLE tcc.staging.stg_currency_rate (
  currency_rate_id STRING COMMENT 'Unique identifier for the currency exchange rate record.',
  currency_rate_date STRING COMMENT 'Date the exchange rate applies to.',
  from_currency_code STRING COMMENT 'Currency code of the base currency (the currency being converted from).',
  to_currency_code STRING COMMENT 'Currency code of the target currency (the currency being converted to).',
  average_rate DOUBLE COMMENT 'Average exchange rate for the day.',
  end_of_day_rate DOUBLE COMMENT 'Exchange rate recorded at the end of the day.',
  modified_date TIMESTAMP COMMENT 'Date when the exchange rate information was last updated in the source system.',
  _ingest_timestamp TIMESTAMP COMMENT 'Date and time the data was extracted.'
)
COMMENT 'Staging model containing daily exchange rates between different currencies. Grain: one row per currency exchange rate (currency_rate_id).';

CREATE TABLE tcc.staging.stg_customer (
  customer_id STRING COMMENT 'Unique identifier for the customer.',
  person_id STRING COMMENT 'Identifier linking the customer to a person, if applicable.',
  store_id STRING COMMENT 'Identifier linking the customer to a store, if applicable.',
  territory_id STRING COMMENT 'Identifier for the sales territory assigned to the customer.',
  account_number STRING COMMENT 'Unique account number assigned to the customer.',
  rowguid STRING COMMENT 'Globally unique identifier (GUID) for the customer record.',
  modified_date TIMESTAMP COMMENT 'Date when the customer record was last updated in the source system.',
  _ingest_timestamp TIMESTAMP COMMENT 'Date and time the data was extracted.'
)
COMMENT 'Staging model containing customer information, including associations to person, store, and territory. Grain: one row per customer (customer_id).';

CREATE TABLE tcc.staging.stg_department (
  department_id STRING COMMENT 'Primary key.',
  department_name STRING COMMENT 'Name of the department.',
  group_name STRING COMMENT 'Name of the group to which the department belongs.',
  modified_date TIMESTAMP COMMENT 'Date and time the record was last updated.',
  _ingest_timestamp TIMESTAMP COMMENT 'Date and time the data was extracted'
)
COMMENT 'Staging table for department information. Grain: one row per department (department_id).';

CREATE TABLE tcc.staging.stg_email_address (
  business_entity_id STRING COMMENT 'Primary key. Person associated with this email address. Foreign key to stg_person.business_entity_id.',
  email_address_id STRING COMMENT 'Primary key. ID of this email address.',
  email_address STRING COMMENT 'E-mail address for the person.',
  rowguid STRING COMMENT 'ROWGUIDCOL number uniquely identifying the record. Used to support a merge replication sample.',
  modified_date TIMESTAMP COMMENT 'Date and time the record was last updated.',
  _ingest_timestamp TIMESTAMP COMMENT 'Date and time the data was extracted'
)
COMMENT 'Where to send a person email. Grain: one row per e-mail address of a person (business_entity_id + email_address_id).';

CREATE TABLE tcc.staging.stg_employee (
  business_entity_id STRING COMMENT 'Primary key. Foreign key to stg_person.business_entity_id.',
  national_id_number STRING COMMENT 'Unique national identification number such as a social security number.',
  login_id STRING COMMENT 'Network login.',
  organization_node STRING COMMENT 'Where the employee is located in corporate hierarchy.',
  organization_level BIGINT COMMENT 'The depth of the employee in the corporate hierarchy.',
  job_title STRING COMMENT 'Work title such as Buyer or Sales Representative.',
  birth_date DATE COMMENT 'Date of birth.',
  marital_status STRING COMMENT 'Marital status of the employee: M = Married, S = Single Valores possíveis: M, S.',
  gender STRING COMMENT 'Gender of the emploee: M = Male, F = Female Valores possíveis: M, F.',
  hire_date DATE COMMENT 'Employee hired on this date.',
  salaried_flag BOOLEAN COMMENT 'Job classification. false = hourly, not exempt from collective bargaining; true = salaried, exempt from collective bargaining. Valores possíveis: True, False.',
  vacation_hours BIGINT COMMENT 'Number of available vacation hours.',
  sick_leave_hours BIGINT COMMENT 'Number of available sick leave hours.',
  current_flag BOOLEAN COMMENT 'false = Inactive, true = Active',
  rowguid STRING COMMENT 'ROWGUIDCOL number uniquely identifying the record. Used to support a merge replication sample.',
  modified_date TIMESTAMP COMMENT 'Date and time the record was last updated.',
  _ingest_timestamp TIMESTAMP COMMENT 'Date and time the data was extracted'
)
COMMENT 'Staging table containing employee information. Grain: one row per employee (business_entity_id).';

CREATE TABLE tcc.staging.stg_employee_department_history (
  business_entity_id STRING COMMENT 'Employee identification number. Foreign key to stg_employee.business_entity_id.',
  department_id STRING COMMENT 'Department in which the employee worked including currently. Foreign key to stg_department.department_id.',
  shift_id STRING COMMENT 'Identifies which 8-hour shift the employee works. Foreign key to stg_shift.shift_id.',
  start_date DATE COMMENT 'Date the employee started work in the department.',
  end_date DATE COMMENT 'Date the employee left the department. NULL = Current department.',
  modified_date TIMESTAMP COMMENT 'Date and time the record was last updated.',
  _ingest_timestamp TIMESTAMP COMMENT 'Date and time the data was extracted'
)
COMMENT 'Staging table containing history of employee department assignments. Grain: one row per employee, department, shift and start date (business_entity_id + department_id + shift_id + start_date).';

CREATE TABLE tcc.staging.stg_employee_pay_history (
  business_entity_id STRING COMMENT 'Employee identification number. Foreign key to stg_employee.business_entity_id.',
  rate_change_date TIMESTAMP COMMENT 'Date the change in pay is effective',
  rate DOUBLE COMMENT 'Salary hourly rate.',
  pay_frequency BIGINT COMMENT '1 = Salary received monthly, 2 = Salary received biweekly',
  modified_date TIMESTAMP COMMENT 'Date and time the record was last updated.',
  _ingest_timestamp TIMESTAMP COMMENT 'Date and time the data was extracted'
)
COMMENT 'Staging table containing employee pay history records. Grain: one row per employee pay rate change (business_entity_id + rate_change_date).';

CREATE TABLE tcc.staging.stg_holidays (
  holiday_date DATE COMMENT 'A data específica do feriado.',
  holiday_name STRING COMMENT 'O nome oficial do feriado ou evento (em inglês).',
  season_category STRING COMMENT 'A categoria sazonal à qual o feriado pertence (e.g., ''Summer Season'', ''Holiday Season''). Valores possíveis: Summer Season, Holiday Season, Winter Season, Fall Season, Other.',
  is_high_sales_impact BOOLEAN COMMENT 'Indica se o feriado tem um alto impacto nas vendas (TRUE/FALSE).',
  is_federal_holiday BOOLEAN COMMENT 'Indica se o feriado é um feriado federal nos EUA (TRUE/FALSE).'
)
COMMENT 'Staging table contendo datas de feriados e eventos sazonais, categorizados por estação e impacto comercial. Grain: one row per holiday date.';

CREATE TABLE tcc.staging.stg_job_candidate (
  job_candidate_id STRING COMMENT 'Primary key.',
  business_entity_id STRING COMMENT 'Employee identification number if applicant was hired. Foreign key to stg_employee.business_entity_id.',
  resume STRING COMMENT 'Résumé in XML format.',
  modified_date TIMESTAMP COMMENT 'Date and time the record was last updated.',
  _ingest_timestamp TIMESTAMP COMMENT 'Date and time the data was extracted'
)
COMMENT 'Staging table containing job candidate details. Grain: one row per job candidate (job_candidate_id).';

CREATE TABLE tcc.staging.stg_person (
  business_entity_id STRING COMMENT 'Primary key.',
  person_type STRING COMMENT 'Primary type of person: SC = Store Contact, IN = Individual (retail) customer, SP = Sales person, EM = Employee (non-sales), VC = Vendor contact, GC = General contact Valores possíveis: SC, IN, SP, EM, VC, GC.',
  name_style BOOLEAN COMMENT 'false = first_name and last_name are stored in western style (first name, last name) order; true = eastern style (last name, first name) order.',
  title STRING COMMENT 'A courtesy title. For example, Mr. or Ms.',
  first_name STRING COMMENT 'First name of the person.',
  middle_name STRING COMMENT 'Middle name or middle initial of the person.',
  last_name STRING COMMENT 'Last name of the person.',
  suffix STRING COMMENT 'Surname suffix. For example, Sr. or Jr.',
  email_promotion BIGINT COMMENT '0 = Contact does not wish to receive e-mail promotions, 1 = Contact does wish to receive e-mail promotions from the company, 2 = Contact does wish to receive e-mail promotions from the company and selected partners.',
  additional_contact_info STRING COMMENT 'Additional contact information about the person stored in xml format.',
  demographics STRING COMMENT 'Personal information such as hobbies, and income collected from online shoppers. Used for sales analysis.',
  rowguid STRING COMMENT 'ROWGUIDCOL number uniquely identifying the record. Used to support a merge replication sample.',
  modified_date TIMESTAMP COMMENT 'Date and time the record was last updated.',
  _ingest_timestamp TIMESTAMP COMMENT 'Date and time the data was extracted'
)
COMMENT 'Human beings involved with the company: employees, customer contacts, and vendor contacts. Grain: one row per person (business_entity_id).';

CREATE TABLE tcc.staging.stg_person_credit_card (
  business_entity_id STRING COMMENT 'Unique identifier for the person (business entity) who owns the credit card.',
  credit_card_id STRING COMMENT 'Unique identifier for the credit card assigned to the person.',
  modified_date TIMESTAMP COMMENT 'Date when the person-credit card relationship was last updated in the source system.',
  _ingest_timestamp TIMESTAMP COMMENT 'Date and time the data was extracted.'
)
COMMENT 'Staging model mapping people (business entities) to their credit cards. Grain: one row per person and credit card (business_entity_id + credit_card_id).';

CREATE TABLE tcc.staging.stg_person_phone (
  business_entity_id STRING COMMENT 'Business entity identification number. Foreign key to stg_person.business_entity_id.',
  phone_number STRING COMMENT 'Telephone number identification number.',
  phone_number_type_id STRING COMMENT 'Kind of phone number. Foreign key to stg_phone_number_type.phone_number_type_id.',
  modified_date TIMESTAMP COMMENT 'Date and time the record was last updated.',
  _ingest_timestamp TIMESTAMP COMMENT 'Date and time the data was extracted'
)
COMMENT 'Staging table for storing phone numbers associated with business entities. Grain: one row per person, phone number and phone type (business_entity_id + phone_number + phone_number_type_id).';

CREATE TABLE tcc.staging.stg_phone_number_type (
  phone_number_type_id STRING COMMENT 'Primary key for telephone number type records.',
  name STRING COMMENT 'Name of the telephone number type',
  modified_date TIMESTAMP COMMENT 'Date and time the record was last updated.',
  _ingest_timestamp TIMESTAMP COMMENT 'Date and time the data was extracted'
)
COMMENT 'Staging table for types of phone numbers used in the system. Grain: one row per phone number type (phone_number_type_id).';

CREATE TABLE tcc.staging.stg_product (
  product_id STRING COMMENT 'Primary key.',
  product_name STRING COMMENT 'Name of the product.',
  product_number STRING COMMENT 'Unique product identification number.',
  make_flag BOOLEAN COMMENT 'false = product is purchased; true = product is manufactured in-house. Valores possíveis: True, False.',
  finished_goods_flag BOOLEAN COMMENT 'false = product is not a salable item; true = product is salable. Valores possíveis: True, False.',
  color STRING COMMENT 'Product color.',
  safety_stock_level BIGINT COMMENT 'Minimum inventory quantity.',
  reorder_point BIGINT COMMENT 'Inventory level that triggers a purchase order or work order.',
  standard_cost DOUBLE COMMENT 'Standard cost of the product.',
  list_price DOUBLE COMMENT 'Selling price.',
  product_size STRING COMMENT 'Product size.',
  size_unit_measure_code STRING COMMENT 'Unit of measure for Size column.',
  weight_unit_measure_code STRING COMMENT 'Unit of measure for Weight column.',
  product_weight DOUBLE COMMENT 'Product weight.',
  days_to_manufacture BIGINT COMMENT 'Number of days required to manufacture the product.',
  product_line STRING COMMENT 'Product line, a two-character code with a trailing space: ''R '' = Road, ''M '' = Mountain, ''T '' = Touring, ''S '' = Standard. Null when the product has no line. Valores possíveis: R , M , T , S .',
  product_class STRING COMMENT 'Product class, a two-character code with a trailing space: ''H '' = High, ''M '' = Medium, ''L '' = Low. Null when not classified. Valores possíveis: H , M , L .',
  product_style STRING COMMENT 'Product style, a two-character code with a trailing space: ''W '' = Womens, ''M '' = Mens, ''U '' = Universal. Null when not applicable. Valores possíveis: W , M , U .',
  product_subcategory_id STRING COMMENT 'Product is a member of this product subcategory. Foreign key to stg_product_subcategory.product_subcategory_id.',
  product_model_id STRING COMMENT 'Product is a member of this product model. The product model table is not part of this schema.',
  sell_start_date TIMESTAMP COMMENT 'Date the product was available for sale.',
  sell_end_date TIMESTAMP COMMENT 'Date the product was available for sale.',
  discontinued_date TIMESTAMP COMMENT 'Date the product was no longer available for sale.',
  rowguid STRING COMMENT 'Date the product was discontinued.',
  modified_date TIMESTAMP COMMENT 'Date and time the record was last updated.',
  _ingest_timestamp TIMESTAMP COMMENT 'Date and time the data was extracted'
)
COMMENT 'Staging table containing detailed information about products. Grain: one row per product (product_id).';

CREATE TABLE tcc.staging.stg_product_category (
  product_category_id STRING COMMENT 'Primary key.',
  product_category_name STRING COMMENT 'Category description.',
  rowguid STRING COMMENT 'Category description.',
  modified_date TIMESTAMP COMMENT 'Date and time the record was last updated.',
  _ingest_timestamp TIMESTAMP COMMENT 'Timestamp when the record was loaded into the raw layer.'
)
COMMENT 'Staging table containing product category details. Grain: one row per product category (product_category_id).';

CREATE TABLE tcc.staging.stg_product_subcategory (
  product_subcategory_id STRING COMMENT 'Primary key.',
  product_category_id STRING COMMENT 'Product category identification number. Foreign key to stg_product_category.product_category_id.',
  product_subcategory_name STRING COMMENT 'Subcategory description.',
  rowguid STRING COMMENT 'ROWGUIDCOL number uniquely identifying the record. Used to support a merge replication sample.',
  modified_date TIMESTAMP COMMENT 'Date and time the record was last updated.',
  _ingest_timestamp TIMESTAMP COMMENT 'Timestamp when the record was loaded into the raw layer.'
)
COMMENT 'Staging table containing product subcategory details. Grain: one row per product subcategory (product_subcategory_id).';

CREATE TABLE tcc.staging.stg_product_vendor (
  product_id STRING COMMENT 'Identifier for the product. Foreign key to stg_product.product_id.',
  business_entity_id STRING COMMENT 'Identifier for the vendor. Foreign key to stg_vendor.business_entity_id.',
  average_lead_time BIGINT COMMENT 'Average number of days between order and receipt from the vendor.',
  standard_price DOUBLE COMMENT 'Standard price agreed with the vendor for the product.',
  last_receipt_cost DOUBLE COMMENT 'Cost recorded for the last receipt of the product from the vendor.',
  last_receipt_date STRING COMMENT 'Date when the last receipt of the product from the vendor occurred.',
  min_order_qty BIGINT COMMENT 'Minimum quantity of product that can be ordered from the vendor.',
  max_order_qty BIGINT COMMENT 'Maximum quantity of product that can be ordered from the vendor.',
  on_order_qty BIGINT COMMENT 'Quantity of product currently on order from the vendor.',
  unit_measure_code STRING COMMENT 'Code representing the unit of measure for the product quantities.',
  modified_date TIMESTAMP COMMENT 'Date and time the record was last updated.',
  _ingest_timestamp TIMESTAMP COMMENT 'Date and time the data was extracted.'
)
COMMENT 'Staging table with vendor-specific information for products. Grain: one row per product and vendor (product_id + business_entity_id).';

CREATE TABLE tcc.staging.stg_purchase_order_detail (
  purchase_order_id STRING COMMENT 'Identifier linking the detail to the purchase order header.',
  purchase_order_detail_id STRING COMMENT 'Primary key identifying the purchase order detail line.',
  due_date STRING COMMENT 'Date when the ordered product is due to be received.',
  order_qty BIGINT COMMENT 'Quantity of the product ordered.',
  product_id STRING COMMENT 'Identifier of the product being ordered.',
  unit_price DOUBLE COMMENT 'Price per unit of the product.',
  line_total DOUBLE COMMENT 'Total cost for this line item (unit price multiplied by order quantity).',
  received_qty DOUBLE COMMENT 'Quantity of the product actually received.',
  rejected_qty DOUBLE COMMENT 'Quantity of the product rejected upon receipt.',
  stocked_qty DOUBLE COMMENT 'Quantity of the product stocked in inventory.',
  modified_date TIMESTAMP COMMENT 'Date and time the record was last updated.',
  _ingest_timestamp TIMESTAMP COMMENT 'Date and time the data was extracted.'
)
COMMENT 'Staging table with details of each purchase order line item. Grain: one row per purchase order line item (purchase_order_id + purchase_order_detail_id).';

CREATE TABLE tcc.staging.stg_purchase_order_header (
  purchase_order_id STRING COMMENT 'Primary key identifying the purchase order.',
  revision_number BIGINT COMMENT 'Number tracking revisions or updates to the purchase order.',
  status BIGINT COMMENT 'Current status of the purchase order: 1 = Pending; 2 = Approved; 3 = Rejected; 4 = Complete. Valores possíveis: 1, 2, 3, 4.',
  employee_id STRING COMMENT 'Identifier for the employee who created or is responsible for the purchase order.',
  vendor_id STRING COMMENT 'Identifier for the vendor supplying the purchase order.',
  ship_method_id STRING COMMENT 'Identifier for the shipping method used for the purchase order.',
  order_date STRING COMMENT 'Date the purchase order was created.',
  ship_date STRING COMMENT 'Date the purchase order was shipped.',
  sub_total DOUBLE COMMENT 'Subtotal amount before taxes and freight.',
  tax_amt DOUBLE COMMENT 'Tax amount applied to the purchase order.',
  freight DOUBLE COMMENT 'Freight or shipping charges associated with the purchase order.',
  total_due DOUBLE COMMENT 'Total amount due for the purchase order including taxes and freight.',
  modified_date TIMESTAMP COMMENT 'Date and time the record was last updated.',
  _ingest_timestamp TIMESTAMP COMMENT 'Date and time the data was extracted.'
)
COMMENT 'Staging table with header details of purchase orders. Grain: one row per purchase order (purchase_order_id).';

CREATE TABLE tcc.staging.stg_sales_order_detail (
  sales_order_id STRING COMMENT 'Primary key. Foreign key to stg_sales_order_header.sales_order_id.',
  sales_order_detail_id STRING COMMENT 'Primary key. One incremental unique number per product sold.',
  carrier_tracking_number STRING COMMENT 'Shipment tracking number supplied by the shipper.',
  order_qty BIGINT COMMENT 'Quantity ordered per product.',
  product_id STRING COMMENT 'Product sold to customer. Foreign key to stg_product.product_id.',
  special_offer_id STRING COMMENT 'Promotional code. Foreign key to stg_special_offer.special_offer_id.',
  unit_price DOUBLE COMMENT 'Selling price of a single product.',
  unit_price_discount DOUBLE COMMENT 'Discount amount.',
  line_total DOUBLE COMMENT 'Per product subtotal. Computed as unit_price * (1 - unit_price_discount) * order_qty.',
  rowguid STRING COMMENT 'ROWGUIDCOL number uniquely identifying the record. Used to support a merge replication sample.',
  modified_date TIMESTAMP COMMENT 'Date and time the record was last updated.',
  _ingest_timestamp TIMESTAMP COMMENT 'Date and time the data was extracted'
)
COMMENT 'Staging table containing details of each sales order line item. Grain: one row per sales order line item (sales_order_id + sales_order_detail_id); an order with several items appears in several rows.';

CREATE TABLE tcc.staging.stg_sales_order_header (
  sales_order_id STRING COMMENT 'Primary key.',
  revision_number BIGINT COMMENT 'Incremental number to track changes to the sales order over time.',
  order_date DATE COMMENT 'Dates the sales order was created.',
  due_date DATE COMMENT 'Date the order is due to the customer.',
  ship_date DATE COMMENT 'Date the order was shipped to the customer.',
  status BIGINT COMMENT 'Order current status. 1 = In process; 2 = Approved; 3 = Backordered; 4 = Rejected; 5 = Shipped; 6 = Cancelled Valores possíveis: 1, 2, 3, 4, 5, 6.',
  online_order_flag BOOLEAN COMMENT 'true = order placed online by the customer; false = order placed by a sales person. Valores possíveis: True, False.',
  sales_order_number STRING COMMENT 'Unique sales order identification number.',
  purchase_order_number STRING COMMENT 'Customer purchase order number reference.',
  account_number STRING COMMENT 'Financial accounting number reference.',
  customer_id STRING COMMENT 'Customer identification number. Foreign key to stg_customer.customer_id.',
  sales_person_id STRING COMMENT 'Sales person who created the sales order. Foreign key to stg_sales_person.business_entity_id.',
  territory_id STRING COMMENT 'Territory in which the sale was made. Foreign key to stg_sales_territory.territory_id.',
  bill_to_address_id STRING COMMENT 'Customer billing address. Foreign key to stg_address.address_id.',
  ship_to_address_id STRING COMMENT 'Customer shipping address. Foreign key to stg_address.address_id.',
  ship_method_id STRING COMMENT 'Shipping method. Foreign key to stg_ship_method.ship_method_id.',
  credit_card_id STRING COMMENT 'Credit card identification number. Foreign key to stg_credit_card.credit_card_id.',
  credit_card_approval_code STRING COMMENT 'Approval code provided by the credit card company.',
  currency_rate_id STRING COMMENT 'Currency exchange rate used. Foreign key to stg_currency_rate.currency_rate_id.',
  sub_total DOUBLE COMMENT 'Sales subtotal. Computed as SUM(stg_sales_order_detail.line_total) for the same sales_order_id.',
  tax_amt DOUBLE COMMENT 'Tax amount.',
  freight DOUBLE COMMENT 'Shipping cost.',
  total_due DOUBLE COMMENT 'Total due from customer. Computed as sub_total + tax_amt + freight.',
  comment STRING COMMENT 'Sales representative comments.',
  rowguid STRING COMMENT 'ROWGUIDCOL number uniquely identifying the record. Used to support a merge replication sample.',
  modified_date TIMESTAMP COMMENT 'Date and time the record was last updated.',
  _ingest_timestamp TIMESTAMP COMMENT 'Date and time the data was extracted'
)
COMMENT 'Staging table containing sales order header information. Grain: one row per sales order (sales_order_id).';

CREATE TABLE tcc.staging.stg_sales_order_header_sales_reason (
  sales_order_id STRING COMMENT 'Unique identifier of the sales order.',
  sales_reason_id STRING COMMENT 'Identifier for the reason associated with the sales order (e.g., promotion, advertising).',
  modified_date TIMESTAMP COMMENT 'Date when the relationship between sales order and sales reason was last modified.',
  _ingest_timestamp TIMESTAMP COMMENT 'Date and time the data was extracted.'
)
COMMENT 'Staging model that captures the relationship between sales orders and their corresponding sales reasons. Only online orders have reasons. Grain: one row per sales order and sales reason (sales_order_id + sales_reason_id); an order can have several reasons.';

CREATE TABLE tcc.staging.stg_sales_person (
  business_entity_id STRING COMMENT 'Unique identifier for the sales person in the business entity system.',
  territory_id STRING COMMENT 'Identifier of the sales territory assigned to the sales person.',
  sales_quota DOUBLE COMMENT 'Sales target or quota assigned to the sales person.',
  bonus DOUBLE COMMENT 'Bonus amount earned by the sales person.',
  commission_pct DOUBLE COMMENT 'Commission percentage applied to the sales made by the sales person.',
  sales_ytd DOUBLE COMMENT 'Total sales made by the sales person year-to-date.',
  sales_last_year DOUBLE COMMENT 'Total sales made by the sales person in the previous year.',
  rowguid STRING COMMENT 'Unique identifier for the row, used for replication purposes.',
  modified_date TIMESTAMP COMMENT 'Date when the sales person record was last modified.',
  _ingest_timestamp TIMESTAMP COMMENT 'Date and time the data was extracted.'
)
COMMENT 'Staging model containing detailed information about sales personnel, including quotas, commissions, and performance metrics. Grain: one row per sales person (business_entity_id).';

CREATE TABLE tcc.staging.stg_sales_reason (
  sales_reason_id STRING COMMENT 'Unique Identifier of sales reason',
  reason_name STRING COMMENT 'Reason of the sales',
  reason_type STRING COMMENT 'Category or type of sales reason Valores possíveis: Other, Marketing, Promotion.',
  modified_date TIMESTAMP COMMENT 'Data and time the last modified date in the database',
  _ingest_timestamp TIMESTAMP COMMENT 'Timestamp when the record was loaded into the raw layer.'
)
COMMENT 'Staging table with the reasons customers give for a sales order. Grain: one row per sales reason (sales_reason_id).';

CREATE TABLE tcc.staging.stg_sales_territory (
  territory_id STRING COMMENT 'Primary key.',
  territory_name STRING COMMENT 'Sales territory description',
  country_region_code STRING COMMENT 'ISO standard country or region code. Foreign key to stg_country_region.country_region_code.',
  territory_group STRING COMMENT 'Geographic area to which the sales territory belong. Valores possíveis: North America, Europe, Pacific.',
  territory_sales_ydt DOUBLE COMMENT 'Sales in the territory year to date.',
  territory_sales_last_year DOUBLE COMMENT 'Sales in the territory the previous year.',
  territory_cost_ytd DOUBLE COMMENT 'Business costs in the territory year to date.',
  territory_cost_last_year DOUBLE COMMENT 'Business costs in the territory the previous year.',
  rowguid STRING COMMENT 'ROWGUIDCOL number uniquely identifying the record. Used to support a merge replication sample.',
  modified_date TIMESTAMP COMMENT 'Date and time the record was last updated.',
  _ingest_timestamp TIMESTAMP COMMENT 'Date and time the data was extracted'
)
COMMENT 'Sales territories, with their country or region, territory group and sales and cost figures. Grain: one row per sales territory (territory_id).';

CREATE TABLE tcc.staging.stg_shift (
  shift_id STRING COMMENT 'Primary key.',
  shift_name STRING COMMENT 'Shift description.',
  start_time TIMESTAMP COMMENT 'Shift start time.',
  end_time TIMESTAMP COMMENT 'Shift end time.',
  modified_date TIMESTAMP COMMENT 'Date and time the record was last updated.',
  _ingest_timestamp TIMESTAMP COMMENT 'Date and time the data was extracted'
)
COMMENT 'Staging table containing shift details. Grain: one row per work shift (shift_id).';

CREATE TABLE tcc.staging.stg_ship_method (
  ship_method_id STRING COMMENT 'Primary key for shipping methods.',
  name STRING COMMENT 'Name or description of the shipping method.',
  ship_base DOUBLE COMMENT 'Base shipping charge for this method.',
  ship_rate DOUBLE COMMENT 'Additional shipping rate applied per unit or weight.',
  rowguid STRING COMMENT 'Unique identifier for the record used for replication.',
  modified_date TIMESTAMP COMMENT 'Date and time the record was last updated.',
  _ingest_timestamp TIMESTAMP COMMENT 'Date and time the data was extracted.'
)
COMMENT 'Staging table containing shipping method details. Grain: one row per shipping method (ship_method_id).';

CREATE TABLE tcc.staging.stg_special_offer (
  special_offer_id STRING COMMENT 'Unique identifier for the special offer.',
  special_offer_description STRING COMMENT 'Description of the special offer.',
  special_offer_discount_pct DOUBLE COMMENT 'Discount percentage applied by the special offer.',
  special_offer_type STRING COMMENT 'Discount type category. Valores possíveis: Volume Discount, Seasonal Discount, Excess Inventory, New Product, Discontinued Product, No Discount.',
  special_offer_category STRING COMMENT 'Group the discount applies to. Valores possíveis: Reseller, Customer, No Discount.',
  special_offer_start_date STRING COMMENT 'Start date of the special offer (format: YYYY-MM-DD).',
  special_offer_end_date STRING COMMENT 'End date of the special offer (format: YYYY-MM-DD).',
  special_offer_min_qty BIGINT COMMENT 'Minimum quantity required to qualify for the special offer.',
  special_offer_max_qty BIGINT COMMENT 'Maximum quantity allowed to qualify for the special offer.',
  rowguid STRING COMMENT 'Unique row identifier used for replication.',
  modified_date TIMESTAMP COMMENT 'Timestamp of the last modification to the special offer record.',
  _ingest_timestamp TIMESTAMP COMMENT 'Date and time when the data was extracted.'
)
COMMENT 'Staging table containing special offer details. Grain: one row per special offer (special_offer_id).';

CREATE TABLE tcc.staging.stg_special_offer_product (
  special_offer_id STRING COMMENT 'Identifier for the special offer. Foreign key to stg_special_offer.special_offer_id.',
  product_id STRING COMMENT 'Identifier for the product. Foreign key to stg_product.product_id.',
  rowguid STRING COMMENT 'Unique identifier for the record used for replication.',
  modified_date TIMESTAMP COMMENT 'Date and time when the record was last updated.',
  _ingest_timestamp TIMESTAMP COMMENT 'Date and time the data was extracted.'
)
COMMENT 'Staging table linking special offers to products. Grain: one row per special offer and product (special_offer_id + product_id).';

CREATE TABLE tcc.staging.stg_state_province (
  state_province_id STRING COMMENT 'Primary key.',
  state_province_code STRING COMMENT 'ISO standard state or province code.',
  country_region_code STRING COMMENT 'ISO standard country or region code. Foreign key to stg_country_region.country_region_code.',
  is_only_state_province_flag BOOLEAN COMMENT 'false = state_province_code exists; true = state_province_code unavailable, using country_region_code.',
  name STRING COMMENT 'State or province description.',
  territory_id STRING COMMENT 'ID of the territory in which the state or province is located. Foreign key to stg_sales_territory.territory_id.',
  rowguid STRING COMMENT 'ROWGUIDCOL number uniquely identifying the record. Used to support a merge replication sample.',
  modified_date TIMESTAMP COMMENT 'Date and time the record was last updated.',
  _ingest_timestamp TIMESTAMP COMMENT 'Date and time the data was extracted'
)
COMMENT 'State and province lookup table. Grain: one row per state or province (state_province_id).';

CREATE TABLE tcc.staging.stg_store (
  store_id STRING COMMENT 'Unique identifier for the store, converted to string.',
  store_name STRING COMMENT 'Name of the store.',
  sales_person_id STRING COMMENT 'Identifier of the salesperson responsible for the store, converted to string.',
  demographics STRING COMMENT 'Demographic information related to the store, stored as xml.',
  rowguid STRING COMMENT 'Unique identifier for the row in the source system, stored as string.',
  modified_date TIMESTAMP COMMENT 'Timestamp of the last modification applied to the store record.',
  _ingest_timestamp TIMESTAMP COMMENT 'Timestamp indicating when the record was ingested into the system.'
)
COMMENT 'This model transforms the raw sales store data into a cleaned and standardized format, ensuring consistent data types for store information, salesperson references, demographics, and metadata. Grain: one row per store (store_id).';

CREATE TABLE tcc.staging.stg_vendor (
  business_entity_id STRING COMMENT 'Unique identifier for the vendor. Foreign key to stg_business_entity.business_entity_id.',
  account_number STRING COMMENT 'Vendor''s account number used for transactions.',
  name STRING COMMENT 'Name of the vendor.',
  credit_rating BIGINT COMMENT 'Credit rating score of the vendor.',
  preferred_vendor_status BOOLEAN COMMENT 'Indicates if the vendor is preferred (true) or not (false).',
  active_flag BOOLEAN COMMENT 'Indicates if the vendor is currently active (true) or inactive (false).',
  purchasing_web_service_u_r_l STRING COMMENT 'URL of the vendor''s purchasing web service.',
  modified_date TIMESTAMP COMMENT 'Date and time the record was last updated.',
  _ingest_timestamp TIMESTAMP COMMENT 'Date and time the data was extracted.'
)
COMMENT 'Staging table containing vendor details. Grain: one row per vendor (business_entity_id).';
