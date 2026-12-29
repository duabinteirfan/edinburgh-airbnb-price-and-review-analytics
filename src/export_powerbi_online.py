# Part code: 12
"""One Excel workbook for Power BI Online: a small star schema, every sheet a named table."""
import pandas as pd
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.table import Table

from common import PROJECT, TABLES

DATA = PROJECT / "powerbi" / "data"
OUT = DATA / "Edinburgh_Airbnb_Analytics.xlsx"

listings = pd.read_excel(DATA / "listings.xlsx")
stays = pd.read_csv(DATA / "monthly_stays.csv", parse_dates=["month"])
listings["superhost"] = listings.host_is_superhost.map({"t": "Superhost", "f": "Other host"})
listings["price_band"] = pd.cut(listings.price, [0, 150, 300, 1e9], right=False, labels=["1 Budget (under £150)", "2 Mid (£150 to £299)", "3 Premium (£300 or more)"])
stays["year"] = stays.month.dt.year
stays["month_no"] = stays.month.dt.month

snapshot = sorted((PROJECT / "data" / "youtube").glob("videos_*.csv"))[-1]
videos = pd.read_csv(snapshot)
comments = pd.read_csv(snapshot.with_name(snapshot.name.replace("videos", "comments")))
comments["month"] = pd.to_datetime(comments.date).dt.tz_localize(None).dt.to_period("M").dt.to_timestamp()

sheets = {
    "Stays": stays[["month", "year", "month_no", "neighbourhood", "room_type", "reviews", "sim_nights", "sim_revenue", "sim_expenses", "mean_sentiment"]],
    "Listings": listings[["id", "neighbourhood", "room_type", "property_type", "superhost", "accommodates", "bedrooms", "price", "price_band", "review_scores_rating",
                          "rating_class", "english_reviews", "mean_sentiment", "latitude", "longitude"]].assign(id=lambda d: d.id.astype(str)),
    "Neighbourhoods": listings.groupby("neighbourhood").agg(latitude=("latitude", "mean"), longitude=("longitude", "mean")).round(5).reset_index(),
    "RoomTypes": pd.DataFrame({"room_type": ["Entire home/apt", "Private room", "Hotel room", "Shared room"]}),
    "PriceErrors": pd.read_csv(TABLES / "price_errors_by_neighbourhood.csv").round(2),
    "RoomErrors": pd.read_csv(TABLES / "price_errors_by_room_type.csv").round(2),
    "Videos": videos[["video_id", "title", "published", "viewCount", "likeCount", "commentCount"]].assign(published=lambda d: pd.to_datetime(d.published).dt.tz_localize(None)),
    "Comments": comments[["video_id", "month", "sentiment", "subjectivity", "sentiment_label", "subjectivity_label"]],
}
with pd.ExcelWriter(OUT, engine="openpyxl", datetime_format="yyyy-mm-dd") as writer:
    for name, frame in sheets.items():
        frame.to_excel(writer, sheet_name=name, index=False)
        area = f"A1:{get_column_letter(frame.shape[1])}{len(frame) + 1}"
        writer.sheets[name].add_table(Table(displayName=f"t{name}", ref=area))
        print(f"{name:15s} {frame.shape}")
print(OUT.name, round(OUT.stat().st_size / 1e6, 2), "MB")
