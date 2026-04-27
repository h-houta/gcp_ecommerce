-- =============================================================================
-- BigQuery DDL: Dimension Tables
-- Project: Ecommerce GCP Data Pipeline
-- Purpose: Star schema dimensions for e-commerce order analytics
-- Dataset: ecommerce_dw
-- =============================================================================

-- =============================================================================
-- dim_customers
-- Source: derived from orders (deduplicated on CustID)
-- Grain: one row per customer
-- PII: raw email/phone NOT stored — only SHA-256 hashes
-- =============================================================================

CREATE OR REPLACE TABLE `ecommerce_dw.dim_customers` (
    customer_key    INT64 NOT NULL,     -- surrogate key
    CustID          STRING NOT NULL,    -- natural key
    CasID           STRING,
    email_hash      STRING,             -- SHA-256 hex of lowercased email
    phone_hash      STRING,             -- SHA-256 hex of phone
    Region          STRING
);

-- =============================================================================
-- dim_regions
-- Source: derived from orders (deduplicated on Region)
-- Grain: one row per Egyptian governorate
-- =============================================================================

CREATE OR REPLACE TABLE `ecommerce_dw.dim_regions` (
    region_key      INT64 NOT NULL,
    Region          STRING NOT NULL,
    country         STRING DEFAULT 'EG'
);

-- =============================================================================
-- dim_categories
-- Source: derived from orders (deduplicated on Cat1 + Cat2)
-- Grain: one row per product category hierarchy
-- =============================================================================

CREATE OR REPLACE TABLE `ecommerce_dw.dim_categories` (
    category_key    INT64 NOT NULL,
    Cat1            STRING NOT NULL,    -- top-level category
    Cat2            STRING              -- sub-category
);

-- =============================================================================
-- dim_vouchers
-- Source: derived from orders (deduplicated on V_Code)
-- Grain: one row per voucher code
-- =============================================================================

CREATE OR REPLACE TABLE `ecommerce_dw.dim_vouchers` (
    voucher_key     INT64 NOT NULL,
    V_Code          STRING NOT NULL,
    V_Name          STRING,
    V_Use           STRING,
    V_Prefix        STRING
);

-- =============================================================================
-- dim_dates
-- Source: generated sequence (covers 2023-01-01 → 2025-12-31)
-- Grain: one row per calendar date
-- =============================================================================

CREATE OR REPLACE TABLE `ecommerce_dw.dim_dates` (
    date_key        INT64 NOT NULL,     -- YYYYMMDD integer key
    full_date       DATE NOT NULL,
    year            INT64,
    quarter         INT64,
    month           INT64,
    month_name      STRING,
    day_of_month    INT64,
    day_of_week     INT64,              -- 1=Sunday ... 7=Saturday
    day_name        STRING,
    week_of_year    INT64,
    is_weekend      BOOL,
    is_month_start  BOOL,
    is_month_end    BOOL
);

-- Populate dim_dates for range 2023-2025
INSERT INTO `ecommerce_dw.dim_dates`
SELECT
    CAST(FORMAT_DATE('%Y%m%d', d) AS INT64)         AS date_key,
    d                                                AS full_date,
    EXTRACT(YEAR FROM d)                             AS year,
    EXTRACT(QUARTER FROM d)                          AS quarter,
    EXTRACT(MONTH FROM d)                            AS month,
    FORMAT_DATE('%B', d)                             AS month_name,
    EXTRACT(DAY FROM d)                              AS day_of_month,
    EXTRACT(DAYOFWEEK FROM d)                        AS day_of_week,
    FORMAT_DATE('%A', d)                             AS day_name,
    EXTRACT(ISOWEEK FROM d)                          AS week_of_year,
    EXTRACT(DAYOFWEEK FROM d) IN (1, 7)              AS is_weekend,
    EXTRACT(DAY FROM d) = 1                          AS is_month_start,
    d = LAST_DAY(d)                                  AS is_month_end
FROM
    UNNEST(GENERATE_DATE_ARRAY('2023-01-01', '2025-12-31')) AS d;
