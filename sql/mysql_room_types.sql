-- Part code: 12
-- Step 7.1: a small lookup table for the MySQL source in Power BI.
CREATE DATABASE IF NOT EXISTS airbnb;
USE airbnb;
DROP TABLE IF EXISTS room_types;
CREATE TABLE room_types (room_type VARCHAR(40) PRIMARY KEY, listings INT, median_price DECIMAL(8,2));
INSERT INTO room_types VALUES
  ('Entire home/apt', 4451, 250.67),
  ('Hotel room', 20, 231.25),
  ('Private room', 1851, 124.00),
  ('Shared room', 20, 39.00);
