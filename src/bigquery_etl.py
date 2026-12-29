# Part code: 12
"""Part 3: clean the review sheets and load them to BigQuery so that a rerun is safe.

  python src/bigquery_etl.py --dry-run     build and check the tables; no Google account needed
  python src/bigquery_etl.py               also load them to BigQuery

Loading needs:
  GOOGLE_CLOUD_PROJECT             your project ID
  GOOGLE_APPLICATION_CREDENTIALS   path of your JSON key, kept OUTSIDE this repository
Optional, to read live Google Sheets shared with the service account:
  SHEET_2024, SHEET_2025           the ID of each sheet
Without them, the CSV files in data/sheets are used.
"""
import argparse
import os

import pandas as pd

from common import PROJECT

SALES, SURVEY, LOCATION = "sales_dw", "survey", "US"
KEEP_STAYS = ["review_id", "listing_id", "date", "price", "sim_nights_stayed", "sim_revenue"]


def read_part(year):
    sheet = os.environ.get(f"SHEET_{year}")
    if sheet:
        import gspread

        rows = gspread.service_account(os.environ["GOOGLE_APPLICATION_CREDENTIALS"]).open_by_key(sheet).sheet1.get_all_records()
        return pd.DataFrame(rows)
    return pd.read_csv(PROJECT / "data" / "sheets" / f"reviews_{year}.csv")


def standardise(frame):
    """Same column names and columns in every source (step 3.5)."""
    frame = frame.rename(columns=lambda c: c.strip().lower().replace(" ", "_"))
    expected = ["review_id", "listing_id", "date", "neighbourhood", "room_type", "price", "sim_nights_stayed", "topics"]
    return frame.reindex(columns=expected)


def clean(frame):
    """Step 3.6."""
    frame = frame.copy()
    frame["date"] = pd.to_datetime(frame["date"], errors="coerce")
    for column in ["price", "sim_nights_stayed"]:
        frame[column] = pd.to_numeric(frame[column], errors="coerce")
    frame["neighbourhood"] = frame["neighbourhood"].str.strip()
    frame["room_type"] = frame["room_type"].str.strip().str.capitalize().replace({"Entire home/apartment": "Entire home/apt"})
    frame["topics"] = frame["topics"].fillna("").str.lower().str.strip().replace("", "none found")
    # A repeated review keeps its latest version, so a changed record replaces the old one.
    return frame.dropna(subset=["review_id", "date"]).drop_duplicates("review_id", keep="last")


def build():
    parts = [standardise(read_part(year)) for year in (2024, 2025)]
    combined = pd.concat(parts, ignore_index=True)
    print("rows in each source:", [len(p) for p in parts], "| combined:", len(combined))
    assert len(combined) == sum(map(len, parts))
    combined = clean(combined)
    print("after cleaning:", len(combined))

    combined["sim_revenue"] = combined.price * combined.sim_nights_stayed
    loaded = pd.Timestamp.now(tz="UTC").floor("s")
    # One transaction table and two lookup tables (step 3.3).
    neighbourhoods = combined[["neighbourhood"]].drop_duplicates().sort_values("neighbourhood").reset_index(drop=True)
    neighbourhoods.insert(0, "neighbourhood_id", neighbourhoods.index + 1)
    listings = combined[["listing_id", "neighbourhood", "room_type"]].drop_duplicates("listing_id").merge(neighbourhoods).drop(columns="neighbourhood")
    exploded = combined[["review_id", "date", "topics"]].assign(topic=lambda d: d.topics.str.split(",")).explode("topic").drop(columns="topics")
    exploded["topic"] = exploded.topic.str.strip()
    print("rows before and after exploding topics:", len(combined), "->", len(exploded))
    tables = {
        f"{SALES}.stays": combined[KEEP_STAYS],
        f"{SALES}.listings": listings,
        f"{SALES}.neighbourhoods": neighbourhoods,
        f"{SURVEY}.reviews_combined": combined,
        f"{SURVEY}.review_topics": exploded,
    }
    return {name: frame.assign(load_date=loaded).reset_index(drop=True) for name, frame in tables.items()}


def load(tables):
    import pandas_gbq
    from google.cloud import bigquery

    client = bigquery.Client(location=LOCATION)
    for dataset in (SALES, SURVEY):
        client.create_dataset(bigquery.Dataset(f"{client.project}.{dataset}"), exists_ok=True)
    for name, frame in tables.items():
        if name == f"{SURVEY}.review_topics":  # loaded with the official client (step 3.7)
            job = client.load_table_from_dataframe(frame, f"{client.project}.{name}", job_config=bigquery.LoadJobConfig(write_disposition="WRITE_TRUNCATE"))
            job.result()
            print(name, "job", job.job_id)
        else:                                  # the whole table is replaced, so a rerun adds no duplicates
            pandas_gbq.to_gbq(frame, name, project_id=client.project, credentials=client._credentials, if_exists="replace", location=LOCATION)
    # Three ways to read back (step 3.4)
    query = f"SELECT COUNT(*) AS n FROM `{client.project}.{SALES}.stays`"
    print("client.query:", next(iter(client.query(query).result())).n)
    print("client.list_rows:", len(list(client.list_rows(f"{client.project}.{SALES}.stays"))))
    print("read_gbq:", pandas_gbq.read_gbq(query, project_id=client.project, credentials=client._credentials, location=LOCATION).n[0])
    for name, frame in tables.items():
        stored = client.get_table(f"{client.project}.{name}").num_rows
        print(f"{name}: sent {len(frame)}, stored {stored}")
        assert stored == len(frame)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", action="store_true")
    arguments = parser.parse_args()
    built = build()
    for table, content in built.items():
        print(f"{table:28s} {content.shape}")
    if not arguments.dry_run:
        load(built)
