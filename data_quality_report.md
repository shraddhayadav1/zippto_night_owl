# Zippto Night Owl — Data Quality & Cleaning Report

Generated automatically by [`src/clean_data.py`](../src/clean_data.py).
All original raw files in the project root were **read in read-only mode and never modified**.

---

## 1. Row-Count Reconciliation (Before vs. After)

| Step | Rows | Notes |
|---|---:|---|
| Raw `orders.csv` | **340,249** | 238,025 `app` (IST) + 102,224 `legacy_pos` (UTC) |
| Exact full-row duplicates (diagnostic only) | 1,133 | Would miss 2,569 partial duplicates! |
| Duplicate `order_id` rows removed | **-3,702** | Kept canonical `app` (IST) record first |
| — of which `DELIVERED` | -3,477 | Real: -3,461 |
| — of which `REFUNDED` | -123 | Real: -123 |
| — of which `CANCELLED` | -102 | Real: -101 |
| — of which `is_test = True` | (17) | Already included in the status breakdown above |
| Test / QA rows removed (after dedup) | **-900** | `is_test == True` (`C_TEST_QA`); raw total was 917 |
| Clean `orders_delivered_clean.csv` | **316,981** | Primary table for order KPIs (all 16 weeks) |
| Clean `refunds_clean.csv` | **10,005** | Negative GMV rows, 100% linked via `base_order_id` |
| Clean `orders_cancelled_clean.csv` | **8,661** | Excluded from delivered KPIs; kept for audit |
| **Reconciliation Check** | **340,249** | Matches raw total (`340,249`) **EXACTLY** |

---

## 2. Timestamp & Timezone Audit

- **Raw `app` rows (already IST):** `238,025`
- **Raw `legacy_pos` rows (stamped in UTC with trailing `Z`):** **`102,224`**
- **Parse errors:** `0`
- **IST date range (clean delivered orders):** `2026-08-03 06:00:31` to `2026-11-22 23:59:33`
- **Duplicate source breakdown (removed rows):** `1,845` from `app`, `1,857` from `legacy_pos`
- **Duplicate comparison after standardizing `city` and IST timestamp:** None — 0 columns differed across duplicate `order_id` pairs after standardizing `city` and converting `created_at` to IST!

---

## 3. City Standardization (13 Raw Spellings → 4 Official Cities)

| Raw City Spelling | Raw Rows | Cleaned City |
|---|---:|---|
| `'Bengaluru'` | 80,300 | `Bengaluru` |
| `'Mumbai'` | 72,839 | `Mumbai` |
| `'Gurugram'` | 42,640 | `Gurugram` |
| `'Hyderabad'` | 42,111 | `Hyderabad` |
| `'Bombay'` | 15,687 | `Mumbai` |
| `'mumbai'` | 15,577 | `Mumbai` |
| `'bengaluru '` | 11,624 | `Bengaluru` |
| `'Bangalore'` | 11,578 | `Bengaluru` |
| `'BLR'` | 11,501 | `Bengaluru` |
| `'Gurgaon'` | 9,228 | `Gurugram` |
| `'gurugram'` | 9,088 | `Gurugram` |
| `'hyderabad '` | 9,041 | `Hyderabad` |
| `'Hyd'` | 9,035 | `Hyderabad` |

---

## 4. Refund Linkage Audit

- Total unique clean refund rows: **10,005**
- Linked to a clean `DELIVERED` parent order: **10,005 / 10,005 (100%)**
- Refunds with exact same timestamp as parent order: **0**
- Refunds with different `period` (night vs. day) than parent order: **4,303**
- Refunds with different `is_since_launch` than parent order: **33**
- Refunds with different `city` than parent order: **0**

---

## 5. Automated Quality Assertions Passed

- [x] Exact row-count reconciliation matches raw `orders.csv` (`340,249`)
- [x] Zero duplicate `order_id` values in delivered, refunds, and cancelled tables
- [x] Only 4 canonical city values (`Bengaluru`, `Mumbai`, `Gurugram`, `Hyderabad`)
- [x] Zero nulls in all critical delivered-order columns
- [x] Zero `gmv <= 0`, zero `discount < 0`, zero `discount > gmv`, zero `delivered_minutes <= 0` in delivered orders
- [x] Zero non-negative `gmv` values in refunds
- [x] 100% of refunds match a unique clean `DELIVERED` `base_order_id`
- [x] 100% foreign-key match with `stores.csv`, `customers.csv`, `riders.csv`, `experiment_assignment.csv`, and `cost_rider_by_hour.csv`
- [x] Zero city mismatches between order city and store, customer, or rider city
- [x] Zero orders placed before customer `signup_date`
- [x] Zero night orders before launch (`2026-09-28 00:00 IST`)
- [x] Zero night orders from non-night-enabled stores

---

## 6. Saved Processed Files

- `data/processed/orders_delivered_clean.csv` (316,981 rows)
- `data/processed/refunds_clean.csv` (10,005 rows)
- `data/processed/orders_cancelled_clean.csv` (8,661 rows)

*(Cost parameters verified from `cost_sheet.json`: gross margin = `0.22`, packaging = `₹7.0`, night store fixed cost = `₹2300.0` per night-enabled store per night.)*
