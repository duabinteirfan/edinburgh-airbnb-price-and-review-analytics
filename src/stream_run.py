# Part code: 12
"""Steps 5.2 to 5.5: read the review stream, total it by time, store it and predict prices.

Modes:
  console   print arriving rows                                   (5.2)
  update    weekly totals, output mode "update"                   (5.3)
  append    weekly totals, output mode "append"                   (5.3)
  store     weekly totals to Parquet with a checkpoint            (5.4)
  predict   join each review to its listing and predict its price (5.5)

Add --once to process the files that are waiting and then stop.
"""
import argparse

from pyspark.ml import PipelineModel
from pyspark.sql import functions as F
from pyspark.sql import types as T

from common import CATEGORICAL, HDFS, NUMERIC, get_spark

parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
parser.add_argument("mode", choices=["console", "update", "append", "store", "predict"])
parser.add_argument("--once", action="store_true")
parser.add_argument("--window", default="7 days")
parser.add_argument("--late", default="14 days", help="how late a record may be (watermark)")
parser.add_argument("--checkpoint", default=None, help="use a new name after changing the query")
args = parser.parse_args()

spark = get_spark(f"stream-{args.mode}", memory="2g")
BASE = f"{HDFS}/stream"
SCHEMA = T.StructType([
    T.StructField("listing_id", T.LongType()),
    T.StructField("review_id", T.LongType()),
    T.StructField("date", T.TimestampType()),
    T.StructField("sim_nights_stayed", T.IntegerType()),
])

reviews = spark.readStream.schema(SCHEMA).option("header", True).option("maxFilesPerTrigger", 4).csv(f"{BASE}/in")
listings = (
    spark.read.csv(f"{HDFS}/raw/listings.csv", header=True, inferSchema=True, escape='"')
    .select(F.col("id").alias("listing_id"), *CATEGORICAL, *NUMERIC, "price")
)
weekly = (
    reviews.join(F.broadcast(listings.select("listing_id", "neighbourhood")), "listing_id")
    .withWatermark("date", args.late)
    .groupBy(F.window("date", args.window), "neighbourhood")
    .agg(F.count("*").alias("reviews"), F.sum("sim_nights_stayed").alias("sim_nights"))
    .select(F.col("window.start").alias("week_start"), F.col("window.end").alias("week_end"),
            "neighbourhood", "reviews", "sim_nights")
)


def start(frame, mode):
    writer = frame.writeStream.outputMode(mode)
    if args.once:
        writer = writer.trigger(availableNow=True)
    checkpoint = args.checkpoint or args.mode
    return writer.option("checkpointLocation", f"{BASE}/checkpoints/{checkpoint}")


if args.mode == "console":
    query = start(reviews, "append").format("console").option("numRows", 3).start()
elif args.mode in ("update", "append"):
    query = start(weekly, args.mode).format("console").option("numRows", 5).option("truncate", False).start()
elif args.mode == "store":
    query = start(weekly, "append").format("parquet").option("path", f"{BASE}/weekly").start()
else:
    model = PipelineModel.load(f"{HDFS}/models/price")
    enriched = reviews.join(F.broadcast(listings), "listing_id").dropna(subset=["bedrooms"])
    predicted = model.transform(enriched).select(
        "date", "neighbourhood", "room_type", "accommodates", "price",
        F.round(F.exp("prediction"), 2).alias("predicted_price"))
    query = start(predicted, "append").format("console").option("numRows", 5).option("truncate", False).start()

query.awaitTermination()

if args.mode == "store":
    saved = spark.read.parquet(f"{BASE}/weekly")
    unique = saved.dropDuplicates(["week_start", "neighbourhood"]).count()
    print(f"saved rows {saved.count()} | unique week and neighbourhood {unique} | reviews {saved.agg(F.sum('reviews')).first()[0]}")
spark.stop()
