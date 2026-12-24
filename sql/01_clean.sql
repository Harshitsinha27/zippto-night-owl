CREATE OR REPLACE TABLE raw AS SELECT * FROM read_csv('data/orders.csv.gz', header=true, types={'created_at':'VARCHAR'});
CREATE OR REPLACE TABLE typed AS SELECT * REPLACE (
  CASE lower(trim(city)) WHEN 'bombay' THEN 'Mumbai' WHEN 'mumbai' THEN 'Mumbai'
    WHEN 'bangalore' THEN 'Bengaluru' WHEN 'blr' THEN 'Bengaluru' WHEN 'bengaluru' THEN 'Bengaluru'
    WHEN 'gurgaon' THEN 'Gurugram' WHEN 'gurugram' THEN 'Gurugram'
    WHEN 'hyd' THEN 'Hyderabad' WHEN 'hyderabad' THEN 'Hyderabad' END AS city),
  -- 'Z' rows are UTC: shift +5:30 to IST
  strptime(replace(replace(created_at,'T',' '),'Z',''),'%Y-%m-%d %H:%M:%S')
    + CASE WHEN created_at LIKE '%Z' THEN INTERVAL 330 MINUTE ELSE INTERVAL 0 MINUTE END AS ts
FROM raw;
-- one row per (order_id, status); the app (IST) copy is preferred
CREATE OR REPLACE TABLE dedup AS SELECT * FROM typed
  QUALIFY row_number() OVER (PARTITION BY order_id, status ORDER BY source_system) = 1;
CREATE OR REPLACE TABLE refunds AS SELECT regexp_replace(order_id,'-R$','') AS order_id, sum(-gmv) AS refund
  FROM dedup WHERE status='REFUNDED' AND NOT is_test GROUP BY 1;
-- delivered, non-test orders; refunds take the ORIGINAL order's time
CREATE OR REPLACE TABLE orders AS SELECT d.order_id, d.customer_id, d.store_id, d.city, d.ts,
  d.gmv, d.discount, d.delivery_fee, d.promised_minutes, d.delivered_minutes,
  coalesce(r.refund,0)::DOUBLE AS refund, hour(d.ts)<4 AS night, d.ts>=TIMESTAMP '2026-09-28' AS since_launch,
  (0.22*(d.gmv-d.discount)+d.delivery_fee)::DOUBLE AS net_revenue, c.rider_cost_per_order AS rider_cost, 7.0::DOUBLE AS packaging
FROM dedup d LEFT JOIN refunds r USING(order_id)
JOIN read_csv('data/cost_rider_by_hour.csv') c ON c.hour=hour(d.ts)
WHERE d.status='DELIVERED' AND NOT d.is_test;
-- night store cost: every night-enabled store, every night since launch, orders or not
CREATE OR REPLACE TABLE store_nights AS SELECT s.store_id, s.city, n.night_date::DATE AS night_date, 2300.0::DOUBLE AS store_cost
FROM read_csv('data/stores.csv') s,
 (SELECT unnest(generate_series(DATE '2026-09-28',(SELECT max(ts)::DATE FROM orders),INTERVAL 1 DAY)) night_date) n
WHERE s.night_enabled;
