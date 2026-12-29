# Part code: 12
"""Score every review with TextBlob and summarise sentiment per listing.

TextBlob reads English only: it gives other languages a score near 0, which
would look "neutral". So each review is first checked for English, and only
English reviews count towards a listing's sentiment.
"""
import re
import time

import pandas as pd
from pyspark.sql import functions as F
from pyspark.sql import types as T

from common import HDFS, PROCESSED, get_spark

ENGLISH = set("the and was is to a in of we with it for very our this were had have you are at would from i my".split())
OTHER = set(
    "le la les et est nous très une des pour dans avec était "      # French
    "der die das und ist wir sehr war ein eine nicht mit für "       # German
    "el los las y es muy una que con por para estaba "               # Spanish
    "il e è di che molto per con siamo casa "                        # Italian
    "het een en van we niet heel voor zeer "                         # Dutch
    "o os muito foi com uma não".split()                             # Portuguese
) - ENGLISH
POSITIVE, NEGATIVE = 0.05, -0.05  # label cut-offs

SCHEMA = T.StructType([
    T.StructField("is_english", T.BooleanType()),
    T.StructField("sentiment", T.DoubleType()),
    T.StructField("subjectivity", T.DoubleType()),
])


def score(text):
    from textblob import TextBlob

    if not text or not text.strip():
        return False, None, None
    words = re.findall(r"[^\W\d_]+", text.lower())
    english = sum(w in ENGLISH for w in words)
    other = sum(w in OTHER for w in words)
    # TextBlob scores US "cozy" as negative but UK "cosy" as positive, so the
    # spelling is made the same first.
    text = re.sub(r"\b(co)z(y|ier|iest|iness)\b", r"\1s\2", text, flags=re.IGNORECASE)
    result = TextBlob(text).sentiment
    # Very short reviews ("Great flat!") have no common words, so a word
    # that TextBlob recognises also counts as English.
    is_english = english > other or (english == other == 0 and result.subjectivity > 0)
    return is_english, float(result.polarity), float(result.subjectivity)


@F.pandas_udf(SCHEMA)
def score_udf(comments: pd.Series) -> pd.DataFrame:
    return pd.DataFrame([score(c) for c in comments], columns=SCHEMA.names)


def main():
    start = time.time()
    spark = get_spark("review-sentiment")
    reviews = (
        spark.read.csv(f"{HDFS}/raw/reviews.csv", header=True, inferSchema=False, escape='"', multiLine=False)
        .select(F.col("listing_id").cast("long"), F.col("review_id").cast("long"),
                F.to_date("date").alias("date"), "comments",
                F.col("sim_nights_stayed").cast("int"))
    )
    scored = (
        reviews.repartition(48)
        .withColumn("s", score_udf("comments"))
        .select("listing_id", "review_id", "date", "comments", "sim_nights_stayed", "s.*")
        .withColumn("sentiment_label",
                    F.when(~F.col("is_english"), "Not scored")
                    .when(F.col("sentiment") >= POSITIVE, "Positive")
                    .when(F.col("sentiment") <= NEGATIVE, "Negative")
                    .otherwise("Neutral"))
    )
    scored.write.mode("overwrite").parquet(f"{HDFS}/reviews_scored")

    scored = spark.read.parquet(f"{HDFS}/reviews_scored")
    scored.groupBy("sentiment_label").count().orderBy(F.desc("count")).show()
    english = scored.filter("is_english")
    per_listing = english.groupBy("listing_id").agg(
        F.count("*").alias("english_reviews"),
        F.round(F.avg("sentiment"), 4).alias("mean_sentiment"),
        F.round(F.avg((F.col("sentiment_label") == "Positive").cast("int")), 4).alias("positive_share"),
        F.round(F.avg((F.col("sentiment_label") == "Negative").cast("int")), 4).alias("negative_share"),
    )
    per_listing.write.mode("overwrite").parquet(f"{HDFS}/listing_sentiment")
    per_listing.toPandas().to_csv(PROCESSED / "listing_sentiment.csv", index=False)
    print(f"rows {scored.count()} | listings {per_listing.count()} | {time.time() - start:.0f} s")
    spark.stop()


if __name__ == "__main__":
    main()
