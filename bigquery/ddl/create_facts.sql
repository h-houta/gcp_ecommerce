-- =============================================================================
-- BigQuery DDL: Fact Tables
-- Project: Ecommerce GCP Data Pipeline
-- Purpose: Order facts for e-commerce analytics
-- Prerequisites: run create_dimensions.sql first
-- Dataset: ecommerce_dw
-- =============================================================================

-- =============================================================================
-- fact_orders
-- Source: curated orders (Dataflow output)
-- Grain: one row per order line item (OrderID + Item_ID)
-- =============================================================================

CREATE OR REPLACE TABLE `ecommerce_dw.fact_orders` (
    OrderDate           DATE,
    OrderID             STRING NOT NULL,
    OrderNo             STRING,
    CasID               STRING,
    CustID              STRING NOT NULL,
    email_hash          STRING,
    phone_hash          STRING,
    Region              STRING,

    -- Item counts
    GrossItems          INT64,
    ValidItems          INT64,
    NetItems            INT64,

    -- Monetary (original currency)
    GMV                 FLOAT64,        -- Gross Merchandise Value
    VMV                 FLOAT64,        -- Valid Merchandise Value
    NMV                 FLOAT64,        -- Net Merchandise Value
    Shipping            FLOAT64,
    GVV                 FLOAT64,        -- Gross Voucher Value
    VVV                 FLOAT64,        -- Valid Voucher Value
    NVV                 FLOAT64,        -- Net Voucher Value

    -- USD-converted
    gmv_usd             FLOAT64,
    nmv_usd             FLOAT64,

    -- Voucher attributes
    V_Name              STRING,
    V_Code              STRING,
    V_Use               STRING,
    V_Prefix            STRING,

    -- Product attributes
    Item_ID             STRING,
    Cat1                STRING,
    Cat2                STRING,
    SKU                 STRING,

    -- Partition fields
    year                INT64,
    month               INT64,
    date_key            INT64
)
PARTITION BY DATE_TRUNC(OrderDate, MONTH)
CLUSTER BY Region, Cat1;
