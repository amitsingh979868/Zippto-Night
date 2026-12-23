# Zippto Night Owl: are late-night orders making or losing money?

Phases built so far: **1 Data quality (M1)**, **2 The 12 questions in SQL (M3)**, **3 Unit economics (M2)**.

## Run it (from the repo root, e.g. in GitHub Codespaces)
```bash
./run_all.sh
```
This installs requirements, cleans the data, runs the 12 SQL answers (DuckDB, falls back to SQLite), builds the margin tables and runs `src/verify.py`, which must end with `ALL PASS`.
Run steps individually: `python src/clean.py data/raw data/clean`, `python src/run_sql.py`, `python src/margin.py`, `python src/verify.py`.

## Layout
| Path | What |
|---|---|
| `data/raw/` | untouched source files |
| `data/clean/` | `orders_clean.csv`, `cleaning_log.json` (written by clean.py) |
| `data/marts/` | `orders_margin.csv` (one row per order, every cost column) and margin summary tables |
| `src/clean.py` | M1: 6 cleaning steps, rows before/after logged |
| `sql/answers.sql` | M3: the 12 queries (portable DuckDB/SQLite SQL) |
| `src/run_sql.py` | runs the SQL |
| `src/margin.py` | M2: per-order margin, by hour band and city, plus sensitivity |
| `src/verify.py` | checks results against known values |
| `report/` | `M2_unit_economics.md`, `12_answers_output.txt` (generated) |

## Key decisions
- **Timezone first.** `legacy_pos` rows are UTC (ISO "Z"); +5:30 applied before defining night. Ignoring it puts 31,298 rows in the night window instead of 34,000.
- **Duplicates** are the same order logged by both systems; they only match on the timestamp after the UTC fix. Kept first per `order_id`.
- **Q10:** 3,702 raw rows share an order_id; 3,685 are removed in step 4 because 17 duplicated test rows were already dropped in step 3.
- **Refunds** (`-R` rows, negative GMV) are linked to the base order and netted; they are not dropped.
- **Night store cost** = 16 night-enabled stores x 56 nights x Rs 2,300, spread over each city's night orders, so empty store-nights are still paid for.
