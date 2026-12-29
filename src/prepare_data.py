# Part code: 12
"""Keep the approved columns, drop personal data, add simulated columns.

Input : data/raw/listings.csv.gz, data/raw/reviews.csv.gz
Output: data/processed/listings.csv, data/processed/reviews.csv
"""
import numpy as np
import pandas as pd

from common import PROCESSED, RAW, SEED

LISTING_COLUMNS = {
    "id": "id",
    "neighbourhood_cleansed": "neighbourhood",  # "neighbourhood" itself is empty in this snapshot
    "latitude": "latitude",
    "longitude": "longitude",
    "room_type": "room_type",
    "property_type": "property_type",
    "host_is_superhost": "host_is_superhost",
    "accommodates": "accommodates",
    "bedrooms": "bedrooms",
    "price": "price",
    "price_quote_checkin_date": "price_quote_checkin_date",
    "number_of_reviews": "number_of_reviews",
    "review_scores_rating": "review_scores_rating",
}


def main():
    listings = pd.read_csv(RAW / "listings.csv.gz", usecols=list(LISTING_COLUMNS))
    listings = listings.rename(columns=LISTING_COLUMNS)[list(LISTING_COLUMNS.values())]
    listings["price"] = listings["price"].str.replace(r"[$,]", "", regex=True).astype(float)

    # reviewer_id and reviewer_name are never read, so they never enter the project.
    reviews = pd.read_csv(RAW / "reviews.csv.gz", usecols=["listing_id", "id", "date", "comments"])
    reviews = reviews.rename(columns={"id": "review_id"})
    reviews["comments"] = (
        reviews["comments"].str.replace(r"<br\s*/?>|[\r\n\t]+", " ", regex=True).str.strip()
    )

    # ---- SIMULATED COLUMNS (sim_ prefix, seed 7). They are not real Airbnb data. ----
    rng = np.random.default_rng(SEED)
    reviews["sim_nights_stayed"] = rng.integers(1, 8, len(reviews))  # 1 to 7
    share = rng.uniform(0.40, 0.60, len(listings))                   # 40% to 60% of price
    listings["sim_cost_per_night"] = (listings["price"] * share).round(2)

    listings.to_csv(PROCESSED / "listings.csv", index=False)
    reviews.to_csv(PROCESSED / "reviews.csv", index=False)
    print("listings", listings.shape, "| reviews", reviews.shape)
    print("reviews without a matching listing:", (~reviews.listing_id.isin(listings.id)).sum())


if __name__ == "__main__":
    main()
