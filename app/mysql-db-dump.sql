CREATE TABLE IF NOT EXISTS customers (
  id VARCHAR(36) PRIMARY KEY,
  username VARCHAR(128) UNIQUE NOT NULL,
  wallet_balance DECIMAL(12,2) NOT NULL,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS products (
  id VARCHAR(36) PRIMARY KEY,
  name VARCHAR(255) NOT NULL,
  description VARCHAR(1024),
  base_price DECIMAL(12,2) NOT NULL,
  initial_stock INT NOT NULL,
  stock INT NOT NULL,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS orders (
  id VARCHAR(36) PRIMARY KEY,
  customer_id VARCHAR(36) NOT NULL,
  product_id VARCHAR(36) NOT NULL,
  status ENUM('PENDING','COMPLETED','FAILED','CANCELLED') NOT NULL,
  charged_amount DECIMAL(12,2),
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  FOREIGN KEY (customer_id) REFERENCES customers(id),
  FOREIGN KEY (product_id) REFERENCES products(id)
);

CREATE TABLE IF NOT EXISTS idempotency_keys (
  id VARCHAR(36) PRIMARY KEY,
  `key` VARCHAR(128) NOT NULL,
  endpoint VARCHAR(64) NOT NULL,
  request_hash VARCHAR(64) NOT NULL,
  order_id VARCHAR(36),
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  UNIQUE KEY uq_idempo (`key`, endpoint)
);

-- Seed products
INSERT IGNORE INTO products (id, name, description, base_price, initial_stock, stock)
VALUES
('11111111-1111-1111-1111-111111111111','Limited Edition Sneaker','A very rare sneaker.',1500.00,100,100),
('22222222-2222-2222-2222-222222222222','Pro Headphones','Studio quality.',900.00,1000,1000),
('33333333-3333-3333-3333-333333333333','Gaming Keyboard','RGB mechanical keyboard.',120.00,5000,5000),
('1','test1','test1',5.00,1,1),
('2','test2','test2',5.00,10000,10000);

-- Seed customers
INSERT IGNORE INTO customers (id, username, wallet_balance) VALUES
('1','test1',999999999.00),
('2','test2',999999999.00);