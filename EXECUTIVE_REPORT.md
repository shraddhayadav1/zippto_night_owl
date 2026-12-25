# Zippto Night Owl: Are Late-Night Orders Making or Losing Money?

**Executive Data Analytics Report — Complete M1–M7 + Bonus Rubric Edition**
*Cleaned, verified data: 3 August 2026 – 22 November 2026 (16 full weeks).*

---

## Quick Navigation (Submission Deliverables)

| Deliverable | File | Purpose |
|---|---|---|
| **M6 — 1-Page CFO Memo** | [`CFO_MEMO_1PAGE.md`](CFO_MEMO_1PAGE.md) | Executive decision, 3 pieces of evidence, risks & 30-day plan |
| **Full Public Report PDF** | [`Zippto_Night_Owl_Report.pdf`](Zippto_Night_Owl_Report.pdf) | 8-page submission-ready PDF with CFO memo, tables & all 8 charts |
| **M5 — Live Dashboard App** | [`../app.py`](../app.py) | Streamlit + Plotly interactive dashboard (zero login required!) |
| **M3 — 12-Question Key** | [`tables/answer_table.md`](tables/answer_table.md) & [`../sql/zippto_12_questions.sql`](../sql/zippto_12_questions.sql) | Verified in **both** Python & SQLite (12/12 exact match) |
| **M1 — Data Quality Audit** | [`data_quality_report.md`](data_quality_report.md) | Before vs. after counts, 15,484 UTC errors prevented, 12 assertions |
| **M7 — AI Judgment Log** | [`M7_AI_JUDGMENT.md`](M7_AI_JUDGMENT.md) | Where AI helped, how verified & real errors caught/fixed |
| **Submission Checklist** | [`SUBMISSION_GUIDE.md`](SUBMISSION_GUIDE.md) | GitHub + Streamlit Cloud deploy steps & 3-line summary draft |

---

## Executive Verdict

> **Right now, late-night orders are LOSING money: `-₹21.52/order` (`-₹6.32 lakh` over 8 weeks).**
>
> **DO NOT KILL Night Owl — fix pricing and store density.**
> Demand is sticky (**16.89%** share, **85.72%** repeat rate). However, free delivery's `+14.85%` headline lift **collapsed from `+36.6%` (Week 9) to `-0.03%` (Week 16)** (`p = 0.0022`) while destroying **`₹2.55L`** in profit, and there is **no daytime halo effect** (`p = 0.089`). Restoring the ₹25 delivery fee and focusing on **Bengaluru & Mumbai** swings Night Owl to **`+₹0.69L` profit / 8 weeks** (`~₹45.5L` annualized swing!).

---

## All 7 Mandatory Requirements Covered

- **M1 Data Quality (`12 pts`):** `340,249` raw → `316,981` clean delivered (`3,702` duplicate `order_id` rows removed vs. `1,133` exact copies; `900` post-dedup test rows removed; `13` raw city spellings → `4`; `102,224` UTC rows converted to IST preventing **`15,484` midnight-window errors**; `10,005` refunds linked via `base_order_id` preventing a `3.71%` vs `2.72%` refund-rate error).
- **M2 Unit Economics (`18 pts`):** Complete margin build-up (`GMV → net revenue after discounts → minus rider, packaging & fixed night store costs`) by **hour band and city** (`tables/m2_unit_economics_by_hour_band.csv`, `tables/m2_unit_economics_city_x_hour_band.csv`, `charts/01`, `charts/06`). Every city makes `+₹89–₹99/order` by day and loses money at night. Only **1/16** night stores (`SBEN01`) is profitable today.
- **M3 12 Questions (`20 pts`):** Verified identically in Python (`src/analysis_queries.py`) and SQLite (`sql/zippto_12_questions.sql` via `src/verify_sql.py`).
- **M4 Experiment Readout (`20 pts`):** SRM (`p = 0.34`), city balance (`p = 0.49`), pre-launch balance (`p = 0.83`), full 95% CIs for **conversion (`p = 0.38`), frequency (`+14.85%`, `p = 1.66e-10`), conditional frequency (`+13.0%`), AOV (`p = 0.71`), and margin (`-31.0%/user`, `-₹2.55L`)**, plus **week-by-week novelty decay (`+36.6% → -0.03%`, `p = 0.0022`)** (`tables/m4_experiment_full_readout.csv`, `tables/m4_experiment_weekly_novelty.csv`, `charts/03`, `charts/07`).
- **M5 Live Dashboard (`12 pts`):** `app.py` (Streamlit + Plotly) with all 6 KPIs, all 4 filters (`city`, `hour_band`, `week`, `experiment_group`), **City → Store → Hour Band drill-down**, plus Forecast & zero-API-key **"Ask the Data"** tabs!
- **M6 CFO Memo (`10 pts`):** Standalone 1-page memo in [`CFO_MEMO_1PAGE.md`](CFO_MEMO_1PAGE.md) and **Page 1** of [`Zippto_Night_Owl_Report.pdf`](Zippto_Night_Owl_Report.pdf).
- **M7 AI Judgment:** Honest log of AI wins, verification checks, and **3 real errors caught & fixed** in [`M7_AI_JUDGMENT.md`](M7_AI_JUDGMENT.md).

---

## Bonus Insights Completed

1. **Do night users order more during the day too?** **No.** Diff-in-Diff = **`-0.053 orders/user`** (95% CI `[-0.114, +0.008]`, `p = 0.089`). Post-launch day order rates are virtually identical (`3.439` vs `3.437`).
2. **4-week night demand forecast (Wks 17–20):** OLS trend slopes down **`-51.6 orders/wk`** (`R² = 0.705`, `p = 0.0091`) — `3,436 → 3,281/wk` — **explained by free-delivery novelty decaying toward the `~3,413/wk` control steady-state baseline** (`charts/08_bonus_night_demand_forecast.png`).
3. **"Ask the Data" chat tab:** Built directly inside Tab 5 of `app.py` (zero API key required so it works cleanly in incognito!).
