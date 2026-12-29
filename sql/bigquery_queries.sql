-- Part code: 12
-- BigQuery SQL for Part 3.
-- Run it with: python src/run_bigquery_sql.py   (results: docs/bigquery_query_output.txt). The taxi queries cover the topics named in the
-- brief (basics, location and fare, windows and anomalies). The lab manual's own queries 1-10
-- were not available, so compare them with the manual and use its wording where they differ.
DECLARE month_start DATE DEFAULT DATE '2018-03-01';   -- change to the month your instructor gives you

-- 1. Trips, distance and money in the month
SELECT COUNT(*) AS trips, ROUND(AVG(trip_distance), 2) AS mean_miles, ROUND(SUM(total_amount), 2) AS total_paid
FROM `bigquery-public-data.new_york_taxi_trips.tlc_yellow_trips_2018`
WHERE DATE(pickup_datetime) >= month_start AND DATE(pickup_datetime) < DATE_ADD(month_start, INTERVAL 1 MONTH);

-- 2. Trips per day
SELECT DATE(pickup_datetime) AS day, COUNT(*) AS trips
FROM `bigquery-public-data.new_york_taxi_trips.tlc_yellow_trips_2018`
WHERE DATE(pickup_datetime) >= month_start AND DATE(pickup_datetime) < DATE_ADD(month_start, INTERVAL 1 MONTH)
GROUP BY day ORDER BY day;

-- 3. Trips per hour of the day
SELECT EXTRACT(HOUR FROM pickup_datetime) AS hour, COUNT(*) AS trips
FROM `bigquery-public-data.new_york_taxi_trips.tlc_yellow_trips_2018`
WHERE DATE(pickup_datetime) >= month_start AND DATE(pickup_datetime) < DATE_ADD(month_start, INTERVAL 1 MONTH)
GROUP BY hour ORDER BY hour;

-- 4. Payment types
SELECT payment_type, COUNT(*) AS trips, ROUND(AVG(tip_amount), 2) AS mean_tip
FROM `bigquery-public-data.new_york_taxi_trips.tlc_yellow_trips_2018`
WHERE DATE(pickup_datetime) >= month_start AND DATE(pickup_datetime) < DATE_ADD(month_start, INTERVAL 1 MONTH)
GROUP BY payment_type ORDER BY trips DESC;

-- 5. Busiest pickup zones
SELECT z.zone_name, z.borough, COUNT(*) AS trips
FROM `bigquery-public-data.new_york_taxi_trips.tlc_yellow_trips_2018` t
JOIN `bigquery-public-data.new_york_taxi_trips.taxi_zone_geom` z ON t.pickup_location_id = z.zone_id
WHERE DATE(pickup_datetime) >= month_start AND DATE(pickup_datetime) < DATE_ADD(month_start, INTERVAL 1 MONTH)
GROUP BY 1, 2 ORDER BY trips DESC LIMIT 10;

-- 6. Fare per mile by borough
SELECT z.borough, COUNT(*) AS trips, ROUND(SUM(fare_amount) / SUM(trip_distance), 2) AS fare_per_mile
FROM `bigquery-public-data.new_york_taxi_trips.tlc_yellow_trips_2018` t
JOIN `bigquery-public-data.new_york_taxi_trips.taxi_zone_geom` z ON t.pickup_location_id = z.zone_id
WHERE DATE(pickup_datetime) >= month_start AND DATE(pickup_datetime) < DATE_ADD(month_start, INTERVAL 1 MONTH) AND trip_distance > 0 AND fare_amount > 0
GROUP BY z.borough ORDER BY fare_per_mile DESC;

-- 7. Dearest routes with at least 500 trips
SELECT pickup_location_id, dropoff_location_id, COUNT(*) AS trips, ROUND(AVG(fare_amount), 2) AS mean_fare
FROM `bigquery-public-data.new_york_taxi_trips.tlc_yellow_trips_2018`
WHERE DATE(pickup_datetime) >= month_start AND DATE(pickup_datetime) < DATE_ADD(month_start, INTERVAL 1 MONTH)
GROUP BY 1, 2 HAVING trips >= 500 ORDER BY mean_fare DESC LIMIT 10;

-- 8. Three busiest zones of each day (window function)
SELECT DATE(pickup_datetime) AS day, pickup_location_id, COUNT(*) AS trips
FROM `bigquery-public-data.new_york_taxi_trips.tlc_yellow_trips_2018`
WHERE DATE(pickup_datetime) >= month_start AND DATE(pickup_datetime) < DATE_ADD(month_start, INTERVAL 1 MONTH)
GROUP BY day, pickup_location_id
QUALIFY RANK() OVER (PARTITION BY day ORDER BY COUNT(*) DESC) <= 3 ORDER BY day, trips DESC;

-- 9. Seven-day moving average
WITH daily AS (
  SELECT DATE(pickup_datetime) AS day, COUNT(*) AS trips
  FROM `bigquery-public-data.new_york_taxi_trips.tlc_yellow_trips_2018`
  WHERE DATE(pickup_datetime) >= month_start AND DATE(pickup_datetime) < DATE_ADD(month_start, INTERVAL 1 MONTH) GROUP BY day)
SELECT day, trips, ROUND(AVG(trips) OVER (ORDER BY day ROWS BETWEEN 6 PRECEDING AND CURRENT ROW)) AS moving_average FROM daily ORDER BY day;

-- 10. Anomalies: impossible trips
SELECT COUNTIF(fare_amount <= 0) AS no_fare, COUNTIF(trip_distance <= 0) AS no_distance, COUNTIF(dropoff_datetime <= pickup_datetime) AS no_time, COUNTIF(fare_amount > 500) AS very_high_fare
FROM `bigquery-public-data.new_york_taxi_trips.tlc_yellow_trips_2018`
WHERE DATE(pickup_datetime) >= month_start AND DATE(pickup_datetime) < DATE_ADD(month_start, INTERVAL 1 MONTH);

-- Own data: stays priced at more than twice the median of their neighbourhood
WITH s AS (
  SELECT st.review_id, n.neighbourhood, st.price, PERCENTILE_CONT(st.price, 0.5) OVER (PARTITION BY n.neighbourhood) AS median_price
  FROM `sales_dw.stays` st JOIN `sales_dw.listings` l USING (listing_id) JOIN `sales_dw.neighbourhoods` n USING (neighbourhood_id))
SELECT *, ROUND(price / median_price, 2) AS times_median FROM s WHERE price > 2 * median_price ORDER BY times_median DESC;
