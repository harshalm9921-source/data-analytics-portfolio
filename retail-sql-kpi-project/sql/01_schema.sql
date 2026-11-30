-- =============================================================
-- Retail Sales, Profitability & Inventory KPI Project
-- 01_schema.sql  |  MySQL 8.0
-- Creates the database and 5 tables (star schema).
-- =============================================================

CREATE DATABASE IF NOT EXISTS retail_kpi;
USE retail_kpi;

DROP TABLE IF EXISTS inventory_daily;
DROP TABLE IF EXISTS sales;
DROP TABLE IF EXISTS dim_date;
DROP TABLE IF EXISTS products;
DROP TABLE IF EXISTS stores;

-- Store master
CREATE TABLE stores (
    store_id    VARCHAR(5)   PRIMARY KEY,
    store_name  VARCHAR(50)  NOT NULL,
    city        VARCHAR(30)  NOT NULL,
    store_size  VARCHAR(10)  NOT NULL
);

-- Product master (list price and cost per unit)
CREATE TABLE products (
    product_id    VARCHAR(5)    PRIMARY KEY,
    product_name  VARCHAR(60)   NOT NULL,
    category      VARCHAR(30)   NOT NULL,
    unit_price    DECIMAL(10,2) NOT NULL,
    unit_cost     DECIMAL(10,2) NOT NULL
);

-- Calendar table
CREATE TABLE dim_date (
    cal_date    DATE        PRIMARY KEY,
    year        INT         NOT NULL,
    month_num   INT         NOT NULL,
    month_name  VARCHAR(3)  NOT NULL,
    yr_month    VARCHAR(7)  NOT NULL,
    quarter     VARCHAR(2)  NOT NULL,
    day_name    VARCHAR(3)  NOT NULL,
    is_weekend  TINYINT     NOT NULL
);

-- One row = units of one product sold in one store on one day
CREATE TABLE sales (
    sale_id       INT           PRIMARY KEY,
    sale_date     DATE          NOT NULL,
    store_id      VARCHAR(5)    NOT NULL,
    product_id    VARCHAR(5)    NOT NULL,
    quantity      INT           NOT NULL,
    unit_price    DECIMAL(10,2) NOT NULL,
    discount_pct  DECIMAL(4,2)  NOT NULL,   -- 0.15 = 15% off
    unit_cost     DECIMAL(10,2) NOT NULL,
    FOREIGN KEY (sale_date)  REFERENCES dim_date(cal_date),
    FOREIGN KEY (store_id)   REFERENCES stores(store_id),
    FOREIGN KEY (product_id) REFERENCES products(product_id)
);

-- One row = stock movement of one product in one store on one day
CREATE TABLE inventory_daily (
    inv_date       DATE       NOT NULL,
    store_id       VARCHAR(5) NOT NULL,
    product_id     VARCHAR(5) NOT NULL,
    opening_stock  INT        NOT NULL,
    received_qty   INT        NOT NULL,
    sold_qty       INT        NOT NULL,
    closing_stock  INT        NOT NULL,
    PRIMARY KEY (inv_date, store_id, product_id),
    FOREIGN KEY (inv_date)   REFERENCES dim_date(cal_date),
    FOREIGN KEY (store_id)   REFERENCES stores(store_id),
    FOREIGN KEY (product_id) REFERENCES products(product_id)
);

CREATE INDEX idx_sales_store_product ON sales (store_id, product_id);
CREATE INDEX idx_sales_date ON sales (sale_date);
