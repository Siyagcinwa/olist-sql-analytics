-- Olist analysis queries (SQL Server)
-- Run these after load_data.py has loaded the tables.
-- I ran each query on its own (highlight it and press F5).

USE OlistAnalytics;


-- 1. Monthly revenue and number of orders
-- Question: how has revenue changed over time?
-- price is in order_items and the date is in orders, so I joined them on order_id.
-- I only counted delivered orders so cancelled orders don't inflate the numbers.
-- COUNT(DISTINCT order_id) because one order can have more than one item.
SELECT
    YEAR(o.order_purchase_timestamp)  AS order_year,
    MONTH(o.order_purchase_timestamp) AS order_month,
    COUNT(DISTINCT o.order_id)        AS total_orders,
    SUM(oi.price)                     AS revenue
FROM orders o
JOIN order_items oi ON o.order_id = oi.order_id
WHERE o.order_status = 'delivered'
GROUP BY YEAR(o.order_purchase_timestamp), MONTH(o.order_purchase_timestamp)
ORDER BY order_year, order_month;


-- 2. Revenue per year
-- Question: which year earned the most?
-- Same as query 1 but grouped by year only.
-- Note: 2018 only goes up to August so it can't be compared directly to 2017.
SELECT
    YEAR(o.order_purchase_timestamp) AS order_year,
    COUNT(DISTINCT o.order_id)       AS total_orders,
    SUM(oi.price)                    AS revenue
FROM orders o
JOIN order_items oi ON o.order_id = oi.order_id
WHERE o.order_status = 'delivered'
GROUP BY YEAR(o.order_purchase_timestamp)
ORDER BY order_year;


-- 3. Top 10 product categories by revenue
-- Question: which categories make the most money?
-- The category names in products are in Portuguese, so I joined the
-- translation table to get the English names.
-- I need to join order_items -> products -> category_translation to get there.
-- Note: this one doesn't filter by order_status, so it includes all orders.
SELECT TOP 10
    t.product_category_name_english AS category,
    COUNT(*)                        AS items_sold,
    SUM(oi.price)                   AS revenue
FROM order_items oi
JOIN products p              ON oi.product_id = p.product_id
JOIN category_translation t  ON p.product_category_name = t.product_category_name
GROUP BY t.product_category_name_english
ORDER BY revenue DESC;


-- 4. Late vs on-time deliveries and review scores
-- Question: do late deliveries get worse reviews?
-- An order is "Late" if it arrived after the estimated delivery date.
-- I used CASE to label each order as Late or On time.
-- I left out orders with no delivery date because we can't tell if they were late.
-- review_score * 1.0 turns the score into a decimal, otherwise AVG rounds the
-- answer down to a whole number (so we'd get 4 instead of 4.29).
-- The CASE is written twice because GROUP BY can't use the column alias.
SELECT
    CASE
        WHEN o.order_delivered_customer_date > o.order_estimated_delivery_date
        THEN 'Late'
        ELSE 'On time'
    END                            AS delivery_status,
    COUNT(*)                       AS total_reviews,
    AVG(r.review_score * 1.0)      AS avg_review_score
FROM orders o
JOIN order_reviews r ON o.order_id = r.order_id
WHERE o.order_status = 'delivered'
  AND o.order_delivered_customer_date IS NOT NULL
GROUP BY
    CASE
        WHEN o.order_delivered_customer_date > o.order_estimated_delivery_date
        THEN 'Late'
        ELSE 'On time'
    END;


-- 5a. Total number of customers who have ordered
-- customer_unique_id is the real person. customer_id changes with every order,
-- so counting customer_id would give the wrong answer.
SELECT COUNT(DISTINCT c.customer_unique_id) AS total_customers
FROM customers c
JOIN orders o ON c.customer_id = o.customer_id
WHERE o.order_status = 'delivered';


-- 5b. Number of customers who ordered more than once
-- The inside query groups by customer and keeps only the ones with more than
-- 1 order (HAVING works on the groups, WHERE works on single rows).
-- The outside query then just counts how many customers are left.
SELECT COUNT(*) AS repeat_customers
FROM (
    SELECT c.customer_unique_id
    FROM customers c
    JOIN orders o ON c.customer_id = o.customer_id
    WHERE o.order_status = 'delivered'
    GROUP BY c.customer_unique_id
    HAVING COUNT(o.order_id) > 1
) AS repeat_list;

-- Repeat rate = repeat_customers / total_customers * 100
-- 2801 / 93358 * 100 = about 3.0%