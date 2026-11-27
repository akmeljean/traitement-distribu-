CREATE DATABASE IF NOT EXISTS app_db;
USE app_db;

-- 1. Table des produits MariaDB
CREATE TABLE IF NOT EXISTS mariadb_products (
    product_id INT AUTO_INCREMENT PRIMARY KEY,
    product_code VARCHAR(50) NOT NULL UNIQUE,
    product_name VARCHAR(150) NOT NULL,
    category VARCHAR(80) NOT NULL,
    price DECIMAL(10, 2) NOT NULL,
    stock_quantity INT NOT NULL DEFAULT 0,
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 2. Table des inventaires et entrepôts
CREATE TABLE IF NOT EXISTS mariadb_inventory (
    inventory_id INT AUTO_INCREMENT PRIMARY KEY,
    warehouse_code VARCHAR(20) NOT NULL,
    product_id INT NOT NULL,
    quantity_available INT NOT NULL DEFAULT 0,
    quantity_reserved INT NOT NULL DEFAULT 0,
    last_restock_date DATE,
    FOREIGN KEY (product_id) REFERENCES mariadb_products(product_id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 3. Table des fournisseurs
CREATE TABLE IF NOT EXISTS mariadb_suppliers (
    supplier_id INT AUTO_INCREMENT PRIMARY KEY,
    company_name VARCHAR(120) NOT NULL,
    contact_name VARCHAR(80),
    email VARCHAR(100),
    country VARCHAR(50) DEFAULT 'France',
    rating DECIMAL(3, 2) DEFAULT 4.5
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Données d'exemple
INSERT INTO mariadb_products (product_code, product_name, category, price, stock_quantity, is_active) VALUES
('PRD-101', 'Serveur Rack Dell PowerEdge R750', 'Infrastructure', 4599.90, 14, TRUE),
('PRD-102', 'Switch Cisco Catalyst 9200 48P', 'Réseau', 1890.50, 28, TRUE),
('PRD-103', 'Baie SAN NVMe Ceph 40TB', 'Stockage Distribué', 12450.00, 6, TRUE),
('PRD-104', 'Routeur Fortinet FortiGate 100F', 'Sécurité', 2490.00, 19, TRUE),
('PRD-105', 'Module SFP+ 10Gbps Finisar', 'Accessoires', 85.00, 250, TRUE),
('PRD-106', 'Onduleur APC Smart-UPS 3000VA', 'Alimentation', 1780.00, 12, TRUE),
('PRD-107', 'Contrôleur RAID SAS 12G MegaRAID', 'Composants', 620.00, 35, TRUE),
('PRD-108', 'Disque SSD Entreprise 3.84TB U.3', 'Stockage', 780.00, 95, TRUE);

INSERT INTO mariadb_suppliers (company_name, contact_name, email, country, rating) VALUES
('TechData Distribution SAS', 'Jean Dupont', 'contact@techdata-fr.com', 'France', 4.8),
('Arrow Electronics EMEA', 'Sophie Martin', 'sophie.m@arrow.com', 'Allemagne', 4.7),
('Ingram Micro Europe', 'Carlos Mendez', 'carlos@ingrammicro.es', 'Espagne', 4.5),
('DistriData Benelux', 'Lukas Van Dijk', 'orders@distridata.nl', 'Pays-Bas', 4.6);

INSERT INTO mariadb_inventory (warehouse_code, product_id, quantity_available, quantity_reserved, last_restock_date) VALUES
('WH-PARIS-01', 1, 8, 2, '2026-11-10'),
('WH-PARIS-01', 2, 15, 3, '2026-11-12'),
('WH-LYON-02', 3, 4, 1, '2026-11-05'),
('WH-LYON-02', 4, 10, 2, '2026-11-15'),
('WH-MARSEILLE-03', 5, 180, 20, '2026-11-20'),
('WH-PARIS-01', 6, 7, 1, '2026-11-08'),
('WH-LILLE-04', 7, 22, 4, '2026-11-18'),
('WH-PARIS-01', 8, 60, 15, '2026-11-21');
