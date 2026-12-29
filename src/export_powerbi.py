# Part code: 12
"""Step 7.1: write the files Power BI imports: CSV, Excel, JSON and a MySQL script."""
import pandas as pd
from pyspark.sql import functions as F

from common import HDFS, PROCESSED, PROJECT, get_spark

OUT = PROJECT / "powerbi" / "data"
OUT.mkdir(parents=True, exist_ok=True)

spark = get_spark("export-powerbi", memory="3g")
listings = pd.read_csv(PROCESSED / "listings.csv").merge(
    pd.read_csv(PROCESSED / "listing_sentiment.csv"), left_on="id", right_on="listing_id", how="left").drop(columns="listing_id")
listings["rating_class"] = pd.cut(listings.review_scores_rating, [0, 4.8, 5.1], right=False, labels=["Normal", "High"])

prices = spark.createDataFrame(listings[["id", "neighbourhood", "room_type", "price", "sim_cost_per_night"]])
monthly = (
    spark.read.parquet(f"{HDFS}/reviews_scored").join(prices, F.col("listing_id") == F.col("id"))
    .groupBy(F.trunc("date", "month").alias("month"), "neighbourhood", "room_type")
    .agg(F.count("*").alias("reviews"), F.sum(F.when(~F.isnan("price"), F.col("sim_nights_stayed"))).alias("sim_nights"),
         F.round(F.sum(F.col("sim_nights_stayed") * F.nanvl("price", F.lit(None))), 2).alias("sim_revenue"),
         F.round(F.sum(F.col("sim_nights_stayed") * F.nanvl("sim_cost_per_night", F.lit(None))), 2).alias("sim_expenses"),
         F.round(F.avg(F.when(F.col("is_english"), F.col("sentiment"))), 4).alias("mean_sentiment"))
    .orderBy("month", "neighbourhood", "room_type").toPandas()
)
spark.stop()
# Every review is counted. Nights and money need a price, so listings without one add 0 there.
monthly = monthly.fillna({"sim_nights": 0, "sim_revenue": 0, "sim_expenses": 0}).astype({"sim_nights": int})

monthly.to_csv(OUT / "monthly_stays.csv", index=False)
listings.to_excel(OUT / "listings.xlsx", index=False)
pd.read_csv(PROJECT / "outputs/tables/neighbourhood_summary.csv").to_json(OUT / "neighbourhoods.json", orient="records", indent=1)

room_types = listings.groupby("room_type").agg(listings=("id", "size"), median_price=("price", "median")).reset_index()
values = ",\n".join(f"  ('{r.room_type}', {r.listings}, {r.median_price:.2f})" for r in room_types.itertuples())
(PROJECT / "sql" / "mysql_room_types.sql").write_text(
    "-- Step 7.1: a small lookup table for the MySQL source in Power BI.\n"
    "CREATE DATABASE IF NOT EXISTS airbnb;\nUSE airbnb;\nDROP TABLE IF EXISTS room_types;\n"
    "CREATE TABLE room_types (room_type VARCHAR(40) PRIMARY KEY, listings INT, median_price DECIMAL(8,2));\n"
    f"INSERT INTO room_types VALUES\n{values};\n")
print("monthly rows", len(monthly), "| listings", len(listings), "| simulated revenue", round(monthly.sim_revenue.sum(), 2),
      "| simulated expenses", round(monthly.sim_expenses.sum(), 2))
