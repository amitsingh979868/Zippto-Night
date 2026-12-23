"""M1 cleaning pipeline. Run: python src/clean.py <raw_dir> <out_dir>
Steps (each logs rows before/after): 1 UTC->IST, 2 city map, 3 drop tests, 4 dedupe,
5 split refunds & net, 6 drop cancelled."""
import sys, json, pandas as pd, numpy as np
RAW = sys.argv[1] if len(sys.argv) > 1 else 'data/raw'
OUT = sys.argv[2] if len(sys.argv) > 2 else 'data/clean'
CITY = {'bengaluru':'Bengaluru','bangalore':'Bengaluru','blr':'Bengaluru','mumbai':'Mumbai','bombay':'Mumbai',
        'gurugram':'Gurugram','gurgaon':'Gurugram','hyderabad':'Hyderabad','hyd':'Hyderabad'}
steps = []
def log(step, issue, before, after, affected, fix):
    steps.append(dict(step=step, issue=issue, rows_before=before, rows_after=after, rows_affected=affected, fix=fix))

o = pd.read_csv(f'{RAW}/orders.csv'); n0 = len(o)

# 1. timestamps: legacy_pos = UTC (ISO 'Z'), app = IST
utc = o.created_at.str.endswith('Z')
ts = pd.to_datetime(o.created_at.str.replace('Z','',regex=False).str.replace('T',' '))
o['ts_ist'] = ts + pd.to_timedelta(np.where(utc, 330, 0), unit='m')
naive_night = int((ts.dt.hour < 4).sum()); true_night = int((o.ts_ist.dt.hour < 4).sum())
o['was_utc'] = utc
log(1, 'UTC and IST timestamps mixed (legacy_pos rows end in Z)', n0, len(o), int(utc.sum()),
    f'+5:30 on UTC rows. Rows in 00-04 window: {naive_night} if ignored vs {true_night} correct')

# 2. city spellings
raw_city = o.city
o['city'] = o.city.str.strip().str.lower().map(CITY); assert o.city.notna().all()
log(2, 'City spellings/case/trailing spaces (13 variants)', len(o), len(o),
    int((raw_city != o.city).sum()), f'strip+lower+map to 4 cities; trailing-space rows={int((raw_city!=raw_city.str.strip()).sum())}')

# 3. test orders
b = len(o); tests = o.is_test
t_dup_rows = int(o[tests].order_id.duplicated(keep=False).sum())
o = o[~o.is_test]
log(3, 'Test orders (is_test, customer C_TEST_QA, ids T*)', b, len(o), int(tests.sum()), f'dropped; {t_dup_rows} of these rows were also duplicates')

# 4. duplicates (same order_id logged by app and legacy_pos)
b = len(o); d = o.order_id.duplicated(keep='first')
same_instant = bool((o[o.order_id.duplicated(keep=False)].groupby('order_id').ts_ist.nunique() == 1).all())
o = o[~d].copy()
log(4, 'Duplicate order rows (same order twice, once per source system)', b, len(o), int(d.sum()),
    f'kept first per order_id; all pairs identical after UTC fix: {same_instant}')

# 5. refunds
b = len(o)
ref = o[o.status == 'REFUNDED'].copy(); ref['base_id'] = ref.order_id.str[:-2]
o = o[o.status != 'REFUNDED'].copy()
matched = int(ref.base_id.isin(o.order_id).sum())
o['refund_gmv'] = o.order_id.map(ref.groupby('base_id').gmv.sum().mul(-1)).fillna(0.0)
log(5, 'Refunds as negative rows (-R ids)', b, len(o), len(ref),
    f'split out, linked by id minus -R ({matched}/{len(ref)} matched), refund_gmv added to base order; refunded GMV total {ref.gmv.sum()*-1:.2f}')

# 6. cancelled
b = len(o); c = o.status == 'CANCELLED'
o = o[~c].copy()
log(6, 'Cancelled orders', b, len(o), int(c.sum()), 'dropped; keep DELIVERED only')

o['order_ts_ist'] = o.ts_ist.dt.strftime('%Y-%m-%d %H:%M:%S')
cols = ['order_id','customer_id','store_id','rider_id','city','order_ts_ist','source_system','gmv','discount','delivery_fee',
        'promo_code','promised_minutes','delivered_minutes','refund_gmv']
o[cols].to_csv(f'{OUT}/orders_clean.csv', index=False)
json.dump(steps, open(f'{OUT}/cleaning_log.json','w'), indent=1)
print(pd.DataFrame(steps).to_string(index=False))
print('FINAL delivered clean rows:', len(o))
