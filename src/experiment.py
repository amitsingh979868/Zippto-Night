import json
import os
import numpy as np
import pandas as pd
from scipy import stats

RAW = 'data/raw'
MARTS = 'data/marts'
REPORT = 'report'
LAUNCH = pd.Timestamp('2026-09-28 00:00:00')

os.makedirs(MARTS, exist_ok=True)
os.makedirs(REPORT, exist_ok=True)

# ── Load data ──────────────────────────────────────────────────────────────────
exp = pd.read_csv(f'{RAW}/experiment_assignment.csv')
cust = pd.read_csv(f'{RAW}/customers.csv')
orders = pd.read_csv(f'{MARTS}/orders_margin.csv')

# Detect contribution margin column name automatically
cm_col = [c for c in ['cm', 'contribution_margin', 'cm_order', 'margin'] if c in orders.columns][0]
orders['cm_val'] = orders[cm_col]

orders['ts'] = pd.to_datetime(orders['order_ts_ist'])
orders['is_night'] = orders['ts'].dt.hour < 4
orders['post_launch'] = orders['ts'] >= LAUNCH
orders['week'] = ((orders['ts'] - LAUNCH).dt.days // 7) + 1

# Standardise group column name
grp_col = [c for c in exp.columns if 'group' in c.lower() or 'variant' in c.lower() or 'arm' in c.lower()][0]
exp = exp.rename(columns={grp_col: 'group'})

# Merge customer attributes for balance check
users = exp.merge(cust, on='customer_id', how='left')

# Pre-launch orders per user (for balance check)
pre = orders[~orders['post_launch']].groupby('customer_id').size().rename('pre_orders')
users = users.merge(pre, on='customer_id', how='left').fillna({'pre_orders': 0})

# Identify treatment vs control labels
groups = sorted(users['group'].unique())
treat_label = [g for g in groups if 'free' in str(g).lower() or 'treat' in str(g).lower()][0]
ctrl_label = [g for g in groups if g != treat_label][0]

# ── 1. Randomisation & Balance Checks ──────────────────────────────────────────
n_treat = int((users['group'] == treat_label).sum())
n_ctrl = int((users['group'] == ctrl_label).sum())
srm_chi2, srm_p = stats.chisquare([n_treat, n_ctrl])

# City balance (chi-square)
if 'city' in users.columns:
    users['city_clean'] = users['city'].astype(str).str.strip().str.lower()
    ct_city = pd.crosstab(users['group'], users['city_clean'])
    city_chi2, city_p, _, _ = stats.chi2_contingency(ct_city)
else:
    city_chi2, city_p = np.nan, np.nan

# Pre-launch orders balance (Welch t-test)
pre_t = users.loc[users['group'] == treat_label, 'pre_orders']
pre_c = users.loc[users['group'] == ctrl_label, 'pre_orders']
pre_stat, pre_p = stats.ttest_ind(pre_t, pre_c, equal_var=False)

# Tenure balance if signup_date exists
date_cols = [c for c in users.columns if 'signup' in c.lower() or 'join' in c.lower() or 'created' in c.lower()]
if date_cols:
    signup_ts = pd.to_datetime(users[date_cols[0]], errors='coerce')
    users['tenure_days'] = (LAUNCH - signup_ts).dt.days
    ten_t = users.loc[users['group'] == treat_label, 'tenure_days'].dropna()
    ten_c = users.loc[users['group'] == ctrl_label, 'tenure_days'].dropna()
    ten_stat, ten_p = stats.ttest_ind(ten_t, ten_c, equal_var=False)
else:
    ten_t = ten_c = pd.Series(dtype=float)
    ten_p = np.nan

# ── 2. Post-launch Night Metrics ───────────────────────────────────────────────
post_night = orders[orders['post_launch'] & orders['is_night']].copy()
post_night_u = post_night.groupby('customer_id').agg(
    night_orders=('order_id', 'count'),
    night_gmv=('gmv', 'sum'),
    night_cm=('cm_val', 'sum'),
    night_fee=('delivery_fee', 'sum')
).reset_index()

df_u = users[['customer_id', 'group']].merge(post_night_u, on='customer_id', how='left').fillna(0)
df_u['converted'] = (df_u['night_orders'] > 0).astype(int)

def welch_ci(a, b):
    ma, mb = a.mean(), b.mean()
    diff = ma - mb
    se = np.sqrt(a.var(ddof=1) / len(a) + b.var(ddof=1) / len(b))
    df_w = (a.var(ddof=1)/len(a) + b.var(ddof=1)/len(b))**2 / (
        (a.var(ddof=1)/len(a))**2 / (len(a)-1) + (b.var(ddof=1)/len(b))**2 / (len(b)-1)
    )
    t_crit = stats.t.ppf(0.975, df_w)
    t_stat, p_val = stats.ttest_ind(a, b, equal_var=False)
    lift_pct = (diff / mb * 100) if mb != 0 else np.nan
    return dict(treat=float(ma), ctrl=float(mb), diff=float(diff), lift_pct=float(lift_pct),
                ci_low=float(diff - t_crit * se), ci_high=float(diff + t_crit * se), p_val=float(p_val))

def prop_ci(x_t, n_t, x_c, n_c):
    pt, pc = x_t / n_t, x_c / n_c
    diff = pt - pc
    se = np.sqrt(pt * (1 - pt) / n_t + pc * (1 - pc) / n_c)
    p_pool = (x_t + x_c) / (n_t + n_c)
    se_pool = np.sqrt(p_pool * (1 - p_pool) * (1 / n_t + 1 / n_c))
    z = diff / se_pool
    p_val = 2 * (1 - stats.norm.cdf(abs(z)))
    lift_pct = (diff / pc * 100) if pc != 0 else np.nan
    return dict(treat=float(pt), ctrl=float(pc), diff=float(diff), lift_pct=float(lift_pct),
                ci_low=float(diff - 1.96 * se), ci_high=float(diff + 1.96 * se), p_val=float(p_val))

t_u = df_u[df_u['group'] == treat_label]
c_u = df_u[df_u['group'] == ctrl_label]

conv_res = prop_ci(t_u['converted'].sum(), len(t_u), c_u['converted'].sum(), len(c_u))
freq_res = welch_ci(t_u['night_orders'], c_u['night_orders'])
cm_user_res = welch_ci(t_u['night_cm'], c_u['night_cm'])

pn_g = post_night.merge(users[['customer_id', 'group']], on='customer_id', how='inner')
pn_t = pn_g[pn_g['group'] == treat_label]
pn_c = pn_g[pn_g['group'] == ctrl_label]

aov_res = welch_ci(pn_t['gmv'], pn_c['gmv'])
cm_ord_res = welch_ci(pn_t['cm_val'], pn_c['cm_val'])

metrics = pd.DataFrame([
    {'metric': 'Night conversion rate', **conv_res},
    {'metric': 'Night orders / assigned user', **freq_res},
    {'metric': 'Night AOV (INR)', **aov_res},
    {'metric': 'Contribution margin / night order (INR)', **cm_ord_res},
    {'metric': 'Night contribution margin / assigned user (INR)', **cm_user_res},
])
metrics.to_csv(f'{MARTS}/experiment_summary.csv', index=False)

# ── 3. Weekly Novelty Check ────────────────────────────────────────────────────
wk_orders = pn_g.groupby(['week', 'group']).agg(
    orders=('order_id', 'count'),
    gmv=('gmv', 'sum'),
    cm=('cm_val', 'sum'),
    users_ordered=('customer_id', 'nunique')
).reset_index()

grp_sizes = users.groupby('group').size().to_dict()
wk_orders['assigned_users'] = wk_orders['group'].map(grp_sizes)
wk_orders['orders_per_user'] = wk_orders['orders'] / wk_orders['assigned_users']
wk_orders['cm_per_user'] = wk_orders['cm'] / wk_orders['assigned_users']

piv_opu = wk_orders.pivot(index='week', columns='group', values='orders_per_user').reset_index()
piv_opu['lift_pct'] = (piv_opu[treat_label] - piv_opu[ctrl_label]) / piv_opu[ctrl_label] * 100
wk_orders.to_csv(f'{MARTS}/experiment_weekly.csv', index=False)
piv_opu.to_csv(f'{MARTS}/experiment_weekly_lift.csv', index=False)

# Save JSON
out_json = dict(
    treat_label=str(treat_label),
    ctrl_label=str(ctrl_label),
    n_treat=n_treat,
    n_ctrl=n_ctrl,
    srm_p=float(srm_p),
    city_p=float(city_p),
    pre_orders_treat=float(pre_t.mean()),
    pre_orders_ctrl=float(pre_c.mean()),
    pre_orders_p=float(pre_p),
    tenure_treat=float(ten_t.mean()) if len(ten_t) else None,
    tenure_ctrl=float(ten_c.mean()) if len(ten_c) else None,
    tenure_p=float(ten_p) if not np.isnan(ten_p) else None,
    metrics=metrics.to_dict(orient='records'),
    weekly_lift=piv_opu.to_dict(orient='records')
)
json.dump(out_json, open(f'{MARTS}/experiment.json', 'w'), indent=2)

# ── 4. Write report/M4_experiment.md ───────────────────────────────────────────
md = [
    "# M4 Experiment Readout: Free Delivery vs Control",
    "",
    "## 1. Randomisation & Balance Checks",
    f"| Check | Treatment (`{treat_label}`) | Control (`{ctrl_label}`) | p-value | Pass? |",
    "|---|---|---|---|---|",
    f"| Sample size (SRM) | {n_treat:,} | {n_ctrl:,} | {srm_p:.4f} | {'✅' if srm_p > 0.05 else '⚠️'} |",
    f"| Pre-launch orders/user | {pre_t.mean():.4f} | {pre_c.mean():.4f} | {pre_p:.4f} | {'✅' if pre_p > 0.05 else '⚠️'} |",
    f"| City distribution (Chi²) | — | — | {city_p:.4f} | {'✅' if city_p > 0.05 else '⚠️'} |",
]
if len(ten_t):
    md.append(f"| Signup tenure (days) | {ten_t.mean():.1f} | {ten_c.mean():.1f} | {ten_p:.4f} | {'✅' if ten_p > 0.05 else '⚠️'} |")

md += [
    "",
    "## 2. Treatment Effects (Since Launch, 95% CIs)",
    "| Metric | Treatment | Control | Diff | Lift % | 95% CI | p-value |",
    "|---|---|---|---|---|---|---|",
]
for _, r in metrics.iterrows():
    md.append(
        f"| {r['metric']} | {r['treat']:.4f} | {r['ctrl']:.4f} | {r['diff']:+.4f} | "
        f"{r['lift_pct']:+.2f}% | [{r['ci_low']:+.4f}, {r['ci_high']:+.4f}] | {r['p_val']:.4g} |"
    )

md += [
    "",
    "## 3. Weekly Lift (Novelty Effect Check)",
    f"| Week | `{treat_label}` orders/user | `{ctrl_label}` orders/user | Lift % |",
    "|---|---|---|---|",
]
for _, r in piv_opu.iterrows():
    md.append(f"| Week {int(r['week'])} | {r[treat_label]:.4f} | {r[ctrl_label]:.4f} | {r['lift_pct']:+.2f}% |")

md += [
    "",
    "## 4. Economics Takeaway",
    f"- Free delivery drives a **{freq_res['lift_pct']:+.2f}%** lift in night orders per assigned user.",
    f"- Waiving the delivery fee shifts margin per night order from **₹{cm_ord_res['ctrl']:.2f}** to **₹{cm_ord_res['treat']:.2f}** (diff: **₹{cm_ord_res['diff']:+.2f}**).",
    f"- Net impact on night contribution margin per assigned user: **₹{cm_user_res['diff']:+.2f}** (95% CI: [{cm_user_res['ci_low']:+.2f}, {cm_user_res['ci_high']:+.2f}]).",
]

open(f'{REPORT}/M4_experiment.md', 'w').write("\n".join(md))

print("=== M4 EXPERIMENT READOUT COMPLETE ===")
print(f"Using margin column: {cm_col}")
print(metrics.to_string(index=False))
print("\n=== WEEKLY LIFT ===")
print(piv_opu.to_string(index=False))
print("\nSaved: data/marts/experiment.json, experiment_summary.csv, experiment_weekly*.csv, report/M4_experiment.md")
