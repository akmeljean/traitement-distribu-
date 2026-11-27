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
