SELECT COUNT(*) lines, COUNT(DISTINCT order_id) orders, COUNT(DISTINCT customer_id) customers,
SUM(amount4)/10000.0 sales_usd, ROUND(SUM(amount4)/10000.0/COUNT(DISTINCT order_id),2) aov,
CASE WHEN COUNT(*)=9800 AND ABS(SUM(amount4)-22615367827)/22615367827.0<=0.001 THEN 'PASS' ELSE 'CHECK' END reconciliation
FROM sales_detail;
WITH totals AS (SELECT product_name,SUM(amount4)/10000.0 usd FROM sales_detail GROUP BY product_name),
ranked AS (SELECT totals.*,ROW_NUMBER() OVER(ORDER BY usd DESC, product_name) position_no FROM totals)
SELECT * FROM ranked WHERE position_no<=10 ORDER BY position_no;
WITH monthly AS (SELECT month_start,SUM(amount4)/10000.0 usd FROM sales_detail GROUP BY month_start)
SELECT month_start,usd,usd-LAG(usd) OVER(ORDER BY month_start) change_usd,
SUM(usd) OVER(ORDER BY month_start) cumulative_usd FROM monthly ORDER BY month_start;
SELECT region,state,SUM(amount4)/10000.0 usd FROM sales_detail GROUP BY region,state ORDER BY region,usd DESC;
