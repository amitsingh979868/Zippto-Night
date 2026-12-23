import os
import numpy as np
import pandas as pd
from scipy import stats

RAW = "data/raw"
MARTS = "data/marts"
REPORT = "report"
LAUNCH = pd.Timestamp("2026-09-28 00:00:00")

os.makedirs(MARTS, exist_ok=True)
os.makedirs(REPORT, exist_ok=True)

df = pd.read_csv(f"{MARTS}/orders_margin.csv")
exp = pd.read_csv(f"{RAW}/experiment_assignment.csv")
grp_col = [c for c in exp.columns if "group" in c.lower() or "variant" in c.lower() or "arm" in c.lower()][0]
exp = exp[["customer_id", grp_col]].rename(columns={grp_col: "group"})

df["ts"] = pd.to_datetime(df["order_ts_ist"])
df["is_night"] = df["ts"].dt.hour < 4
df["post_launch"] = df["ts"] >= LAUNCH
df["week"] = ((df["ts"] - LAUNCH).dt.days // 7) + 1

post = df[df["post_launch"]].copy()
clean_all = pd.read_csv("data/clean/orders_clean.csv")
clean_all["ts"] = pd.to_datetime(clean_all["order_ts_ist"])
clean_all["is_night"] = clean_all["ts"].dt.hour < 4
pre = clean_all[clean_all["ts"] < LAUNCH].copy()

# ── BONUS 1: Do night users order more during the day? ─────────────────────────
night_users = set(post[post["is_night"]]["customer_id"].unique())

cust_post = post.groupby("customer_id").agg(
    day_orders=("is_night", lambda s: (~s).sum()),
    night_orders=("is_night", "sum"),
    day_gmv=("gmv", lambda s: s[~post.loc[s.index, "is_night"]].sum()),
).reset_index()
cust_post["is_night_user"] = cust_post["customer_id"].isin(night_users)

cust_pre_day = pre[~pre["is_night"]].groupby("customer_id").size().rename("pre_day_orders")
cust_post = cust_post.merge(cust_pre_day, on="customer_id", how="left").fillna({"pre_day_orders": 0})
cust_post["day_delta"] = cust_post["day_orders"] - cust_post["pre_day_orders"]

nu = cust_post[cust_post["is_night_user"]]
non = cust_post[~cust_post["is_night_user"]]

t_pre, p_pre = stats.ttest_ind(nu["pre_day_orders"], non["pre_day_orders"], equal_var=False)
t_del, p_del = stats.ttest_ind(nu["day_delta"], non["day_delta"], equal_var=False)

spillover_obs = pd.DataFrame([
    {"segment": "Night users", "users": len(nu), "pre_day_orders_per_user": nu["pre_day_orders"].mean(),
     "post_day_orders_per_user": nu["day_orders"].mean(), "change_vs_pre": nu["day_delta"].mean()},
    {"segment": "Day-only users", "users": len(non), "pre_day_orders_per_user": non["pre_day_orders"].mean(),
     "post_day_orders_per_user": non["day_orders"].mean(), "change_vs_pre": non["day_delta"].mean()},
])

# Causal check: experiment group effect on DAY orders per assigned user
post_day_u = post[~post["is_night"]].groupby("customer_id").size().rename("post_day_orders")
exp_day = exp.merge(post_day_u, on="customer_id", how="left").fillna({"post_day_orders": 0})
groups = sorted(exp_day["group"].unique())
treat_label = [g for g in groups if "free" in str(g).lower() or "treat" in str(g).lower()][0]
ctrl_label = [g for g in groups if g != treat_label][0]

td = exp_day.loc[exp_day["group"] == treat_label, "post_day_orders"]
cd = exp_day.loc[exp_day["group"] == ctrl_label, "post_day_orders"]
t_exp, p_exp = stats.ttest_ind(td, cd, equal_var=False)

spillover_obs.to_csv(f"{MARTS}/bonus_day_spillover.csv", index=False)

# ── BONUS 2: 4-week night demand forecast by city (Weeks 9–12) ─────────────────
wk_city = post[post["is_night"]].groupby(["city", "week"]).size().reset_index(name="orders")
forecast_rows = []
for city, g in wk_city.groupby("city"):
    g = g.sort_values("week")
    x = g["week"].values.astype(float)
    y = g["orders"].values.astype(float)
    slope, intercept = np.polyfit(x, y, 1)
    for _, r in g.iterrows():
        forecast_rows.append({"city": city, "week": int(r["week"]), "orders": int(r["orders"]), "type": "Actual"})
    for w in [9, 10, 11, 12]:
        pred = max(0.0, intercept + slope * w)
        forecast_rows.append({"city": city, "week": w, "orders": round(pred, 0), "type": "Forecast"})

fc_df = pd.DataFrame(forecast_rows)
fc_df.to_csv(f"{MARTS}/bonus_night_forecast.csv", index=False)

# ── Write report/BONUS_analysis.md ─────────────────────────────────────────────
fc_sum = fc_df[fc_df["type"] == "Forecast"].groupby("city")["orders"].sum().sort_values(ascending=False)
md = [
    "# Bonus Analysis: Day-time Spillover & 4-Week Night Forecast",
    "",
    "## Bonus 1: Do night users order more during the day?",
    "| Segment | Users | Pre-launch Day Orders/User | Post-launch Day Orders/User | Change (Post − Pre) |",
    "|---|---:|---:|---:|---:|",
]
for _, r in spillover_obs.iterrows():
    md.append(f"| {r['segment']} | {int(r['users']):,} | {r['pre_day_orders_per_user']:.2f} | {r['post_day_orders_per_user']:.2f} | {r['change_vs_pre']:+.2f} |")

md += [
    "",
    f"- **Observational difference (Post − Pre change):** p = {p_del:.4g}. Note that night users already had {'higher' if nu['pre_day_orders'].mean() > non['pre_day_orders'].mean() else 'similar'} day orders *before* launch (p = {p_pre:.4g}), so comparing raw averages alone conflates **self-selection** with a habit effect.",
    f"- **Causal check (experiment groups on day orders/user):** `{treat_label}` = **{td.mean():.4f}** vs `{ctrl_label}` = **{cd.mean():.4f}** (diff = {td.mean()-cd.mean():+.4f}, p = {p_exp:.4g}).",
    "",
    "## Bonus 2: 4-Week Night Demand Forecast (Weeks 9–12, Linear Trend)",
    "| City | Projected Total Orders (Weeks 9–12) |",
    "|---|---:|",
]
for city, tot in fc_sum.items():
    md.append(f"| {city} | {int(tot):,} |")
md.append(f"| **Total** | **{int(fc_sum.sum()):,}** |")

open(f"{REPORT}/BONUS_analysis.md", "w").write("\n".join(md))

print("=== BONUS 1: DAY-TIME SPILLOVER ===")
print(spillover_obs.to_string(index=False))
print(f"Causal check ({treat_label} vs {ctrl_label} day orders/user): {td.mean():.4f} vs {cd.mean():.4f} (p={p_exp:.4g})")
print("\n=== BONUS 2: 4-WEEK FORECAST TOTALS (WEEKS 9-12) ===")
print(fc_sum.to_string())
print("\nSaved: data/marts/bonus_day_spillover.csv, data/marts/bonus_night_forecast.csv, report/BONUS_analysis.md")
