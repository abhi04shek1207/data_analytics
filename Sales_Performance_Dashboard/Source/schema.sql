CREATE TABLE calendar(day_key NUMBER PRIMARY KEY, order_date VARCHAR2(10) NOT NULL);
CREATE TABLE market(market_key NUMBER PRIMARY KEY, region VARCHAR2(40), state VARCHAR2(60), city VARCHAR2(80));
CREATE TABLE product(product_key NUMBER PRIMARY KEY, product_name VARCHAR2(500 CHAR), category VARCHAR2(80), sub_category VARCHAR2(80));
CREATE TABLE sale(row_id NUMBER PRIMARY KEY, order_id VARCHAR2(40) NOT NULL, customer_id VARCHAR2(30) NOT NULL,
segment VARCHAR2(40), day_key NUMBER NOT NULL REFERENCES calendar(day_key),
product_key NUMBER NOT NULL REFERENCES product(product_key), market_key NUMBER NOT NULL REFERENCES market(market_key),
amount4 NUMBER(18) NOT NULL CHECK(amount4>=0));
