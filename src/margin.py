"""Phase 3 (M2): contribution margin per order, by hour band and city. Run: python src/margin.py
Build per order:  GMV -> minus discount -> net revenue = 22% x (GMV - discount) + delivery fee
                  -> minus rider cost (by hour) -> minus packaging (7) -> minus night store cost
Night store cost = night-enabled stores per city x nights since launch x 2300, spread over that city's night orders,
so store-nights with zero orders are still paid for."""
import json, pandas as pd, numpy as np
LAUNCH = '2026-09-28 00:00:00'
cs = json.load(open('data/raw/cost_sheet.json'))
GM, PACK, STORE = cs['gross_margin_on_goods'], cs['packaging_cost_per_order'], cs['night_store_cost_per_store_per_night_inr']
o = pd.read_csv('data/clean/orders_clean.csv'); st = pd.read_csv('data/raw/stores.csv')
rider = pd.read_csv('data/raw/cost_rider_by_hour.csv').set_index('hour').rider_cost_per_order
p = o[o.order_ts_ist >= LAUNCH].copy()
p['hour'] = p.order_ts_ist.str[11:13].astype(int)
p['band'] = np.where(p.hour < 4, 'night', 'day')
p['hour_band'] = pd.cut(p.hour, [-1,3,10,16,23], labels=['00-04 night','04-11 morning','11-17 afternoon','17-24 evening'])
nights = p.order_ts_ist.str[:10].nunique()
ne = st[st.night_enabled].groupby('city').size()
store_total = ne * nights * STORE
night_n = p[p.band == 'night'].groupby('city').size()
p['discount_amt'] = p.discount
p['net_revenue'] = GM * (p.gmv - p.discount) + p.delivery_fee
p['rider_cost'] = p.hour.map(rider); p['packaging'] = PACK
p['store_alloc'] = np.where(p.band == 'night', p.city.map(store_total / night_n), 0.0)
p['cm'] = p.net_revenue - p.rider_cost - p.packaging - p.store_alloc
p['cm_ex_store'] = p.cm + p.store_alloc
p['cm_after_refund'] = p.cm - GM * p.refund_gmv
p.to_csv('data/marts/orders_margin.csv', index=False)

def tbl(g):
    a = p.groupby(g, observed=True).agg(orders=('cm','size'), gmv=('gmv','sum'), discount=('discount','sum'), delivery_fee=('delivery_fee','sum'),
        net_revenue=('net_revenue','sum'), rider=('rider_cost','sum'), packaging=('packaging','sum'), store=('store_alloc','sum'), cm_total=('cm','sum'))
    out = pd.DataFrame({'orders': a.orders, 'avg_gmv': a.gmv/a.orders, 'avg_discount': a.discount/a.orders, 'avg_fee': a.delivery_fee/a.orders,
        'net_rev_per_order': a.net_revenue/a.orders, 'rider_per_order': a.rider/a.orders, 'packaging_per_order': a.packaging/a.orders,
        'store_per_order': a.store/a.orders, 'cm_per_order': a.cm_total/a.orders, 'cm_total': a.cm_total})
    return out.round(2)
by_band, by_hb, by_city_band, by_hour = tbl('band'), tbl('hour_band'), tbl(['city','band']), tbl('hour')
sens = pd.DataFrame({'cm_per_order': p.groupby('band').cm.mean(), 'excluding_store_cost': p.groupby('band').cm_ex_store.mean(),
                     'after_refunds': p.groupby('band').cm_after_refund.mean()}).round(2)
for name, df in [('by_band', by_band), ('by_hour_band', by_hb), ('by_city_band', by_city_band), ('by_hour', by_hour), ('sensitivity', sens)]:
    df.to_csv(f'data/marts/margin_{name}.csv')
n = by_band.loc['night']; d = by_band.loc['day']
verdict = 'NEGATIVE' if n.cm_per_order < 0 else 'POSITIVE'
md = ['# M2 Unit economics (since launch, 28 Sep 2026)', '',
 f'Nights since launch: {nights}. Night-enabled stores: {int(ne.sum())}. Total night store cost: Rs {store_total.sum():,.0f}.', '',
 '## Waterfall per order (Rs)', '', '| Step | Night | Day |', '|---|---|---|',
 f'| Avg GMV | {n.avg_gmv:.2f} | {d.avg_gmv:.2f} |', f'| Avg discount | {n.avg_discount:.2f} | {d.avg_discount:.2f} |',
 f'| Net revenue (22% x (GMV-discount) + fee) | {n.net_rev_per_order:.2f} | {d.net_rev_per_order:.2f} |',
 f'| Rider cost | {n.rider_per_order:.2f} | {d.rider_per_order:.2f} |', f'| Packaging | {n.packaging_per_order:.2f} | {d.packaging_per_order:.2f} |',
 f'| Night store cost (allocated) | {n.store_per_order:.2f} | 0.00 |', f'| **Contribution margin per order** | **{n.cm_per_order:.2f}** | **{d.cm_per_order:.2f}** |', '',
 f'**Conclusion: night orders are margin-{verdict.lower()}** ({n.cm_per_order:.2f} per order, Rs {n.cm_total:,.0f} in total).', '',
 '## By city and band', '', by_city_band.reset_index().to_markdown(index=False), '', '## By hour band', '', by_hb.reset_index().to_markdown(index=False), '',
 '## Sensitivity (margin per order)', '', sens.reset_index().to_markdown(index=False)]
open('report/M2_unit_economics.md', 'w').write('\n'.join(md))
print(by_band.T.to_string()); print(); print(by_city_band.cm_per_order.unstack().to_string()); print(); print(sens.to_string())
print('\nNights:', nights, '| store cost total:', store_total.sum(), '| night orders:', int(n.orders))
