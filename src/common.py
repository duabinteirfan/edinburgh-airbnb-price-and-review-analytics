# Part code: 12
"""Settings shared by every script and notebook in this project."""
import os
from pathlib import Path

from pyspark.sql import SparkSession

SEED = 7
PROJECT = Path(os.environ.get("PROJECT_DIR", Path(__file__).resolve().parents[1]))
RAW = PROJECT / "data" / "raw"
PROCESSED = PROJECT / "data" / "processed"
FIGURES = PROJECT / "outputs" / "figures"
TABLES = PROJECT / "outputs" / "tables"
for folder in (PROCESSED, FIGURES, TABLES):
    folder.mkdir(parents=True, exist_ok=True)

HDFS = "hdfs://localhost:9100/user/dua/airbnb"

# A listing is "High" when its overall rating is 4.8 or more (approved proposal).
HIGH_RATING = 4.8

# Inputs the models may use. sim_cost_per_night is left out on purpose: it is
# made from the price, so using it to predict price would be leakage.
CATEGORICAL = ["neighbourhood", "room_type", "property_type", "host_is_superhost"]
NUMERIC = ["accommodates", "bedrooms"]


def get_spark(app_name, memory="5g"):
    spark = (
        SparkSession.builder.master("local[6]")
        .appName(app_name)
        .config("spark.driver.memory", memory)
        .config("spark.sql.shuffle.partitions", "12")
        .config("spark.sql.session.timeZone", "UTC")
        .config("spark.sql.execution.arrow.pyspark.enabled", "true")
        .config("spark.driver.host", "localhost")
        .config("spark.ui.showConsoleProgress", "false")
        .getOrCreate()
    )
    spark.sparkContext.setLogLevel("ERROR")
    return spark


def save_table(pdf, name, index=False):
    """Save a small result table so the README and Power BI can use it."""
    pdf.to_csv(TABLES / f"{name}.csv", index=index)
    return pdf
