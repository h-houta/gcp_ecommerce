# Data Dictionary — Ecommerce GCP Pipeline

## Source: Ecommerce Egypt Orders (Jan–May 2023)

### Raw Fields

| Field | Type | Description | Example |
|-------|------|------------|---------|
| OrderDate | DATE | Date the order was placed | 2023-02-13 |
| Email | STRING | Customer email (hashed in curated) | user@example.com |
| Phone | STRING | Customer phone (hashed in curated) | +201001234567 |
| Region | STRING | Egyptian governorate | Cairo |
| CasID | STRING | CAS identifier | c8bc6e3d-... |
| CustID | STRING | Customer ID | 9831903 |
| OrderID | STRING | Order identifier | EG-24979436 |
| OrderNo | STRING | Order number | 334964467 |
| GrossItems | INT | Total items in order | 6 |
| ValidItems | INT | Valid (non-cancelled) items | 6 |
| NetItems | INT | Net items after returns | 6 |
| GMV | FLOAT | Gross Merchandise Value | 6.736 |
| VMV | FLOAT | Valid Merchandise Value | 6.736 |
| NMV | FLOAT | Net Merchandise Value | 6.736 |
| Shipping | FLOAT | Shipping cost | 1.277 |
| GVV | FLOAT | Gross Voucher Value | 0 |
| VVV | FLOAT | Valid Voucher Value | 0 |
| NVV | FLOAT | Net Voucher Value | 0 |
| V_Name | STRING | Voucher holder name | N/A |
| V_Code | STRING | Voucher code | REF438e9d610fa9 |
| V_Use | STRING | Voucher usage type | refund |
| V_Prefix | STRING | Voucher campaign prefix | REF |
| Item_ID | STRING | Line item identifier | 64499542 |
| Cat1 | STRING | Top-level product category | Games & Consoles |
| Cat2 | STRING | Sub-category | Board & Cards Games |
| SKU | STRING | Stock Keeping Unit | GE810TG1NAEYKNAFAMZ |

### Derived Fields (Curated Layer)

| Field | Type | Description |
|-------|------|------------|
| email_hash | STRING | SHA-256 hash of lowercased email |
| phone_hash | STRING | SHA-256 hash of phone number |
| gmv_usd | FLOAT | GMV converted to USD |
| nmv_usd | FLOAT | NMV converted to USD |
| year | INT | Year from OrderDate |
| month | INT | Month from OrderDate |
| date_key | INT | YYYYMMDD integer key |

### Regions (25 Egyptian Governorates)

Top 10 by order volume:
1. Cairo (1,003,072)
2. Giza (515,507)
3. Alexandria (141,573)
4. Al Sharqia (81,021)
5. Al Daqahliya (66,659)
6. Qalyubia (61,379)
7. Al Gharbia (45,617)
8. Al Beheira (40,348)
9. Al Monufia (31,216)
10. Kafr El-Sheikh (23,982)

### Product Categories (34 Distinct)

Top 10 by line item count:
1. Beauty & perfumes (569,208)
2. Food cupboard (309,560)
3. Home (192,101)
4. Women's clothing (187,898)
5. Men's clothing (173,537)
6. Phones (89,179)
7. Beverages (75,228)
8. Boys (73,999)
9. Girls (73,236)
10. Household care (64,344)
