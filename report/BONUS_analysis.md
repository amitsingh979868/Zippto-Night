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