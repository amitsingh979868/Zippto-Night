cat > report/cfo_memo.md <<'EOF'
# CFO Memo: Zippto Night Owl (Midnight–4 AM IST)

**To:** Chief Financial Officer  
**From:** Data Analytics Team  
**Date:** December 24, 2026  
**Subject:** Night Owl Profitability & Free-Delivery Experiment Decision

---

## Decision
**1. End the free-delivery promotion on night orders immediately.**  
**2. Pause or restructure Night Owl in Hyderabad and Gurugram; keep it running conditionally in Bengaluru and Mumbai** while testing a higher minimum order value or lower fixed dark-store cost.

Night orders as a whole lose **₹21.52 per order** (**−₹6.32L** over 8 weeks since launch) compared to **+₹97.17** during the day (**+₹1.40 Cr** total). The free-delivery experiment increases losses further with no lasting habit formation.

---

## Three Pieces of Evidence

### 1. Fixed store costs and night rider payouts push nights into negative margin
Per night order since launch (29,343 orders across 16 stores and 56 nights):
- **Net revenue:** ₹113.71 (AOV ₹475.08, vs ₹575.30 day)
- **Rider cost:** −₹58.00 (vs ₹34.81 day)
- **Packaging:** −₹7.00
- **Fixed night store cost:** −₹70.23 (₹20.61L total across all store-nights, including zero-order nights)
- **Contribution margin:** **−₹21.52 / order** (or **−₹24.36** after refunds)

Without fixed store costs, night orders are contribution-positive (**+₹48.71 / order**). The loss is concentrated in lower-volume cities: **Hyderabad (−₹52.14)** and **Gurugram (−₹50.65)**, whereas **Bengaluru (−₹1.77)** and **Mumbai (−₹9.41)** are close to breakeven.

### 2. The free-delivery lift (+14.85% overall) is a novelty effect that disappeared by Week 8
- Overall orders per assigned user: **0.7467** (free delivery) vs **0.6501** (control), a **+14.85%** lift (*p* = 1.66×10⁻¹⁰).
- **Weekly decay:** Lift started at **+36.57%** in Week 1, dropped to **+10–14%** in Weeks 3–6, and hit **−0.03% in Week 8**.
- **No acquisition or basket upside:** Night conversion rate (21.53% vs 21.18%, *p* = 0.38) and AOV (₹475.54 vs ₹474.54, *p* = 0.71) showed no statistically significant change.

### 3. Waiving the delivery fee burns an extra ₹19.20 per assigned user
- Margin per night order dropped from **−₹8.29** (control) to **−₹32.93** (free delivery), a **−₹24.64** drop per order (nearly the entire ₹25 waived fee).
- Net margin per assigned user fell from **−₹5.39** to **−₹24.59** (**−₹19.20 / user**, *p* = 3.29×10⁻¹⁸⁰).

---

## Key Risks & What We Would Monitor
1. **Retention risk in core cities:** Night orders have an **85.72% repeat rate** and **80.31% on-time rate** (vs 66.58% day). Cutting Night Owl abruptly in Bengaluru/Mumbai could hurt loyal high-frequency users.
2. **8-week observation window:** While the Week 8 lift hit zero, seasonal or post-festival effects could mask long-term habit formation; a smaller, targeted holdout in Bengaluru/Mumbai would confirm demand at a ₹25 delivery fee.
3. **Store-night allocation:** Consolidating night operations into fewer dark stores per city in Hyderabad and Gurugram could cut the **₹70.23** fixed-cost burden without shutting down the city completely.
EOF

---

python3 - <<'EOF'
import json
s = json.load(open('data/clean/cleaning_log.json'))
L = [
    "# M1 Data Quality & Cleaning Log", "",
    "| Step | Issue | Rows Before | Rows After | Rows Affected | Fix Applied |",
    "|---|---|---|---|---|---|"
]
for r in s:
    L.append(f"| {r['step']} | {r['issue']} | {r['rows_before']:,} | {r['rows_after']:,} | {r['rows_affected']:,} | {r['fix']} |")
L += [
    "",
    "**Summary:** 340,249 raw rows → **316,981** clean, delivered orders.",
    "",
    "**Q10 Note (Duplicates):** 3,702 raw rows share an `order_id`. In the step order above, 3,685 are removed in Step 4 because 34 duplicated test-order rows (17 pairs) were already dropped in Step 3."
]
open('report/M1_data_quality.md', 'w').write("\n".join(L))
print("Created report/M1_data_quality.md")
EOF

---

# M2 Unit economics (since launch, 28 Sep 2026)

Nights since launch: 56. Night-enabled stores: 16. Total night store cost: Rs 2,060,800.

## Waterfall per order (Rs)

| Step | Night | Day |
|---|---|---|
| Avg GMV | 475.08 | 575.30 |
| Avg discount | 10.84 | 11.73 |
| Net revenue (22% x (GMV-discount) + fee) | 113.71 | 138.99 |
| Rider cost | 58.00 | 34.81 |
| Packaging | 7.00 | 7.00 |
| Night store cost (allocated) | 70.23 | 0.00 |
| **Contribution margin per order** | **-21.52** | **97.17** |

**Conclusion: night orders are margin-negative** (-21.52 per order, Rs -631,513 in total).

## By city and band

| city      | band   |   orders |   avg_gmv |   avg_discount |   avg_fee |   net_rev_per_order |   rider_per_order |   packaging_per_order |   store_per_order |   cm_per_order |          cm_total |
|:----------|:-------|---------:|----------:|---------------:|----------:|--------------------:|------------------:|----------------------:|------------------:|---------------:|------------------:|
| Bengaluru | day    |    48679 |    574.42 |          11.7  |     15    |              138.8  |             34.81 |                     7 |              0    |          96.98 |       4.7211e+06  |
| Bengaluru | night  |    10070 |    477.32 |          10.74 |     11.75 |              114.39 |             58    |                     7 |             51.16 |          -1.77 |  -17815.7         |
| Gurugram  | day    |    25770 |    577.5  |          11.88 |     15    |              139.44 |             34.81 |                     7 |              0    |          97.63 |       2.5158e+06  |
| Gurugram  | night  |     5239 |    471.39 |          10.92 |     11.38 |              112.68 |             58    |                     7 |             98.34 |         -50.65 | -265380           |
| Hyderabad | day    |    25581 |    575.15 |          11.8  |     15    |              138.94 |             34.8  |                     7 |              0    |          97.14 |       2.48485e+06 |
| Hyderabad | night  |     5061 |    478.21 |          11.08 |     11.89 |              114.65 |             58    |                     7 |            101.8  |         -52.14 | -263896           |
| Mumbai    | day    |    44353 |    575.08 |          11.62 |     15    |              138.96 |             34.82 |                     7 |              0    |          97.14 |       4.30857e+06 |
| Mumbai    | night  |     8973 |    472.94 |          10.77 |     11.33 |              113.01 |             58    |                     7 |             57.42 |          -9.41 |  -84421.6         |

## By hour band

| hour_band       |   orders |   avg_gmv |   avg_discount |   avg_fee |   net_rev_per_order |   rider_per_order |   packaging_per_order |   store_per_order |   cm_per_order |          cm_total |
|:----------------|---------:|----------:|---------------:|----------:|--------------------:|------------------:|----------------------:|------------------:|---------------:|------------------:|
| 00-04 night     |    29343 |    475.08 |          10.84 |     11.58 |              113.71 |             58    |                     7 |             70.23 |         -21.52 | -631513           |
| 04-11 morning   |    21782 |    573.79 |          11.68 |     15    |              138.66 |             34    |                     7 |              0    |          97.66 |       2.12732e+06 |
| 11-17 afternoon |    48198 |    578.18 |          11.69 |     15    |              139.63 |             34    |                     7 |              0    |          98.63 |       4.75367e+06 |
| 17-24 evening   |    74403 |    573.88 |          11.76 |     15    |              138.66 |             35.58 |                     7 |              0    |          96.09 |       7.14932e+06 |

## Sensitivity (margin per order)

| band   |   cm_per_order |   excluding_store_cost |   after_refunds |
|:-------|---------------:|-----------------------:|----------------:|
| day    |          97.17 |                  97.17 |           94.88 |
| night  |         -21.52 |                  48.71 |          -24.36 |

---

# M3 The 12 Business Questions (DuckDB Output)

```
-- Q1: delivered orders after cleaning (all 16 weeks)
 delivered_orders
           316981

-- Q2: net GMV by city since launch, ranked
     city     net_gmv  rnk
Bengaluru 32123771.74    1
   Mumbai 29164027.49    2
 Gurugram 17017372.66    3
Hyderabad 16815852.52    4

-- Q3: night share of orders since launch (%)
 night_share_pct  night_orders  all_orders
           16.89       29343.0      173726

-- Q4: AOV (GMV) night vs day since launch
 band    aov
  day 575.30
night 475.08

-- Q5: on-time % (delivered_minutes <= promised_minutes) night vs day since launch
 band  on_time_pct
  day        66.58
night        80.31

-- Q6 + Q7 share one margin build. Night store cost = night-enabled stores per city x nights x 2300,

-- Q6: contribution margin per order, night vs day
 band  orders  cm_per_order
  day  144383         97.17
night   29343        -21.52

-- Q7: city with the most negative night margin per order (same build; first row = answer)
     city  night_cm_per_order
Hyderabad              -52.14
 Gurugram              -50.65
   Mumbai               -9.41
Bengaluru               -1.77

-- Q8: night repeat rate (customers with a night order since launch who placed 2+ night orders)
 night_customers  repeaters  night_repeat_pct
            8968     7687.0             85.72

-- Q9: refund rate (refunded GMV / GMV) night vs day since launch
 band  refund_rate_pct
  day             1.81
night             2.72

-- Q10: duplicate order rows removed (rows sharing an order_id in the raw file)
 duplicate_rows_all  duplicate_rows_after_test_removal
               3702                               3685

-- Q11: raw rows stamped in UTC (ISO timestamp ending in Z)
 utc_rows
   102224

-- Q12: night orders per assigned user since launch, by experiment group, and % lift
experiment_group  assigned_users  night_orders  night_orders_per_user  lift_vs_control_pct
         control           20902         13589                 0.6501                 0.00
   free_delivery           21098         15754                 0.7467                14.85

engine: duckdb

```

---

# M4 Experiment Readout: Free Delivery vs Control

## 1. Randomisation & Balance Checks
| Check | Treatment (`free_delivery`) | Control (`control`) | p-value | Pass? |
|---|---|---|---|---|
| Sample size (SRM) | 21,098 | 20,902 | 0.3389 | ✅ |
| Pre-launch orders/user | 0.0000 | 0.0000 | nan | ⚠️ |
| City distribution (Chi²) | — | — | 0.4925 | ✅ |
| Signup tenure (days) | 253.6 | 256.6 | 0.0088 | ⚠️ |

## 2. Treatment Effects (Since Launch, 95% CIs)
| Metric | Treatment | Control | Diff | Lift % | 95% CI | p-value |
|---|---|---|---|---|---|---|
| Night conversion rate | 0.2153 | 0.2118 | +0.0035 | +1.67% | [-0.0043, +0.0114] | 0.3773 |
| Night orders / assigned user | 0.7467 | 0.6501 | +0.0966 | +14.85% | [+0.0670, +0.1262] | 1.661e-10 |
| Night AOV (INR) | 475.5359 | 474.5427 | +0.9932 | +0.21% | [-4.1892, +6.1756] | 0.7072 |
| Contribution margin / night order (INR) | -32.9317 | -8.2941 | -24.6376 | +297.05% | [-25.8821, -23.3931] | 0 |
| Night contribution margin / assigned user (INR) | -24.5903 | -5.3922 | -19.1980 | +356.03% | [-20.5053, -17.8908] | 3.289e-180 |

## 3. Weekly Lift (Novelty Effect Check)
| Week | `free_delivery` orders/user | `control` orders/user | Lift % |
|---|---|---|---|
| Week 1 | 0.1084 | 0.0794 | +36.57% |
| Week 2 | 0.1003 | 0.0789 | +27.19% |
| Week 3 | 0.0954 | 0.0851 | +12.05% |
| Week 4 | 0.0904 | 0.0790 | +14.42% |
| Week 5 | 0.0883 | 0.0801 | +10.19% |
| Week 6 | 0.0917 | 0.0815 | +12.51% |
| Week 7 | 0.0880 | 0.0819 | +7.47% |
| Week 8 | 0.0842 | 0.0843 | -0.03% |

## 4. Economics Takeaway
- Free delivery drives a **+14.85%** lift in night orders per assigned user.
- Waiving the delivery fee shifts margin per night order from **₹-8.29** to **₹-32.93** (diff: **₹-24.64**).
- Net impact on night contribution margin per assigned user: **₹-19.20** (95% CI: [-20.51, -17.89]).

---

cat > report/ai_judgment.md <<'EOF'
# M7 AI Judgment & Verification

## Where AI Helped
- **Pipeline scaffolding:** Generated the modular Python structure (`src/clean.py`, `src/margin.py`, `src/experiment.py`, `app/app.py`) and portable SQL queries (`sql/answers.sql`), speeding up iteration across DuckDB, pandas, scipy, and Streamlit.
- **Statistical checks:** Quickly drafted Welch's t-tests, two-proportion z-tests, 95% confidence intervals, and sample-ratio mismatch (SRM) checks for the experiment readout.

## How I Checked the AI Output
- **Automated assertions (`src/verify.py`):** Cross-checked all 12 SQL answers (run on DuckDB) against independent Python outputs. Every check passed (`ALL PASS`).
- **Before/after row auditing:** Verified every cleaning step in `data/clean/cleaning_log.json`—specifically checking that all 10,005 refund rows matched a base order (`-R` suffix), and that duplicate order pairs shared the exact same IST timestamp after UTC conversion.
- **Sensitivity checks:** Tested margin with and without fixed night store costs (`+₹48.71` vs `−₹21.52`) and after refunds (`−₹24.36`), confirming the store-cost allocation drives the CFO conclusion.

## Where the AI Was Wrong (Specific Examples)
1. **City-mapping assertion failure (trailing spaces):** The initial AI-written cleaning script mapped raw city strings without stripping trailing whitespace first, causing an assertion error on **20,665 rows** (e.g., `"bengaluru "`, `"hyderabad "`). Adding `.str.strip().str.lower()` before mapping resolved all 13 variants into 4 cities.
2. **Assumed cost column names in `app/app.py`:** When building the Streamlit waterfall chart, the AI guessed column names (`packaging_cost`, `store_cost_alloc`) that did not match the actual columns written by `src/margin.py`, triggering a fallback warning in the dashboard UI.
3. **Self-contradicting night-window counts during discussion:** Earlier in the analysis, the AI flagged the timezone-ignored vs IST-corrected night row counts (`31,298` vs `34,000`) as unverified when they were in fact already logged in `cleaning_log.json`. I verified the actual numbers directly from `data/clean/cleaning_log.json` before finalizing the report.
EOF

---

# Bonus Analysis: Day-time Spillover & 4-Week Night Forecast

## Bonus 1: Do night users order more during the day?
| Segment | Users | Pre-launch Day Orders/User | Post-launch Day Orders/User | Change (Post − Pre) |
|---|---:|---:|---:|---:|
| Night users | 8,968 | 3.45 | 3.44 | -0.01 |
| Day-only users | 28,612 | 3.73 | 3.97 | +0.24 |

- **Observational difference (Post − Pre change):** p = 2.487e-15. Note that night users already had similar day orders *before* launch (p = 7.847e-14), so comparing raw averages alone conflates **self-selection** with a habit effect.
- **Causal check (experiment groups on day orders/user):** `free_delivery` = **3.4539** vs `control` = **3.4213** (diff = +0.0326, p = 0.2752).

## Bonus 2: 4-Week Night Demand Forecast (Weeks 9–12, Linear Trend)
| City | Projected Total Orders (Weeks 9–12) |
|---|---:|
| Bengaluru | 4,442 |
| Mumbai | 4,240 |
| Gurugram | 2,503 |
| Hyderabad | 2,248 |
| **Total** | **13,433** |