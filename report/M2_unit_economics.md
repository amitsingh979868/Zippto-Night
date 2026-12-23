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