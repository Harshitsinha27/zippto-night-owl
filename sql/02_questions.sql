-- Q1
SELECT count(*) AS delivered_orders FROM orders;
-- Q2
SELECT city, round(sum(gmv-refund),2) AS net_gmv FROM orders WHERE since_launch GROUP BY 1 ORDER BY 2 DESC;
-- Q3
SELECT round(100.0*avg(night::INT),3) AS night_share_pct FROM orders WHERE since_launch;
-- Q4
SELECT night, round(avg(gmv),2) AS aov FROM orders WHERE since_launch GROUP BY 1 ORDER BY 1;
-- Q5
SELECT night, round(100.0*avg((delivered_minutes<=promised_minutes)::INT),2) AS on_time_pct FROM orders WHERE since_launch GROUP BY 1 ORDER BY 1;
-- Q6
SELECT night, round((sum(net_revenue-rider_cost-packaging) - CASE WHEN night THEN (SELECT sum(store_cost) FROM store_nights) ELSE 0 END)/count(*),2) AS cm_per_order
FROM orders WHERE since_launch GROUP BY night ORDER BY night;
-- Q7
SELECT o.city, round((o.m-s.c)/o.n,2) AS night_cm_per_order FROM
 (SELECT city, sum(net_revenue-rider_cost-packaging) m, count(*) n FROM orders WHERE since_launch AND night GROUP BY 1) o
 JOIN (SELECT city, sum(store_cost) c FROM store_nights GROUP BY 1) s USING(city) ORDER BY 2;
-- Q8
SELECT round(100.0*avg((n>=2)::INT),2) AS night_repeat_pct, count(*) AS night_customers
FROM (SELECT customer_id, count(*) n FROM orders WHERE since_launch AND night GROUP BY 1);
-- Q9
SELECT night, round(100.0*sum(refund)/sum(gmv),3) AS refund_rate_pct FROM orders WHERE since_launch GROUP BY 1 ORDER BY 1;
-- Q10
SELECT (SELECT count(*) FROM raw)-(SELECT count(*) FROM dedup) AS duplicate_rows_removed;
-- Q11
SELECT count(*) AS utc_raw_rows FROM raw WHERE created_at LIKE '%Z';
-- Q12
WITH u AS (SELECT a.experiment_group g, a.customer_id, count(o.order_id) n
  FROM read_csv('data/experiment_assignment.csv') a
  LEFT JOIN orders o ON o.customer_id=a.customer_id AND o.night AND o.since_launch GROUP BY 1,2)
SELECT g, count(*) users, sum(n) night_orders, round(avg(n),4) per_user,
  round(100*(avg(n)/min(avg(n)) OVER ()-1),2) lift_vs_lower_pct FROM u GROUP BY 1 ORDER BY 1;
