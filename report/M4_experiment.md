# M4 Experiment Readout: Free Delivery vs Control

## 1. Randomisation & Balance Checks
| Check | Treatment (`free_delivery`) | Control (`control`) | p-value | Pass? |
|---|---|---|---|---|
| Sample size (SRM) | 21,098 | 20,902 | 0.3389 | ✅ |
| Pre-launch orders/user | 0.0000 | 0.0000 | nan | ⚠️ |
| City distribution (Chi²) | — | — | 0.4925 | ✅ |
| Signup tenure (days) | 253.6 | 256.6 | 0.0088 | ⚠️ |

## 2. Treatment Effects (Since Launch, 95% CIs)
| Metric | Treatment | Control | Diff | Lift % | 95% CI | p-value |
|---|---|---|---|---|---|---|
| Night conversion rate | 0.2153 | 0.2118 | +0.0035 | +1.67% | [-0.0043, +0.0114] | 0.3773 |
| Night orders / assigned user | 0.7467 | 0.6501 | +0.0966 | +14.85% | [+0.0670, +0.1262] | 1.661e-10 |
| Night AOV (INR) | 475.5359 | 474.5427 | +0.9932 | +0.21% | [-4.1892, +6.1756] | 0.7072 |
| Contribution margin / night order (INR) | -32.9317 | -8.2941 | -24.6376 | +297.05% | [-25.8821, -23.3931] | 0 |
| Night contribution margin / assigned user (INR) | -24.5903 | -5.3922 | -19.1980 | +356.03% | [-20.5053, -17.8908] | 3.289e-180 |

## 3. Weekly Lift (Novelty Effect Check)
| Week | `free_delivery` orders/user | `control` orders/user | Lift % |
|---|---|---|---|
| Week 1 | 0.1084 | 0.0794 | +36.57% |
| Week 2 | 0.1003 | 0.0789 | +27.19% |
| Week 3 | 0.0954 | 0.0851 | +12.05% |
| Week 4 | 0.0904 | 0.0790 | +14.42% |
| Week 5 | 0.0883 | 0.0801 | +10.19% |
| Week 6 | 0.0917 | 0.0815 | +12.51% |
| Week 7 | 0.0880 | 0.0819 | +7.47% |
| Week 8 | 0.0842 | 0.0843 | -0.03% |

## 4. Economics Takeaway
- Free delivery drives a **+14.85%** lift in night orders per assigned user.
- Waiving the delivery fee shifts margin per night order from **₹-8.29** to **₹-32.93** (diff: **₹-24.64**).
- Net impact on night contribution margin per assigned user: **₹-19.20** (95% CI: [-20.51, -17.89]).