# Part code: 12
"""Step 5.1: split 2025 reviews, sorted by date, into 24 CSV files."""
import numpy as np
import pandas as pd

from common import PROCESSED

FILES = 24
out = PROCESSED / "stream_files"
out.mkdir(exist_ok=True)
for old in out.glob("batch_*.csv"):
    old.unlink()

reviews = pd.read_csv(PROCESSED / "reviews.csv", usecols=["listing_id", "review_id", "date", "sim_nights_stayed"])
reviews = reviews[reviews.date.between("2025-01-01", "2025-12-31")].sort_values(["date", "review_id"])
for number, rows in enumerate(np.array_split(np.arange(len(reviews)), FILES), start=1):
    reviews.iloc[rows].to_csv(out / f"batch_{number:02d}.csv", index=False)
print(f"{len(reviews)} reviews written to {FILES} files")
