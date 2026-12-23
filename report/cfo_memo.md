cat > report/cfo_memo.md <<'EOF'
# CFO Memo: Zippto Night Owl (Midnight–4 AM IST)

**To:** Chief Financial Officer  
**From:** Data Analytics Team  
**Date:** December 24, 2026  
**Subject:** Night Owl Profitability & Free-Delivery Experiment Decision

---

## Decision
**1. End the free-delivery promotion on night orders immediately.**  
**2. Pause or restructure Night Owl in Hyderabad and Gurugram; keep it running conditionally in Bengaluru and Mumbai** while testing a higher minimum order value or lower fixed dark-store cost.

Night orders as a whole lose **₹21.52 per order** (**−₹6.32L** over 8 weeks since launch) compared to **+₹97.17** during the day (**+₹1.40 Cr** total). The free-delivery experiment increases losses further with no lasting habit formation.

---

## Three Pieces of Evidence

### 1. Fixed store costs and night rider payouts push nights into negative margin
Per night order since launch (29,343 orders across 16 stores and 56 nights):
- **Net revenue:** ₹113.71 (AOV ₹475.08, vs ₹575.30 day)
- **Rider cost:** −₹58.00 (vs ₹34.81 day)
- **Packaging:** −₹7.00
- **Fixed night store cost:** −₹70.23 (₹20.61L total across all store-nights, including zero-order nights)
- **Contribution margin:** **−₹21.52 / order** (or **−₹24.36** after refunds)

Without fixed store costs, night orders are contribution-positive (**+₹48.71 / order**). The loss is concentrated in lower-volume cities: **Hyderabad (−₹52.14)** and **Gurugram (−₹50.65)**, whereas **Bengaluru (−₹1.77)** and **Mumbai (−₹9.41)** are close to breakeven.

### 2. The free-delivery lift (+14.85% overall) is a novelty effect that disappeared by Week 8
- Overall orders per assigned user: **0.7467** (free delivery) vs **0.6501** (control), a **+14.85%** lift (*p* = 1.66×10⁻¹⁰).
- **Weekly decay:** Lift started at **+36.57%** in Week 1, dropped to **+10–14%** in Weeks 3–6, and hit **−0.03% in Week 8**.
- **No acquisition or basket upside:** Night conversion rate (21.53% vs 21.18%, *p* = 0.38) and AOV (₹475.54 vs ₹474.54, *p* = 0.71) showed no statistically significant change.

### 3. Waiving the delivery fee burns an extra ₹19.20 per assigned user
- Margin per night order dropped from **−₹8.29** (control) to **−₹32.93** (free delivery), a **−₹24.64** drop per order (nearly the entire ₹25 waived fee).
- Net margin per assigned user fell from **−₹5.39** to **−₹24.59** (**−₹19.20 / user**, *p* = 3.29×10⁻¹⁸⁰).

---

## Key Risks & What We Would Monitor
1. **Retention risk in core cities:** Night orders have an **85.72% repeat rate** and **80.31% on-time rate** (vs 66.58% day). Cutting Night Owl abruptly in Bengaluru/Mumbai could hurt loyal high-frequency users.
2. **8-week observation window:** While the Week 8 lift hit zero, seasonal or post-festival effects could mask long-term habit formation; a smaller, targeted holdout in Bengaluru/Mumbai would confirm demand at a ₹25 delivery fee.
3. **Store-night allocation:** Consolidating night operations into fewer dark stores per city in Hyderabad and Gurugram could cut the **₹70.23** fixed-cost burden without shutting down the city completely.
EOF