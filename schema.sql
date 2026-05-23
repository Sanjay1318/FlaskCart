-- ============================================================
--  Ecom.in — Full MySQL Schema
--  Run:  mysql -u root -p < schema.sql
-- ============================================================

DROP DATABASE IF EXISTS ecom2_db;
CREATE DATABASE ecom2_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE ecom2_db;

-- SELECT * FROM orders;
-- DELETE FROM orders WHERE username = 'sample';

-- ── ADMINS ──────────────────────────────────────────────────
CREATE TABLE admins (
    id         INT AUTO_INCREMENT PRIMARY KEY,
    username   VARCHAR(100) NOT NULL UNIQUE,
    password   VARCHAR(255) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
INSERT INTO admins (username, password) VALUES ('admin', 'admin123');

-- ── USERS ────────────────────────────────────────────────────
CREATE TABLE users (
    id           INT AUTO_INCREMENT PRIMARY KEY,
    username     VARCHAR(100) NOT NULL UNIQUE,
    password     VARCHAR(255) NOT NULL,
    profile_name VARCHAR(150) NOT NULL,
    email        VARCHAR(200) NOT NULL UNIQUE,
    created_at   TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ── PRODUCTS ─────────────────────────────────────────────────
-- product_id is auto-generated as PRD-YYYYMMDD-XXXXX (unique)
CREATE TABLE products (
    id           INT AUTO_INCREMENT PRIMARY KEY,
    product_id   VARCHAR(30)   NOT NULL UNIQUE,
    product_name VARCHAR(200)  NOT NULL,
    price        DECIMAL(10,2) NOT NULL CHECK (price >= 0),
    original_price DECIMAL(10,2) DEFAULT NULL,   -- for discount display
    category     VARCHAR(100)  NOT NULL,
    brand        VARCHAR(100)  DEFAULT NULL,
    description  TEXT,
    stock        INT NOT NULL DEFAULT 0 CHECK (stock >= 0),
    rating       DECIMAL(2,1)  DEFAULT 4.0,
    created_at   TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at   TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

-- Seed products (product_id manually set for seed data only)
INSERT INTO products (product_id, product_name, price, original_price, category, brand, description, stock, rating) VALUES
('PRD-20260101-00001','Samsung Galaxy S26 Ultra',      130999, 149999,'Mobiles',        'Samsung', 'Latest Samsung flagship with Snapdragon 8 Elite, 200MP camera, and 5000mAh battery. AI-powered photography and Galaxy AI features.', 15, 4.8),
('PRD-20260101-00002','Sony Bravia 4K OLED TV',        140590, 169990,'TVs',            'Sony',    'Stunning 65-inch 4K OLED display with Dolby Atmos, Google TV, and BRAVIA XR cognitive processor for lifelike picture quality.', 8,  4.7),
('PRD-20260101-00003','Fossil Gen 6 Watch',              9422,  12999,'Mens Watches',   'Fossil',  'Classic analog-digital hybrid smartwatch with leather strap, heart rate monitor, and 14-day battery life.', 30, 4.3),
('PRD-20260101-00004','iPhone 17 Pro Max',             152000, 169900,'Mobiles',        'Apple',   'Apple A19 Pro chip, 48MP ProRes camera system, titanium design with Action Button. The most powerful iPhone ever made.', 20, 4.9),
('PRD-20260101-00005','Samsung 653L French Door Fridge', 73999, 89999,'Refrigerators', 'Samsung', 'Smart French-door refrigerator with Twin Cooling Plus, 5-in-1 convertible, Family Hub display and AI Energy Mode.', 10, 4.5),
('PRD-20260101-00006','OnePlus Nord Buds 2r',            7349,   9999,'Accessories',   'OnePlus', 'True wireless earbuds with 25dB ANC, 10mm bass drivers, 36-hour total playback and IP55 rating.', 50, 4.2),
('PRD-20260101-00007','iQOO Z9S Pro 5G',               27490,  32999,'Mobiles',        'iQOO',   '6.77-inch 144Hz AMOLED, Dimensity 7300, 50MP OIS camera, 5500mAh with 80W flash charge.', 25, 4.4),
('PRD-20260101-00008','Lenovo IdeaPad Slim 5',          60900,  74990,'Laptops',        'Lenovo', 'Intel Core Ultra 5, 16GB RAM, 512GB SSD, 14-inch 2.8K OLED display, 72Wh battery, 1.46kg ultra-slim design.', 12, 4.4),
('PRD-20260101-00009','LG C3 OLED Smart TV',            45990,  59990,'TVs',            'LG',     '55-inch evo OLED panel, α9 AI Processor 4K Gen6, Dolby Vision IQ, 120Hz for gaming with G-Sync support.', 9,  4.6),
('PRD-20260101-00010','KENT Grand Star RO Purifier',    12498,  15999,'Home Appliances','KENT',   'RO+UV+UF+TDS Control, 8L storage, 20 LPH purification, saves up to 50% water with Zero Water Wastage Technology.', 18, 4.3),
('PRD-20260101-00011','Biggie Bean Bag XXXL',            1989,   2999,'Home Appliances','Biggie', 'Extra-large XXXL bean bag with denim cover, high-density beans, double stitching, washable cover.', 40, 4.0),
('PRD-20260101-00012','Daikin 1.5T 5-Star Inverter AC', 36990,  44990,'AC',            'Daikin', '5-star BEE rating, PM 2.5 filter, Coanda Airflow, auto-restart, R-32 refrigerant for eco-friendly operation.', 7,  4.7),
('PRD-20260101-00013','Apple MacBook Pro M5',          197980, 229900,'Laptops',        'Apple',  'M5 chip with 14-core CPU, 20-core GPU, 24GB unified memory, 16-inch Liquid Retina XDR display, 22-hour battery.', 6,  4.9),
('PRD-20260101-00014','Panasonic 1.5T 5-Star AC',       45689,  54990,'AC',            'Panasonic','Nanoe-X air purification, 7-in-1 convertible, PM 0.1 filter, Wi-Fi enabled with voice control support.', 11, 4.5),
('PRD-20260101-00015','HORIZEN Sapphire Steel Watch',    3000,   4999,'Mens Watches',  'HORIZEN','Minimalist stainless steel case with sapphire-coated glass, Japanese quartz movement, 5ATM water resistance.', 35, 4.1),
('PRD-20260101-00016','Amazon Echo Show 10',             3290,   4499,'Speakers',      'Amazon', '10-inch HD display, 360-degree motion, built-in Zigbee hub, 3-inch woofer for room-filling sound with Alexa.', 22, 4.2),
('PRD-20260101-00017','American Tourister Linex 68cm',   2750,   3999,'Bags',          'American Tourister','Polycarbonate hardside trolley, TSA combo lock, 4 dual spinner wheels, expander zip, 10-year warranty.', 17, 4.3),
('PRD-20260101-00018','Clarks Mens Oxford Shoes',        3299,   4999,'Shoes',         'Clarks', 'Genuine leather Oxford brogues with Cushion Plus technology, rubber sole, available in multiple widths.', 28, 4.4),
('PRD-20260101-00019','Lenovo Tab P12 Pro',             38799,  44990,'Tablets',       'Lenovo', '12.6-inch AMOLED 2K display, Snapdragon 870, 8GB RAM, 256GB, quad JBL speakers, 10200mAh, stylus included.', 14, 4.5);

-- ── PRODUCT IMAGES ───────────────────────────────────────────
CREATE TABLE product_images (
    id         INT AUTO_INCREMENT PRIMARY KEY,
    product_id VARCHAR(30)  NOT NULL,
    img_url    VARCHAR(500) NOT NULL,
    is_primary TINYINT(1)   NOT NULL DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (product_id) REFERENCES products(product_id) ON DELETE CASCADE
);

-- ── CART ─────────────────────────────────────────────────────
CREATE TABLE cart (
    id         INT AUTO_INCREMENT PRIMARY KEY,
    username   VARCHAR(100) NOT NULL,
    product_id VARCHAR(30)  NOT NULL,
    quantity   INT NOT NULL DEFAULT 1,
    added_at   TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE KEY uq_cart (username, product_id),
    FOREIGN KEY (username)   REFERENCES users(username)      ON DELETE CASCADE,
    FOREIGN KEY (product_id) REFERENCES products(product_id) ON DELETE CASCADE
);

-- ── ORDERS ───────────────────────────────────────────────────
CREATE TABLE orders (
    id           INT AUTO_INCREMENT PRIMARY KEY,
    order_id     VARCHAR(30)   NOT NULL UNIQUE,
    username     VARCHAR(100)  NOT NULL,
    total        DECIMAL(10,2) NOT NULL,
    status       ENUM('pending','confirmed','shipped','delivered','cancelled') DEFAULT 'pending',
    created_at   TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (username) REFERENCES users(username) ON DELETE CASCADE
);

CREATE TABLE order_items (
    id         INT AUTO_INCREMENT PRIMARY KEY,
    order_id   VARCHAR(30)   NOT NULL,
    product_id VARCHAR(30)   NOT NULL,
    quantity   INT           NOT NULL,
    price      DECIMAL(10,2) NOT NULL,
    FOREIGN KEY (order_id)   REFERENCES orders(order_id)     ON DELETE CASCADE,
    FOREIGN KEY (product_id) REFERENCES products(product_id) ON DELETE CASCADE
);
