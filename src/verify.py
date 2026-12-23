"""Checks the key numbers. Run: python src/verify.py   (prints PASS/FAIL per check)"""
import pandas as pd, json
from run_sql import run
eng, R = run(print_out=False)
def v(k, i=0): return R[k][i]
checks = []
def chk(name, got, exp, tol=0.011): checks.append((name, got, exp, abs(float(got) - float(exp)) <= tol))
chk('Q1 delivered orders', v('Q1').iloc[0,0], 316981, 0)
chk('Q3 night share %', v('Q3').night_share_pct[0], 16.89)
q4 = v('Q4').set_index('band').aov; chk('Q4 night AOV', q4['night'], 475.08); chk('Q4 day AOV', q4['day'], 575.30)
q5 = v('Q5').set_index('band').on_time_pct; chk('Q5 night on-time', q5['night'], 80.31); chk('Q5 day on-time', q5['day'], 66.58)
q6 = v('Q6').set_index('band').cm_per_order; chk('Q6 night margin', q6['night'], -21.52); chk('Q6 day margin', q6['day'], 97.17)
q7 = v('Q7'); chk('Q7 worst city margin', q7.night_cm_per_order[0], -52.14); assert q7.city[0] == 'Hyderabad'
chk('Q8 repeat %', v('Q8').night_repeat_pct[0], 85.72)
q9 = v('Q9').set_index('band').refund_rate_pct; chk('Q9 night refund', q9['night'], 2.72); chk('Q9 day refund', q9['day'], 1.81)
q10 = v('Q10'); chk('Q10 duplicates (all)', q10.duplicate_rows_all[0], 3702, 0); chk('Q10 after test removal', q10.duplicate_rows_after_test_removal[0], 3685, 0)
chk('Q11 UTC rows', v('Q11').utc_rows[0], 102224, 0)
q12 = v('Q12').set_index('experiment_group'); chk('Q12 free per user', q12.night_orders_per_user['free_delivery'], 0.7467, 0.0001)
chk('Q12 control per user', q12.night_orders_per_user['control'], 0.6501, 0.0001); chk('Q12 lift %', q12.lift_vs_control_pct['free_delivery'], 14.85)
q2 = v('Q2'); chk('Q2 top city net GMV (Bengaluru)', q2.net_gmv[0], 32120000, 60000); assert q2.city[0] == 'Bengaluru'
print('engine:', eng)
for n, g, e, ok in checks: print(('PASS' if ok else 'FAIL'), n, '| got', g, '| expected', e)
print('\nALL PASS' if all(c[3] for c in checks) else '\nSOME CHECKS FAILED: paste this output to Claude')
