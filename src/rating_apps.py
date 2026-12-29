# Part code: 12
"""Step 4.8: a small web page for each rating model, with an input log and error handling.

Usage: python src/rating_apps.py logistic   (http://localhost:7871)
       python src/rating_apps.py forest     (http://localhost:7872)
"""
import csv
import datetime
import sys
import traceback

import gradio as gr
import pandas as pd
from pyspark.ml import PipelineModel
from pyspark.sql import functions as F

from common import CATEGORICAL, HDFS, NUMERIC, PROCESSED, PROJECT, get_spark

NAMES = {"logistic": ("Logistic regression", 7871), "forest": ("Random forest", 7872)}
kind = sys.argv[1] if len(sys.argv) > 1 else "logistic"
if kind not in NAMES:
    sys.exit(f"choose one of {list(NAMES)}")
title, port = NAMES[kind]

LOG = PROJECT / "logs" / f"{kind}_inputs.csv"
LOG.parent.mkdir(exist_ok=True)
spark = get_spark(f"app-{kind}", memory="1g")
model = PipelineModel.load(f"{HDFS}/models/rating_{kind}")
known = pd.read_csv(PROCESSED / "listings.csv")
choices = {c: sorted(known[c].dropna().unique()) for c in CATEGORICAL[:3]}


def predict(neighbourhood, room_type, property_type, superhost, guests, bedrooms, price):
    row = (neighbourhood, room_type, property_type, "t" if superhost else "f", guests, bedrooms, price)
    try:
        if not (neighbourhood and room_type and property_type):
            raise ValueError("Choose a neighbourhood, a room type and a property type.")
        if guests is None or not 1 <= guests <= 16:
            raise ValueError("Guests must be between 1 and 16.")
        if bedrooms is None or not 0 <= bedrooms <= 12:
            raise ValueError("Bedrooms must be between 0 and 12.")
        if price is None or not 0 < price <= 1000:
            raise ValueError("Price must be above £0 and at most £1,000. The model was not trained on dearer listings.")
        typed = (*row[:4], int(guests), float(bedrooms), float(price))
        frame = spark.createDataFrame([typed], [*CATEGORICAL, *NUMERIC, "price"])
        result = model.transform(frame).select("prediction", F.col("probability")).first()
        chance = float(result.probability[1])
        answer = f"{'High (4.8 or more)' if result.prediction == 1 else 'Normal (below 4.8)'}. Chance of High: {chance:.0%}"
    except ValueError as error:
        answer = f"Please check the input: {error}"
    except Exception:
        answer = "Error:\n" + traceback.format_exc(limit=2)
    with open(LOG, "a", newline="") as file:
        csv.writer(file).writerow([datetime.datetime.now().isoformat(timespec="seconds"), *row, answer.splitlines()[0]])
    return answer


app = gr.Interface(
    fn=predict,
    inputs=[
        gr.Dropdown(choices["neighbourhood"], label="Neighbourhood"),
        gr.Dropdown(choices["room_type"], label="Room type"),
        gr.Dropdown(choices["property_type"], label="Property type"),
        gr.Checkbox(label="Superhost"),
        gr.Number(label="Guests", value=2),
        gr.Number(label="Bedrooms", value=1),
        gr.Number(label="Price per night (£)", value=150),
    ],
    outputs=gr.Textbox(label="Predicted rating class", lines=3),
    title=f"Edinburgh Airbnb rating class: {title}",
    description="A student model with limited accuracy. It leans heavily on superhost status. Data: Inside Airbnb, CC BY 4.0.",
    flagging_mode="never",
)

if __name__ == "__main__":
    app.launch(server_name="127.0.0.1", server_port=port)
