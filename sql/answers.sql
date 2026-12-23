-- Zippto Night Owl: the 12 answers. Portable SQL (runs in DuckDB and SQLite).
-- Tables: orders_raw (raw orders.csv), orders_clean (output of src/clean.py: delivered, deduped, IST, refund_gmv netted),
--         stores, experiment_assignment, cost_rider_by_hour(hour, rider_cost_per_order).
-- Constants from cost_sheet.json: margin 0.22, packaging 7.0, night store cost 2300 per night-enabled store per night.
-- Launch = '2026-09-28 00:00:00' IST. Night = hour 0-3 IST.

-- Q1: delivered orders after cleaning (all 16 weeks)
SELECT COUNT(*) AS delivered_orders FROM orders_clean;

-- Q2: net GMV by city since launch, ranked
SELECT city, ROUND(SUM(gmv - refund_gmv), 2) AS net_gmv,
       RANK() OVER (ORDER BY SUM(gmv - refund_gmv) DESC) AS rnk
FROM orders_clean WHERE order_ts_ist >= '2026-09-28 00:00:00'
GROUP BY city ORDER BY net_gmv DESC;

-- Q3: night share of orders since launch (%)
SELECT ROUND(100.0 * SUM(CASE WHEN CAST(SUBSTR(order_ts_ist,12,2) AS INTEGER) < 4 THEN 1 ELSE 0 END) / COUNT(*), 2) AS night_share_pct,
       SUM(CASE WHEN CAST(SUBSTR(order_ts_ist,12,2) AS INTEGER) < 4 THEN 1 ELSE 0 END) AS night_orders, COUNT(*) AS all_orders
FROM orders_clean WHERE order_ts_ist >= '2026-09-28 00:00:00';

-- Q4: AOV (GMV) night vs day since launch
SELECT CASE WHEN CAST(SUBSTR(order_ts_ist,12,2) AS INTEGER) < 4 THEN 'night' ELSE 'day' END AS band,
       ROUND(AVG(gmv), 2) AS aov
FROM orders_clean WHERE order_ts_ist >= '2026-09-28 00:00:00' GROUP BY 1 ORDER BY 1;

-- Q5: on-time % (delivered_minutes <= promised_minutes) night vs day since launch
SELECT CASE WHEN CAST(SUBSTR(order_ts_ist,12,2) AS INTEGER) < 4 THEN 'night' ELSE 'day' END AS band,
       ROUND(100.0 * AVG(CASE WHEN delivered_minutes <= promised_minutes THEN 1.0 ELSE 0.0 END), 2) AS on_time_pct
FROM orders_clean WHERE order_ts_ist >= '2026-09-28 00:00:00' GROUP BY 1 ORDER BY 1;

-- Q6 + Q7 share one margin build. Night store cost = night-enabled stores per city x nights x 2300,
-- spread over that city's night orders (so store-nights with no orders are still paid for).
-- Q6: contribution margin per order, night vs day
WITH p AS (
  SELECT o.*, CAST(SUBSTR(order_ts_ist,12,2) AS INTEGER) AS hr
  FROM orders_clean o WHERE order_ts_ist >= '2026-09-28 00:00:00'),
nights AS (SELECT COUNT(DISTINCT SUBSTR(order_ts_ist,1,10)) AS n FROM p),
store_cost AS (
  SELECT s.city, COUNT(*) * (SELECT n FROM nights) * 2300.0 AS total_cost
  FROM stores s WHERE CAST(s.night_enabled AS VARCHAR) IN ('True','true','1') GROUP BY s.city),
night_n AS (SELECT city, COUNT(*) AS n FROM p WHERE hr < 4 GROUP BY city),
m AS (
  SELECT p.city, CASE WHEN hr < 4 THEN 'night' ELSE 'day' END AS band,
         0.22 * (gmv - discount) + delivery_fee AS net_rev,
         r.rider_cost_per_order AS rider, 7.0 AS pack,
         CASE WHEN hr < 4 THEN sc.total_cost / nn.n ELSE 0 END AS store_alloc
  FROM p JOIN cost_rider_by_hour r ON r.hour = p.hr
  LEFT JOIN store_cost sc ON sc.city = p.city LEFT JOIN night_n nn ON nn.city = p.city)
SELECT band, COUNT(*) AS orders, ROUND(AVG(net_rev - rider - pack - store_alloc), 2) AS cm_per_order
FROM m GROUP BY band ORDER BY band;

-- Q7: city with the most negative night margin per order (same build; first row = answer)
WITH p AS (
  SELECT o.*, CAST(SUBSTR(order_ts_ist,12,2) AS INTEGER) AS hr
  FROM orders_clean o WHERE order_ts_ist >= '2026-09-28 00:00:00'),
nights AS (SELECT COUNT(DISTINCT SUBSTR(order_ts_ist,1,10)) AS n FROM p),
store_cost AS (
  SELECT s.city, COUNT(*) * (SELECT n FROM nights) * 2300.0 AS total_cost
  FROM stores s WHERE CAST(s.night_enabled AS VARCHAR) IN ('True','true','1') GROUP BY s.city),
night_n AS (SELECT city, COUNT(*) AS n FROM p WHERE hr < 4 GROUP BY city)
SELECT p.city, ROUND(AVG(0.22 * (gmv - discount) + delivery_fee - r.rider_cost_per_order - 7.0 - sc.total_cost / nn.n), 2) AS night_cm_per_order
FROM p JOIN cost_rider_by_hour r ON r.hour = p.hr
JOIN store_cost sc ON sc.city = p.city JOIN night_n nn ON nn.city = p.city
WHERE p.hr < 4 GROUP BY p.city ORDER BY night_cm_per_order ASC;

-- Q8: night repeat rate (customers with a night order since launch who placed 2+ night orders)
WITH c AS (
  SELECT customer_id, COUNT(*) AS n FROM orders_clean
  WHERE order_ts_ist >= '2026-09-28 00:00:00' AND CAST(SUBSTR(order_ts_ist,12,2) AS INTEGER) < 4
  GROUP BY customer_id)
SELECT COUNT(*) AS night_customers, SUM(CASE WHEN n >= 2 THEN 1 ELSE 0 END) AS repeaters,
       ROUND(100.0 * SUM(CASE WHEN n >= 2 THEN 1 ELSE 0 END) / COUNT(*), 2) AS night_repeat_pct FROM c;

-- Q9: refund rate (refunded GMV / GMV) night vs day since launch
SELECT CASE WHEN CAST(SUBSTR(order_ts_ist,12,2) AS INTEGER) < 4 THEN 'night' ELSE 'day' END AS band,
       ROUND(100.0 * SUM(refund_gmv) / SUM(gmv), 2) AS refund_rate_pct
FROM orders_clean WHERE order_ts_ist >= '2026-09-28 00:00:00' GROUP BY 1 ORDER BY 1;

-- Q10: duplicate order rows removed (rows sharing an order_id in the raw file)
SELECT COUNT(*) - COUNT(DISTINCT order_id) AS duplicate_rows_all,
       (SELECT COUNT(*) - COUNT(DISTINCT order_id) FROM orders_raw WHERE CAST(is_test AS VARCHAR) NOT IN ('True','true','1')) AS duplicate_rows_after_test_removal
FROM orders_raw;

-- Q11: raw rows stamped in UTC (ISO timestamp ending in Z)
SELECT COUNT(*) AS utc_rows FROM orders_raw WHERE created_at LIKE '%Z';

-- Q12: night orders per assigned user since launch, by experiment group, and % lift
WITH users AS (SELECT experiment_group AS g, COUNT(*) AS u FROM experiment_assignment GROUP BY experiment_group),
n AS (SELECT e.experiment_group AS g, COUNT(*) AS night_orders
      FROM orders_clean o JOIN experiment_assignment e ON e.customer_id = o.customer_id
      WHERE o.order_ts_ist >= '2026-09-28 00:00:00' AND CAST(SUBSTR(o.order_ts_ist,12,2) AS INTEGER) < 4
      GROUP BY e.experiment_group),
r AS (SELECT users.g, u, night_orders, 1.0 * night_orders / u AS per_user FROM users JOIN n ON users.g = n.g)
SELECT g AS experiment_group, u AS assigned_users, night_orders, ROUND(per_user, 4) AS night_orders_per_user,
       ROUND(100.0 * (per_user / (SELECT per_user FROM r WHERE g = 'control') - 1), 2) AS lift_vs_control_pct
FROM r ORDER BY g;
