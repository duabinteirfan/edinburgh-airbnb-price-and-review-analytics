#!/bin/bash
# Part code: 12
# Download the Edinburgh files from Inside Airbnb (CC BY 4.0) into data/raw.
SNAPSHOT=2026-09-19
BASE=https://data.insideairbnb.com/united-kingdom/scotland/edinburgh/$SNAPSHOT
cd "$(dirname "$0")/../data/raw" || exit 1
for f in data/listings.csv.gz data/reviews.csv.gz visualisations/neighbourhoods.geojson; do
  [ -f "$(basename $f)" ] || curl -fLO "$BASE/$f"
done
ls -l
