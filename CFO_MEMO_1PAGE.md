# MEMORANDUM — Zippto Night Owl: Go / Fix / Kill Decision

**To:** Chief Financial Officer, Zippto
**From:** Data Analytics Team
**Date:** 22 December 2026
**Subject:** End Blanket Free Night Delivery Immediately & Right-Size Hyderabad / Gurugram Night Stores

---

## Decision

**FIX — DO NOT KILL Night Owl.** Keep late-night delivery (00:00–04:00 IST) running, **end blanket free delivery immediately** (restore the ₹25 delivery fee), and **reallocate night store footprint out of low-density hubs in Hyderabad and Gurugram**.

Executing this plan swings Night Owl from **`-₹6.32 lakh` loss** over 8 weeks (`-₹21.52/order`) to **`+₹0.69 lakh` profit** per 8 weeks (`+₹3.90/order`) in **Bengaluru & Mumbai** — an annualized **~₹45.5 lakh** bottom-line swing — while testing a targeted free-delivery threshold (≥₹600) and 2-hub consolidation pilot in HYD/GUR.

---

## 3 Pieces of Evidence

### 1. Night Orders Are Currently Margin-Negative Because of Fixed Store Cost & Lower Baskets
- Since launch (28 Sep – 22 Nov 2026, 8 full weeks, 896 store-nights), night orders delivered **29,343 orders (16.89% share)** with an **85.72% repeat rate** — proving genuine habit formation.
- However, night **contribution margin is `-₹21.52/order`** (total **`-₹6.32L`**) vs. day **`+₹97.17/order`** (`+₹14.03M`). Lower AOV (`₹475` vs `₹575`), higher rider pay (`₹58` vs `₹34.81`), and ₹0 delivery fees leave only **`+₹48.71/order`** variable margin — wiped out by **`₹70.23/order`** of fixed night store cost (`₹2,300/store-night`).
- **84% of losses (`-₹5.29L`) come from just two cities:** Hyderabad (`-₹52.14/ord`, 22.6 orders/store-night) and Gurugram (`-₹50.65/ord`, 23.4 ord/store-night). Only **1 of 16** stores (`SBEN01`) is profitable today.

### 2. Free Delivery Failed Economically — AND Its Lift Decayed to Zero by Week 16
- Randomization passed all checks (SRM `p = 0.34`, city balance `p = 0.49`, pre-launch order balance `p = 0.83`).
- Over 8 weeks, `free_delivery` showed **`+14.85%` more night orders/user** (`0.7467` vs `0.6501`, 95% CI `[+0.067, +0.126]`, `p = 1.66×10⁻¹⁰`), driven purely by repeat frequency — **conversion (`p = 0.38`) and AOV (`p = 0.71`) did not move**.
- **Crucial novelty decay:** Weekly lift **collapsed from `+36.6%` (Week 9) to `-0.03%` (Week 16)** (`slope = -4.26 pp/wk`, `R² = 0.814`, `p = 0.0022`). Meanwhile, waiving ₹25 cut variable CM by **`-₹12.48/user` (`-31.0%`, 95% CI `[-₹14.16, -₹10.80]`)** — burning **`₹2.55L`** in profit for zero sustained lift.

### 3. Growth's "Daytime Halo" Claim Is Not Supported by the Data
- Night users did **not** increase daytime order frequency relative to day-only users post-launch: Diff-in-Diff = **`-0.053 orders/user`** (95% CI `[-0.114, +0.008]`, `p = 0.089`). Post-launch daytime order rates are identical (`3.439` vs `3.437`, `p = 0.96`).
- Charging the ₹25 fee cuts every store's break-even threshold from **61.7** to **37.1 orders/store-night** — which **Bengaluru (45.0)** and **Mumbai (40.1)** already clear.

---

## Key Risks & Mitigations

| Risk | Severity | Mitigation |
|---|---|---|
| **Short-term churn when restoring ₹25 fee** | Low–Med | Already converged: by Wk 16, free-delivery users ordered at the exact same rate (`0.0842`) as control (`0.0843`). Monitor Wk 17–18 cohort retention closely. |
| **Customer backlash / SLA slip if pausing HYD & GUR** | Medium | Offer a **2-hub consolidation pilot** (2 night stores/city, 12 total) first — stays profitable (`+₹0.29L/8 wk`) if ≥80% of demand is retained and delivery stays ≤15 min. |
| **Higher night refund rate (2.72% vs. 1.81% day)** | Low–Med | Audit stockouts & picking errors (peaks at `3.26%` during 03:00–03:59 IST). Also note sensitivity: if refunds claw back 22% margin revenue, night CM is `-₹24.36/ord` (same decision). |
| **Competitor pricing response** | Medium | Instead of blanket ₹0 fee, A/B test **free delivery only on baskets ≥₹600** (currently 23% of night orders) to defend share while lifting AOV. |

---

## 30-Day Execution Plan

1. **Week 1:** End blanket ₹0 delivery fee across all night orders; track order rate & repeat rate vs. `0.081/user/wk` control baseline.
2. **Week 2:** Pilot 2-hub consolidation in Hyderabad & Gurugram (or pause night hours if SLA >15 min or orders <37/hub-night).
3. **Week 3–4:** Launch new A/B test for **MOV-gated free delivery (≥₹600)** and audit 03:00–04:00 IST (only 10.1% of night orders; highest refund rate).
