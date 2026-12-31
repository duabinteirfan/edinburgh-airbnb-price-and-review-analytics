# Part code: 12
"""Setup part I and step 1.10: test Spark with HDFS and keep its web page open until Enter is pressed."""
import sys

from common import HDFS, get_spark

spark = get_spark("airbnb-spark-check", memory="1g")
print("Spark version:", spark.version)
print("Application ID:", spark.sparkContext.applicationId)
print("Web page:", spark.sparkContext.uiWebUrl)
rows = [(1, "Leith"), (2, "Tollcross"), (3, "Stockbridge"), (4, "Morningside"), (5, "Portobello")]
spark.createDataFrame(rows, ["number", "area"]).write.mode("overwrite").parquet(f"{HDFS}/spark_check")
spark.read.parquet(f"{HDFS}/spark_check").orderBy("number").show()
listings = spark.read.csv(f"{HDFS}/raw/listings.csv", header=True, inferSchema=True, escape='"')
print("Listings read from HDFS:", listings.count(), "rows", flush=True)
sys.stdin.readline()
spark.stop()
