CREATE VIEW sales_detail AS
SELECT s.row_id, s.order_id, s.customer_id, s.segment, c.order_date, substr(c.order_date,1,7) month_start,
m.region, m.state, m.city, p.category, p.sub_category, p.product_name, s.amount4
FROM sale s JOIN calendar c ON c.day_key=s.day_key
JOIN market m ON m.market_key=s.market_key JOIN product p ON p.product_key=s.product_key;
