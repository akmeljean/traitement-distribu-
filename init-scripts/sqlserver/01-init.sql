IF NOT EXISTS (SELECT * FROM sys.databases WHERE name = 'app_db')
BEGIN
    CREATE DATABASE app_db;
END
GO

USE app_db;
GO

IF NOT EXISTS (SELECT * FROM sysobjects WHERE name='orders' AND xtype='U')
BEGIN
    CREATE TABLE orders (
        order_id INT IDENTITY(1,1) PRIMARY KEY,
        user_id INT NOT NULL,
        product_name VARCHAR(150) NOT NULL,
        amount DECIMAL(10, 2) NOT NULL,
        order_date DATETIME DEFAULT GETDATE()
    );

    INSERT INTO orders (user_id, product_name, amount) VALUES
    (1, 'Laptop Dell XPS 15', 1899.99),
    (1, 'Souris Sans Fil Logitech', 49.90),
    (2, 'Écran 4K 27 pouces', 349.00),
    (3, 'Clavier Mécanique', 129.50),
    (4, 'Casque Audio Bluetooth', 199.00);
END
GO
