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