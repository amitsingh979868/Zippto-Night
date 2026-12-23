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