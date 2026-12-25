# M7: AI Judgment — Where AI Helped, How I Checked It, and Where It Was Wrong

*(Transparent engineering & analytics log for the India AI Open Round 2 evaluation.)*

---

## 1. Where AI Helped

- **Structuring the project & boilerplate speed:** Rapidly scaffolded a modular Python pipeline (`src/clean_data.py`, `src/analysis_queries.py`, `src/complete_rubric_analysis.py`), ANSI-compatible SQL (`sql/zippto_12_questions.sql`), an interactive Streamlit + Plotly dashboard (`app.py`), and publication-quality matplotlib charts.
- **Statistical & econometric rigor:** Quickly generated Welch's t-tests with Welch-Satterthwaite 95% confidence intervals, chi-square SRM & covariate balance checks, OLS novelty-decay regression, Difference-in-Differences halo test, and 4-week prediction intervals.
- **Catching subtle edge cases systematically:** Prompting checks for parent-order refund linkage (`base_order_id`), partial duplicates after normalization, and complete `(store_id, night_date)` grids so zero-order store-nights are never silently dropped.

---

## 2. How I Independently Verified Every Result

1. **Dual-Engine Cross-Validation (Python vs. SQL):** Rewrote all 12 official business questions from scratch in standalone SQL (`sql/zippto_12_questions.sql`), executed them in an independent in-memory **SQLite** database (`src/verify_sql.py`), and verified **12 out of 12 answers match Python to the exact second decimal place**.
2. **12 Automated Data-Quality Assertions:** Embedded hard `assert` checks inside `src/clean_data.py` guaranteeing exact row-count reconciliation (`340,249 = 3,702 dupes + 900 test + 316,981 delivered + 10,005 refunds + 8,661 cancelled`), zero duplicate `order_id`s, zero city mismatches vs. lookup tables, 100% refund linkage, zero `discount > gmv`, and zero night orders before launch.
3. **Visual Inspection of Every Chart:** Opened every generated PNG image to verify zero overlapping labels, accurate ₹ currency glyphs, axis limits, and alignment between headlines and plotted data.
4. **Sanity & Sensitivity Checks:** Tested `<=` vs `<` for on-time %, checked whether refunds reducing 22% margin revenue flips the Night Owl verdict (`-₹21.52` → `-₹24.36/ord`, same conclusion), and compared parent-linked vs. naive refund-timestamp filtering (`2.72%` vs. `3.71%`).

---

## 3. Specific Places Where AI Was Wrong (and How We Caught & Fixed Them)

### Error #1 — PowerShell Case-Insensitive City Counting (11 vs. 13 Variants)
During initial read-only profiling, the AI wrote a PowerShell script using a default hashtable (`@{}`) to count raw `city` spellings in `orders.csv`. Because PowerShell hashtables are **case-insensitive by default**, `'Mumbai'` and `'mumbai'` (and `'Gurugram'` vs `'gurugram'`) silently merged together, causing an undercount (`11` instead of **`13`** distinct raw spellings).
- **How it was caught:** Comparing the printed table against raw sample lines (`Mumbai` appearing in row 10 while the count key showed lowercase `[mumbai]`).
- **Fix:** Re-ran using an ordinal case-sensitive dictionary (`StringComparer.Ordinal`) and cross-checked with `pandas` `nunique()` — confirming the true count is **13 raw spellings**.

### Error #2 — Chart 08 Forecast Headline Contradicting the Actual Regression Slope
When first generating the Bonus 4-week forecast chart (`08_bonus_night_demand_forecast.png`), the AI pre-wrote a hardcoded chart title saying *"Projected Steady at ~3,450–3,700 Orders/Week"* before inspecting the printed OLS output.
- **How it was caught:** Reading the actual statistical output showed a **statistically significant downward slope (`-51.6 orders/wk`, `R² = 0.705`, `p = 0.0091`)**, projecting `3,436 → 3,281/wk` — driven by the `free_delivery` group's novelty decay back toward the `~3,413/wk` control steady-state!
- **Fix:** Updated the headline to reflect the true data and added the scaled control steady-state reference line (`~3,413/wk`) so stakeholders don't mistakenly extrapolate linear decay below the stable control floor.

### Error #3 — SQL Comment Semicolon Bug & Chart Layout Overlap
- `verify_sql.py` initially split SQL statements naively on `;`, breaking on a semicolon inside a `-- comment` line (`stores.csv (28 rows; 16 night_enabled = 1)`). **Fix:** stripped `--` comment lines before splitting.
- Visual inspection caught overlapping legend/label text on Charts 02, 05, and a clipped `+36.6%` bar label + `+-0.0%` formatting bug on Chart 07. **Fix:** adjusted axis bounds, spacing, and sign formatting, then re-inspected every PNG.

---

> **Personal reflection tip (for your AI interview):** In your walkthrough, be ready to explain in your own words *why* you removed `3,702` duplicates instead of `1,133`, *why* `legacy_pos` UTC conversion prevents `15,484` midnight errors, and *why* the novelty decay from `+36.6% → 0.0%` flips the free-delivery decision!
