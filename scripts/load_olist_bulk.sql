USE app_db;
GO

-- 1. olist_customers
IF OBJECT_ID('dbo.olist_customers', 'U') IS NOT NULL DROP TABLE dbo.olist_customers;
CREATE TABLE dbo.olist_customers (
    customer_id VARCHAR(50),
    customer_unique_id VARCHAR(50),
    customer_zip_code_prefix INT,
    customer_city NVARCHAR(100),
    customer_state NVARCHAR(10)
);

BULK INSERT dbo.olist_customers
FROM '/tmp/olist/olist_customers_dataset.csv'
WITH (FORMAT = 'CSV', FIRSTROW = 2, TABLOCK);
GO

-- 2. olist_orders
IF OBJECT_ID('dbo.olist_orders', 'U') IS NOT NULL DROP TABLE dbo.olist_orders;
CREATE TABLE dbo.olist_orders (
    order_id VARCHAR(50),
    customer_id VARCHAR(50),
    order_status VARCHAR(50),
    order_purchase_timestamp VARCHAR(50),
    order_approved_at VARCHAR(50),
    order_delivered_carrier_date VARCHAR(50),
    order_delivered_customer_date VARCHAR(50),
    order_estimated_delivery_date VARCHAR(50)
);

BULK INSERT dbo.olist_orders
FROM '/tmp/olist/olist_orders_dataset.csv'
WITH (FORMAT = 'CSV', FIRSTROW = 2, TABLOCK);
GO

-- 3. olist_order_items
IF OBJECT_ID('dbo.olist_order_items', 'U') IS NOT NULL DROP TABLE dbo.olist_order_items;
CREATE TABLE dbo.olist_order_items (
    order_id VARCHAR(50),
    order_item_id INT,
    product_id VARCHAR(50),
    seller_id VARCHAR(50),
    shipping_limit_date VARCHAR(50),
    price FLOAT,
    freight_value FLOAT
);

BULK INSERT dbo.olist_order_items
FROM '/tmp/olist/olist_order_items_dataset.csv'
WITH (FORMAT = 'CSV', FIRSTROW = 2, TABLOCK);
GO

-- 4. olist_order_payments
IF OBJECT_ID('dbo.olist_order_payments', 'U') IS NOT NULL DROP TABLE dbo.olist_order_payments;
CREATE TABLE dbo.olist_order_payments (
    order_id VARCHAR(50),
    payment_sequential INT,
    payment_type VARCHAR(50),
    payment_installments INT,
    payment_value FLOAT
);

BULK INSERT dbo.olist_order_payments
FROM '/tmp/olist/olist_order_payments_dataset.csv'
WITH (FORMAT = 'CSV', FIRSTROW = 2, TABLOCK);
GO

-- 5. olist_order_reviews
IF OBJECT_ID('dbo.olist_order_reviews', 'U') IS NOT NULL DROP TABLE dbo.olist_order_reviews;
CREATE TABLE dbo.olist_order_reviews (
    review_id VARCHAR(50),
    order_id VARCHAR(50),
    review_score INT,
    review_comment_title NVARCHAR(MAX),
    review_comment_message NVARCHAR(MAX),
    review_creation_date VARCHAR(50),
    review_answer_timestamp VARCHAR(50)
);

BULK INSERT dbo.olist_order_reviews
FROM '/tmp/olist/olist_order_reviews_dataset.csv'
WITH (FORMAT = 'CSV', FIRSTROW = 2, TABLOCK);
GO

-- 6. olist_products
IF OBJECT_ID('dbo.olist_products', 'U') IS NOT NULL DROP TABLE dbo.olist_products;
CREATE TABLE dbo.olist_products (
    product_id VARCHAR(50),
    product_category_name NVARCHAR(100),
    product_name_lenght INT,
    product_description_lenght INT,
    product_photos_qty INT,
    product_weight_g INT,
    product_length_cm INT,
    product_height_cm INT,
    product_width_cm INT
);

BULK INSERT dbo.olist_products
FROM '/tmp/olist/olist_products_dataset.csv'
WITH (FORMAT = 'CSV', FIRSTROW = 2, TABLOCK);
GO

-- 7. olist_sellers
IF OBJECT_ID('dbo.olist_sellers', 'U') IS NOT NULL DROP TABLE dbo.olist_sellers;
CREATE TABLE dbo.olist_sellers (
    seller_id VARCHAR(50),
    seller_zip_code_prefix INT,
    seller_city NVARCHAR(100),
    seller_state NVARCHAR(10)
);

BULK INSERT dbo.olist_sellers
FROM '/tmp/olist/olist_sellers_dataset.csv'
WITH (FORMAT = 'CSV', FIRSTROW = 2, TABLOCK);
GO

-- 8. olist_geolocation
IF OBJECT_ID('dbo.olist_geolocation', 'U') IS NOT NULL DROP TABLE dbo.olist_geolocation;
CREATE TABLE dbo.olist_geolocation (
    geolocation_zip_code_prefix INT,
    geolocation_lat FLOAT,
    geolocation_lng FLOAT,
    geolocation_city NVARCHAR(100),
    geolocation_state NVARCHAR(10)
);

BULK INSERT dbo.olist_geolocation
FROM '/tmp/olist/olist_geolocation_dataset.csv'
WITH (FORMAT = 'CSV', FIRSTROW = 2, TABLOCK);
GO

-- 9. product_category_name_translation
IF OBJECT_ID('dbo.product_category_name_translation', 'U') IS NOT NULL DROP TABLE dbo.product_category_name_translation;
CREATE TABLE dbo.product_category_name_translation (
    product_category_name NVARCHAR(100),
    product_category_name_english NVARCHAR(100)
);

BULK INSERT dbo.product_category_name_translation
FROM '/tmp/olist/product_category_name_translation.csv'
WITH (FORMAT = 'CSV', FIRSTROW = 2, TABLOCK);
GO

-- Summary
SELECT t.name AS TableName, SUM(p.rows) AS RowCounts
FROM sys.tables t
JOIN sys.partitions p ON t.object_id = p.object_id
WHERE (t.name LIKE 'olist_%' OR t.name = 'product_category_name_translation')
  AND p.index_id IN (0,1)
GROUP BY t.name
ORDER BY t.name;
GO
