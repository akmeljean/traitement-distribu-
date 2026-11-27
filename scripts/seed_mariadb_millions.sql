USE app_db;

CREATE TABLE IF NOT EXISTS mariadb_sales_events (
    event_id BIGINT AUTO_INCREMENT PRIMARY KEY,
    order_ref VARCHAR(32) NOT NULL,
    product_id INT NOT NULL,
    warehouse_code VARCHAR(20) NOT NULL,
    region VARCHAR(30) NOT NULL,
    channel VARCHAR(20) NOT NULL,
    payment_method VARCHAR(25) NOT NULL,
    status VARCHAR(20) NOT NULL,
    quantity INT NOT NULL,
    unit_price DECIMAL(10, 2) NOT NULL,
    total_amount DECIMAL(12, 2) NOT NULL,
    event_date DATETIME NOT NULL,
    INDEX idx_event_date (event_date),
    INDEX idx_status (status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

SET SESSION unique_checks = 0;
SET SESSION foreign_key_checks = 0;

-- Batch 1 (500 000 lignes)
INSERT INTO mariadb_sales_events (order_ref, product_id, warehouse_code, region, channel, payment_method, status, quantity, unit_price, total_amount, event_date)
SELECT
    CONCAT('ORD-', LPAD(seq, 8, '0')),
    1 + (seq % 8),
    ELT(1 + (seq % 5), 'WH-PARIS-01', 'WH-LYON-02', 'WH-MARSEILLE-03', 'WH-LILLE-04', 'WH-BORDEAUX-05'),
    ELT(1 + (seq % 6), 'Île-de-France', 'Auvergne-Rhône-Alpes', 'PACA', 'Hauts-de-France', 'Nouvelle-Aquitaine', 'Occitanie'),
    ELT(1 + (seq % 5), 'WEB', 'MOBILE', 'B2B', 'MARKETPLACE', 'DIRECT'),
    ELT(1 + (seq % 5), 'CARD', 'BANK_TRANSFER', 'SEPA', 'PAYPAL', 'INVOICE_30D'),
    ELT(1 + (seq % 5), 'COMPLETED', 'SHIPPED', 'PROCESSING', 'CANCELLED', 'REFUNDED'),
    1 + (seq % 12),
    ROUND(45 + (seq % 950) * 1.37, 2),
    ROUND((1 + (seq % 12)) * (45 + (seq % 950) * 1.37), 2),
    DATE_SUB('2026-11-25 23:59:59', INTERVAL (seq % 31536000) SECOND)
FROM seq_1_to_500000;

-- Batch 2 (500 000 lignes)
INSERT INTO mariadb_sales_events (order_ref, product_id, warehouse_code, region, channel, payment_method, status, quantity, unit_price, total_amount, event_date)
SELECT
    CONCAT('ORD-', LPAD(500000 + seq, 8, '0')),
    1 + ((seq + 3) % 8),
    ELT(1 + ((seq + 1) % 5), 'WH-PARIS-01', 'WH-LYON-02', 'WH-MARSEILLE-03', 'WH-LILLE-04', 'WH-BORDEAUX-05'),
    ELT(1 + ((seq + 2) % 6), 'Île-de-France', 'Auvergne-Rhône-Alpes', 'PACA', 'Hauts-de-France', 'Nouvelle-Aquitaine', 'Occitanie'),
    ELT(1 + ((seq + 3) % 5), 'WEB', 'MOBILE', 'B2B', 'MARKETPLACE', 'DIRECT'),
    ELT(1 + ((seq + 4) % 5), 'CARD', 'BANK_TRANSFER', 'SEPA', 'PAYPAL', 'INVOICE_30D'),
    ELT(1 + ((seq + 1) % 5), 'COMPLETED', 'SHIPPED', 'PROCESSING', 'CANCELLED', 'REFUNDED'),
    1 + ((seq + 5) % 12),
    ROUND(50 + ((seq * 7) % 1200) * 1.15, 2),
    ROUND((1 + ((seq + 5) % 12)) * (50 + ((seq * 7) % 1200) * 1.15), 2),
    DATE_SUB('2026-11-25 23:59:59', INTERVAL ((seq * 13) % 31536000) SECOND)
FROM seq_1_to_500000;

-- Batch 3 (500 000 lignes)
INSERT INTO mariadb_sales_events (order_ref, product_id, warehouse_code, region, channel, payment_method, status, quantity, unit_price, total_amount, event_date)
SELECT
    CONCAT('ORD-', LPAD(1000000 + seq, 8, '0')),
    1 + ((seq + 5) % 8),
    ELT(1 + ((seq + 2) % 5), 'WH-PARIS-01', 'WH-LYON-02', 'WH-MARSEILLE-03', 'WH-LILLE-04', 'WH-BORDEAUX-05'),
    ELT(1 + ((seq + 4) % 6), 'Île-de-France', 'Auvergne-Rhône-Alpes', 'PACA', 'Hauts-de-France', 'Nouvelle-Aquitaine', 'Occitanie'),
    ELT(1 + ((seq + 1) % 5), 'WEB', 'MOBILE', 'B2B', 'MARKETPLACE', 'DIRECT'),
    ELT(1 + ((seq + 2) % 5), 'CARD', 'BANK_TRANSFER', 'SEPA', 'PAYPAL', 'INVOICE_30D'),
    ELT(1 + ((seq + 3) % 5), 'COMPLETED', 'SHIPPED', 'PROCESSING', 'CANCELLED', 'REFUNDED'),
    1 + ((seq + 2) % 10),
    ROUND(80 + ((seq * 11) % 1500) * 0.95, 2),
    ROUND((1 + ((seq + 2) % 10)) * (80 + ((seq * 11) % 1500) * 0.95), 2),
    DATE_SUB('2026-11-25 23:59:59', INTERVAL ((seq * 17) % 31536000) SECOND)
FROM seq_1_to_500000;

-- Batch 4 (500 000 lignes)
INSERT INTO mariadb_sales_events (order_ref, product_id, warehouse_code, region, channel, payment_method, status, quantity, unit_price, total_amount, event_date)
SELECT
    CONCAT('ORD-', LPAD(1500000 + seq, 8, '0')),
    1 + ((seq + 2) % 8),
    ELT(1 + ((seq + 3) % 5), 'WH-PARIS-01', 'WH-LYON-02', 'WH-MARSEILLE-03', 'WH-LILLE-04', 'WH-BORDEAUX-05'),
    ELT(1 + ((seq + 5) % 6), 'Île-de-France', 'Auvergne-Rhône-Alpes', 'PACA', 'Hauts-de-France', 'Nouvelle-Aquitaine', 'Occitanie'),
    ELT(1 + ((seq + 4) % 5), 'WEB', 'MOBILE', 'B2B', 'MARKETPLACE', 'DIRECT'),
    ELT(1 + ((seq + 1) % 5), 'CARD', 'BANK_TRANSFER', 'SEPA', 'PAYPAL', 'INVOICE_30D'),
    ELT(1 + ((seq + 2) % 5), 'COMPLETED', 'SHIPPED', 'PROCESSING', 'CANCELLED', 'REFUNDED'),
    1 + ((seq + 4) % 8),
    ROUND(120 + ((seq * 3) % 800) * 1.45, 2),
    ROUND((1 + ((seq + 4) % 8)) * (120 + ((seq * 3) % 800) * 1.45), 2),
    DATE_SUB('2026-11-25 23:59:59', INTERVAL ((seq * 23) % 31536000) SECOND)
FROM seq_1_to_500000;

-- Batch 5 (500 000 lignes)
INSERT INTO mariadb_sales_events (order_ref, product_id, warehouse_code, region, channel, payment_method, status, quantity, unit_price, total_amount, event_date)
SELECT
    CONCAT('ORD-', LPAD(2000000 + seq, 8, '0')),
    1 + ((seq + 7) % 8),
    ELT(1 + ((seq + 4) % 5), 'WH-PARIS-01', 'WH-LYON-02', 'WH-MARSEILLE-03', 'WH-LILLE-04', 'WH-BORDEAUX-05'),
    ELT(1 + ((seq + 1) % 6), 'Île-de-France', 'Auvergne-Rhône-Alpes', 'PACA', 'Hauts-de-France', 'Nouvelle-Aquitaine', 'Occitanie'),
    ELT(1 + ((seq + 2) % 5), 'WEB', 'MOBILE', 'B2B', 'MARKETPLACE', 'DIRECT'),
    ELT(1 + ((seq + 3) % 5), 'CARD', 'BANK_TRANSFER', 'SEPA', 'PAYPAL', 'INVOICE_30D'),
    ELT(1 + ((seq + 4) % 5), 'COMPLETED', 'SHIPPED', 'PROCESSING', 'CANCELLED', 'REFUNDED'),
    1 + ((seq + 1) % 15),
    ROUND(25 + ((seq * 19) % 600) * 1.75, 2),
    ROUND((1 + ((seq + 1) % 15)) * (25 + ((seq * 19) % 600) * 1.75), 2),
    DATE_SUB('2026-11-25 23:59:59', INTERVAL ((seq * 29) % 31536000) SECOND)
FROM seq_1_to_500000;

SET SESSION unique_checks = 1;
SET SESSION foreign_key_checks = 1;

ANALYZE TABLE mariadb_sales_events;
SELECT COUNT(*) AS total_rows FROM mariadb_sales_events;
