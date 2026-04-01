-- Basic SaaS schema
CREATE TABLE users(id SERIAL PRIMARY KEY, email TEXT, password TEXT, plan TEXT);
CREATE TABLE products(id SERIAL PRIMARY KEY, name TEXT, price INT, stock INT, category TEXT);
CREATE TABLE orders(id SERIAL PRIMARY KEY, user_id INT, total INT, created_at TIMESTAMP DEFAULT NOW());
CREATE TABLE order_items(id SERIAL PRIMARY KEY, order_id INT, product_id INT, qty INT);
CREATE TABLE tasks(id SERIAL PRIMARY KEY, title TEXT, desc TEXT, priority TEXT, status TEXT, due DATE, assigned TEXT, created_at TIMESTAMP DEFAULT NOW());
CREATE TABLE coupons(id SERIAL PRIMARY KEY, code TEXT, type TEXT, value INT);
CREATE TABLE reviews(id SERIAL PRIMARY KEY, content TEXT, flagged BOOLEAN);
