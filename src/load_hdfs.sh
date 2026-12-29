#!/bin/bash
# Part code: 12
# Step 1.5: put the prepared files in HDFS and show the main HDFS commands.
source "$(dirname "$0")/../config/env.sh"
cd "$PROJECT_DIR" || exit 1
D=/user/dua/airbnb
run() { echo; echo "\$ $*"; "$@" 2>&1 | grep -v NativeCodeLoader; }
run hdfs dfs -mkdir -p $D/raw
run hdfs dfs -put -f data/processed/listings.csv data/processed/reviews.csv $D/raw/
run hdfs dfs -ls -h $D/raw
run hdfs dfs -du -h $D
echo; echo "\$ hdfs dfs -cat $D/raw/listings.csv | head -3"
hdfs dfs -cat $D/raw/listings.csv 2>/dev/null | head -3
run hdfs dfs -get -f $D/raw/listings.csv /tmp/listings_from_hdfs.csv
cmp data/processed/listings.csv /tmp/listings_from_hdfs.csv && echo "copy from HDFS is identical"
rm -f /tmp/listings_from_hdfs.csv
run hdfs fsck $D -files -blocks
