-- All queries use the `orders_with_metrics` view created in schema.sql.

-- 1. Overall performance KPIs
SELECT
    COUNT(*) AS total_orders,
    SUM(CASE WHEN status = 'Delivered' AND fulfillment_hours IS NOT NULL THEN 1 ELSE 0 END) AS delivered_orders,
    ROUND(100.0 * SUM(CASE WHEN on_time = 'Yes' THEN 1 ELSE 0 END)
          / NULLIF(SUM(CASE WHEN fulfillment_hours IS NOT NULL THEN 1 ELSE 0 END), 0), 2) AS on_time_delivery_pct,
    ROUND(AVG(fulfillment_hours), 2) AS avg_fulfillment_hours,
    SUM(CASE WHEN on_time = 'No' THEN 1 ELSE 0 END) AS delayed_orders
FROM orders_with_metrics;

-- 2. Region-level performance
SELECT
    region,
    COUNT(*) AS delivered_orders,
    ROUND(AVG(fulfillment_hours), 2) AS avg_fulfillment_hours,
    ROUND(100.0 * SUM(CASE WHEN on_time = 'Yes' THEN 1 ELSE 0 END) / COUNT(*), 2) AS on_time_pct,
    SUM(CASE WHEN on_time = 'No' THEN 1 ELSE 0 END) AS delayed_orders
FROM orders_with_metrics
WHERE fulfillment_hours IS NOT NULL
GROUP BY region
ORDER BY on_time_pct ASC;

-- 3. Hubs with the longest average fulfillment time
SELECT
    hub,
    COUNT(*) AS delivered_orders,
    ROUND(AVG(fulfillment_hours), 2) AS avg_fulfillment_hours,
    SUM(CASE WHEN on_time = 'No' THEN 1 ELSE 0 END) AS delayed_orders
FROM orders_with_metrics
WHERE fulfillment_hours IS NOT NULL
GROUP BY hub
ORDER BY avg_fulfillment_hours DESC;

-- 4. Main reasons for late deliveries
SELECT
    delay_reason,
    COUNT(*) AS delayed_orders,
    ROUND(AVG(delay_hours), 2) AS avg_hours_over_promise
FROM orders_with_metrics
WHERE on_time = 'No'
GROUP BY delay_reason
ORDER BY delayed_orders DESC;

-- 5. Routes to investigate first (minimum 3 delivered orders)
SELECT
    route,
    COUNT(*) AS delivered_orders,
    SUM(CASE WHEN on_time = 'No' THEN 1 ELSE 0 END) AS delayed_orders,
    ROUND(100.0 * SUM(CASE WHEN on_time = 'No' THEN 1 ELSE 0 END) / COUNT(*), 2) AS delay_pct,
    ROUND(AVG(fulfillment_hours), 2) AS avg_fulfillment_hours
FROM orders_with_metrics
WHERE fulfillment_hours IS NOT NULL
GROUP BY route
HAVING COUNT(*) >= 3
ORDER BY delay_pct DESC, delayed_orders DESC
LIMIT 10;

-- 6. Compare orders created during different hours of the day
SELECT
    CAST(strftime('%H', order_time) AS INTEGER) AS order_hour,
    COUNT(*) AS total_orders,
    SUM(CASE WHEN on_time = 'No' THEN 1 ELSE 0 END) AS delayed_orders
FROM orders_with_metrics
GROUP BY CAST(strftime('%H', order_time) AS INTEGER)
ORDER BY order_hour;
