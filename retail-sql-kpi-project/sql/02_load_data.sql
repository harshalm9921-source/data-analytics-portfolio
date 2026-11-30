-- =============================================================
-- 02_load_data.sql  |  MySQL 8.0
-- Loads the CSV files from the data/ folder.
--
-- Before running:
--   1. Start MySQL with local files allowed:
--        mysql --local-infile=1 -u root -p
--   2. Run this once if needed:  SET GLOBAL local_infile = 1;
--   3. Change the path below to where you saved the project.
--
-- MySQL Workbench users: you can also use
--   right-click table > Table Data Import Wizard > pick the CSV.
-- =============================================================

USE retail_kpi;

LOAD DATA LOCAL INFILE 'C:/projects/retail-sql-kpi-project/data/stores.csv'
INTO TABLE stores
FIELDS TERMINATED BY ',' ENCLOSED BY '"'
LINES TERMINATED BY '\n'
IGNORE 1 ROWS;

LOAD DATA LOCAL INFILE 'C:/projects/retail-sql-kpi-project/data/products.csv'
INTO TABLE products
FIELDS TERMINATED BY ',' ENCLOSED BY '"'
LINES TERMINATED BY '\n'
IGNORE 1 ROWS;

LOAD DATA LOCAL INFILE 'C:/projects/retail-sql-kpi-project/data/dim_date.csv'
INTO TABLE dim_date
FIELDS TERMINATED BY ',' ENCLOSED BY '"'
LINES TERMINATED BY '\n'
IGNORE 1 ROWS;

LOAD DATA LOCAL INFILE 'C:/projects/retail-sql-kpi-project/data/sales.csv'
INTO TABLE sales
FIELDS TERMINATED BY ',' ENCLOSED BY '"'
LINES TERMINATED BY '\n'
IGNORE 1 ROWS;

LOAD DATA LOCAL INFILE 'C:/projects/retail-sql-kpi-project/data/inventory_daily.csv'
INTO TABLE inventory_daily
FIELDS TERMINATED BY ',' ENCLOSED BY '"'
LINES TERMINATED BY '\n'
IGNORE 1 ROWS;

-- Quick check: row counts
SELECT 'stores' AS table_name, COUNT(*) AS row_count FROM stores
UNION ALL SELECT 'products', COUNT(*) FROM products
UNION ALL SELECT 'dim_date', COUNT(*) FROM dim_date
UNION ALL SELECT 'sales', COUNT(*) FROM sales
UNION ALL SELECT 'inventory_daily', COUNT(*) FROM inventory_daily;
