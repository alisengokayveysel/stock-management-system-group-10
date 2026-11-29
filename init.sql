DROP TABLE IF EXISTS stock_movements CASCADE;
DROP TABLE IF EXISTS products CASCADE;
DROP TABLE IF EXISTS suppliers CASCADE;
DROP TABLE IF EXISTS categories CASCADE;
DROP TABLE IF EXISTS users CASCADE;

CREATE TABLE users (
    user_id SERIAL PRIMARY KEY,
    username VARCHAR(50) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    role VARCHAR(20) NOT NULL CHECK (role IN ('admin', 'staff')),
    full_name VARCHAR(100) NOT NULL
);

CREATE TABLE categories (
    category_id SERIAL PRIMARY KEY,
    category_name VARCHAR(80) NOT NULL UNIQUE,
    description VARCHAR(255)
);

CREATE TABLE suppliers (
    supplier_id SERIAL PRIMARY KEY,
    company_name VARCHAR(120) NOT NULL UNIQUE,
    phone VARCHAR(30) NOT NULL,
    email VARCHAR(120) NOT NULL
);

CREATE TABLE products (
    product_id SERIAL PRIMARY KEY,
    sku VARCHAR(40) NOT NULL UNIQUE,
    product_name VARCHAR(120) NOT NULL,
    category_id INTEGER NOT NULL,
    supplier_id INTEGER NOT NULL,
    stock_quantity INTEGER NOT NULL DEFAULT 0 CHECK (stock_quantity >= 0),
    unit_price NUMERIC(10, 2) NOT NULL CHECK (unit_price > 0),
    CONSTRAINT fk_products_category FOREIGN KEY (category_id) REFERENCES categories(category_id) ON DELETE RESTRICT,
    CONSTRAINT fk_products_supplier FOREIGN KEY (supplier_id) REFERENCES suppliers(supplier_id) ON DELETE RESTRICT
);

CREATE TABLE stock_movements (
    movement_id SERIAL PRIMARY KEY,
    product_id INTEGER NOT NULL,
    user_id INTEGER NOT NULL,
    movement_type VARCHAR(10) NOT NULL CHECK (movement_type IN ('IN', 'OUT')),
    quantity INTEGER NOT NULL CHECK (quantity > 0),
    movement_date TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_movements_product FOREIGN KEY (product_id) REFERENCES products(product_id) ON DELETE CASCADE,
    CONSTRAINT fk_movements_user FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE RESTRICT
);

INSERT INTO users (username, password_hash, role, full_name) VALUES
('batuhankiyak', 'pbkdf2:sha256:600000$0b398229bb2f4c84$c1756f5d5e03a3dc0166a353166700c39fe5595605161f612789a8d8d0be6e43', 'admin', 'Batuhan Kiyak'),
('incigunes', 'pbkdf2:sha256:600000$385fd5fd39f9a713$593b6f174568d01a815e5f7c27c1ab8c3d79e3c4c48a3b4cb4653f8a57ab974d', 'staff', 'Inci Gunes'),
('alikeremonat', 'pbkdf2:sha256:600000$385fd5fd39f9a713$593b6f174568d01a815e5f7c27c1ab8c3d79e3c4c48a3b4cb4653f8a57ab974d', 'staff', 'Alikerem Onat Oguz'),
('gokayalisen', 'pbkdf2:sha256:600000$385fd5fd39f9a713$593b6f174568d01a815e5f7c27c1ab8c3d79e3c4c48a3b4cb4653f8a57ab974d', 'staff', 'Gokay Alisen');

INSERT INTO categories (category_name, description) VALUES
('Electronics', 'Electronic devices and cables'),
('Office Supplies', 'Paper, pens and desk items'),
('Packaging', 'Boxes and packing tapes');

INSERT INTO suppliers (company_name, phone, email) VALUES
('Anatolia Tech', '03125000101', 'info@anatoliatech.com'),
('Capital Office', '03125000102', 'sales@capitaloffice.com'),
('Prime Pack', '03125000103', 'contact@primepack.com');

INSERT INTO products (sku, product_name, category_id, supplier_id, stock_quantity, unit_price) VALUES
('SKU-101', 'Wireless Mouse', 1, 1, 40, 450.00),
('SKU-102', 'A4 Copy Paper', 2, 2, 100, 180.00),
('SKU-103', 'Cardboard Box', 3, 3, 25, 35.00);

INSERT INTO stock_movements (product_id, user_id, movement_type, quantity, movement_date) VALUES
(1, 1, 'IN', 45, '2026-11-25 10:00:00'),
(1, 2, 'OUT', 5, '2026-11-26 14:15:00'),
(2, 1, 'IN', 100, '2026-11-27 09:30:00');