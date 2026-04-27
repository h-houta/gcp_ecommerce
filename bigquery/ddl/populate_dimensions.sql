-- =============================================================================
-- Populate dimension tables from fact_orders
-- Run AFTER Dataflow ETL loads fact_orders
-- =============================================================================

-- dim_customers: deduplicate on CustID
INSERT INTO `ecommerce_dw.dim_customers` (customer_key, CustID, CasID, email_hash, phone_hash, Region)
SELECT
    ROW_NUMBER() OVER (ORDER BY CustID) AS customer_key,
    CustID,
    ANY_VALUE(CasID)       AS CasID,
    ANY_VALUE(email_hash)  AS email_hash,
    ANY_VALUE(phone_hash)  AS phone_hash,
    ANY_VALUE(Region)      AS Region
FROM `ecommerce_dw.fact_orders`
WHERE CustID IS NOT NULL
GROUP BY CustID;

-- dim_regions: deduplicate on Region
INSERT INTO `ecommerce_dw.dim_regions` (region_key, Region, country)
SELECT
    ROW_NUMBER() OVER (ORDER BY Region) AS region_key,
    Region,
    'EG' AS country
FROM (SELECT DISTINCT Region FROM `ecommerce_dw.fact_orders` WHERE Region IS NOT NULL);

-- dim_categories: deduplicate on Cat1 + Cat2
INSERT INTO `ecommerce_dw.dim_categories` (category_key, Cat1, Cat2)
SELECT
    ROW_NUMBER() OVER (ORDER BY Cat1, Cat2) AS category_key,
    Cat1,
    Cat2
FROM (SELECT DISTINCT Cat1, Cat2 FROM `ecommerce_dw.fact_orders` WHERE Cat1 IS NOT NULL);

-- dim_vouchers: deduplicate on V_Code
INSERT INTO `ecommerce_dw.dim_vouchers` (voucher_key, V_Code, V_Name, V_Use, V_Prefix)
SELECT
    ROW_NUMBER() OVER (ORDER BY V_Code) AS voucher_key,
    V_Code,
    ANY_VALUE(V_Name)   AS V_Name,
    ANY_VALUE(V_Use)    AS V_Use,
    ANY_VALUE(V_Prefix) AS V_Prefix
FROM `ecommerce_dw.fact_orders`
WHERE V_Code IS NOT NULL AND V_Code != ''
GROUP BY V_Code;
