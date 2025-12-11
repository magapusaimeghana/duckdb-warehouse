-- 1. Top 5 selling products in each region by total revenue
SELECT
    st.region,
    p.product_name,
    SUM(f.total_amount) AS total_revenue,
    ROW_NUMBER() OVER (
        PARTITION BY st.region
        ORDER BY SUM(f.total_amount) DESC
    ) AS rn
FROM fact_sales f
JOIN dim_products p USING (product_id)
JOIN dim_stores st USING (store_id)
GROUP BY st.region, p.product_name
HAVING SUM(f.total_amount) > 0
QUALIFY rn <= 5;


-- 2. Monthly revenue by product category
SELECT
    DATE_TRUNC('month', f.order_date) AS month,
    p.category,
    SUM(f.total_amount) AS total_revenue
FROM fact_sales f
JOIN dim_products p USING (product_id)
GROUP BY month, p.category
ORDER BY month, total_revenue DESC;


-- 3. Top 10 customers by total spending
SELECT
    c.customer_name,
    c.customer_segment,
    SUM(f.total_amount) AS total_spent
FROM fact_sales f
JOIN dim_customers c USING (customer_id)
GROUP BY c.customer_name, c.customer_segment
ORDER BY total_spent DESC
LIMIT 10;
