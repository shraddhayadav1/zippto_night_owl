# Zippto Night Owl — Official 12-Question Answer Table

All metrics computed on **cleaned data** via [`src/analysis_queries.py`](../../src/analysis_queries.py).
Definitions follow [`questions.md`](../../questions.md), [`cost_sheet.json`](../../cost_sheet.json), and [`cost_rider_by_hour.csv`](../../cost_rider_by_hour.csv):
- **Night:** `00:00–03:59:59 IST` (hours `0, 1, 2, 3`). Everything else is **Day**.
- **Since launch:** `2026-09-28 00:00:00 IST` through `2026-11-22 23:59:59 IST` (8 full weeks = **56 nights**).
- **Refund linkage:** Refunds are joined back to their parent `DELIVERED` order via `base_order_id` (not filtered by the refund row's timestamp).
- **Night store cost:** `₹2,300 × 16 night-enabled stores × 56 nights = ₹2,060,800` (all 896 store-nights checked; `0` had zero orders).

| # | Business Question | Answer | Reproducible Code / Logic |
|---:|---|---|---|
| **1** | How many **delivered orders** are there after cleaning (all 16 weeks)? | **316,981** | `len(orders_delivered_clean)` |
| **2** | What is the **net GMV** (GMV minus refunds) by city since launch? Rank the cities. | **#1 Bengaluru:** ₹32,123,771.74<br>**#2 Mumbai:** ₹29,164,027.49<br>**#3 Gurugram:** ₹17,017,372.66<br>**#4 Hyderabad:** ₹16,815,852.52 | `since_launch.groupby('city')['net_gmv'].sum().sort_values(ascending=False)` |
| **3** | What **share of orders** since launch are night orders (%)? | **16.89%** (29,343 / 173,726) | `since_launch['is_night'].mean() * 100` |
| **4** | What is the **average order value** (GMV) of night and day orders since launch? | **Night:** ₹475.08 *(median ₹429.37)*<br>**Day:** ₹575.30 *(median ₹519.79)* | `since_launch.groupby('period')['gmv'].mean()` |
| **5** | What is the **on-time %** (delivered within promised minutes) for night and day since launch? | **Night:** 80.31% *(avg 12.51 min)*<br>**Day:** 66.58% *(avg 9.12 min)* | `(delivered_minutes <= promised_minutes).groupby('period').mean() * 100` |
| **6** | What is the **contribution margin per order** for night and day since launch? | **Night:** **-₹21.52 / order** *(total -₹631,513.43)*<br>**Day:** **+₹97.17 / order** *(total +₹14,030,313.76)* | `(sum(0.22*(gmv-discount)+delivery_fee) - sum(rider_cost+7) - 896×2300) / orders` |
| **7** | Which **city** has the most negative contribution margin per night order? | **Hyderabad (-₹52.14 / order)**<br>*(Gurugram: -₹50.65, Mumbai: -₹9.41, Bengaluru: -₹1.77)* | Same Q6 formula grouped by `city` (`224` store-nights × `₹2,300` = `₹515,200` per city) |
| **8** | What is the **night repeat rate** (2+ night orders among customers with ≥1)? | **85.72%** (7,687 / 8,968 customers) | `(night.groupby('customer_id')['order_id'].count() >= 2).mean() * 100` |
| **9** | What is the **refund rate** (refunded GMV as % of GMV) for night and day since launch? | **Night:** **2.72%** *(4.62% of orders)*<br>**Day:** **1.81%** *(2.99% of orders)* | `abs(sum(linked_refund_gmv)) / sum(delivered_gmv) * 100` by parent order period |
| **10** | How many **duplicate order rows** did you remove? | **3,702** *(3,477 DELIVERED, 123 REFUNDED, 102 CANCELLED; only 1,133 were exact text copies)* | `len(orders_raw) - orders_raw['order_id'].nunique()` |
| **11** | How many **raw rows** have timestamps stamped in UTC? | **102,224** *(30.04% of 340,249 raw rows)* | `(orders_raw['source_system'] == 'legacy_pos').sum()` |
| **12** | Experiment: **night orders per assigned user** (`free_delivery` vs `control`) and **% lift**? | **free_delivery:** 0.7467 *(15,754 / 21,098)*<br>**control:** 0.6501 *(13,589 / 20,902)*<br>**Lift:** **+14.85%** *(p = 1.66 × 10⁻¹⁰, SRM p = 0.34)* | Left-join night orders onto all 42,000 assigned users; `groupby('experiment_group').mean()` |

---

## Sensitivity & Diagnostic Notes (For Final-Round Rigor)

- **Q5 nuance (`<=` vs `<`):** Using strict `<` gives Night `71.66%` vs Day `55.62%`. Also note Night appears *more* on-time (`80.31%` vs `66.58%`) even though actual delivery takes longer (`12.51 min` vs `9.12 min`) — because promised SLA is looser at night (`15 min` vs `10 min` during the day)!
- **Q6 sensitivity (if refunds also reduce 22% gross margin revenue):** Night CM drops from `-₹21.52` to `-₹24.36/order`; Day CM shifts from `+₹97.17` to `+₹94.88/order`. Our headline uses the exact `cost_sheet.json` formula (`0.22 × (GMV - discount) + delivery_fee`).
- **Q9 catch (parent-linked vs. naive refund timestamp):** Filtering refunds by the refund row's own timestamp would have misreported Night refund rate as **`3.71%`** instead of **`2.72%`** (and Day as `1.66%` instead of `1.81%`)!
- **Q12 profitability twist (ITT):** Although `free_delivery` drove a statistically significant **+14.85%** lift in night orders per user (with balanced randomization and no day-order cannibalization, `p = 0.28`), waiving the ₹25 delivery fee reduced variable contribution margin from **₹61.99/order** (`₹40.30/user`) to **₹37.26/order** (`₹27.82/user`) — a total **₹255,349 lower** contribution margin than `control`!
