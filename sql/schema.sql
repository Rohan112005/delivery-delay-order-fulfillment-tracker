
-- =====================================================
-- DELIVERY DELAY & ORDER FULFILLMENT TRACKER
-- Database: SQLite
-- Purpose: Create orders table and calculated metrics
-- =====================================================


-- 1. CREATE ORDERS TABLE

CREATE TABLE IF NOT EXISTS orders (
    order_id TEXT PRIMARY KEY,
    order_time TEXT NOT NULL,
    dispatch_time TEXT,
    delivery_time TEXT,
    status TEXT NOT NULL,
    region TEXT NOT NULL,
    hub TEXT NOT NULL,
    route TEXT NOT NULL,
    promised_hours REAL NOT NULL,
    delay_reason TEXT
);


-- 2. REMOVE EXISTING METRICS VIEW

DROP VIEW IF EXISTS orders_with_metrics;


-- 3. CREATE METRICS VIEW

CREATE VIEW orders_with_metrics AS

SELECT
    measured.*,

    -- Calculate delay hours
    CASE
        WHEN measured.fulfillment_hours IS NULL THEN NULL

        WHEN measured.fulfillment_hours > measured.promised_hours
        THEN measured.fulfillment_hours - measured.promised_hours

        ELSE 0
    END AS delay_hours,

    -- Calculate on-time delivery status
    CASE
        WHEN measured.fulfillment_hours IS NULL THEN NULL

        WHEN measured.fulfillment_hours <= measured.promised_hours
        THEN 'Yes'

        ELSE 'No'
    END AS on_time

FROM (

    -- Calculate fulfillment time
    SELECT
        orders.*,

        CASE
            WHEN orders.status = 'Delivered'
                 AND orders.delivery_time IS NOT NULL

            THEN (
                julianday(orders.delivery_time)
                - julianday(orders.order_time)
            ) * 24.0

            ELSE NULL
        END AS fulfillment_hours

    FROM orders

) AS measured;


-- =====================================================
-- END OF SCHEMA
-- =====================================================
