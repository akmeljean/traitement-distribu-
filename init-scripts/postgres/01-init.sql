CREATE TABLE IF NOT EXISTS users (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(150) UNIQUE NOT NULL,
    password VARCHAR(255) NOT NULL,
    country VARCHAR(50) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

INSERT INTO users (name, email, password, country) VALUES
('Alice Martin', 'alice.martin@example.com', 'password123', 'France'),
('Bob Dupont', 'bob.dupont@example.com', 'password123', 'Belgique'),
('Charlie Smith', 'charlie.smith@example.com', 'password123', 'Canada'),
('Diana Rossi', 'diana.rossi@example.com', 'password123', 'Italie')
ON CONFLICT (email) DO NOTHING;
