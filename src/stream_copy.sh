#!/bin/bash
# Part code: 12
# Step 5.1: copy the CSV files one at a time into the HDFS folder the stream watches.
# Usage: src/stream_copy.sh [first] [last] [seconds between files]
source "$(dirname "$0")/../config/env.sh"
cd "$PROJECT_DIR/data/processed/stream_files" || exit 1   # relative paths: Hadoop fails on spaces in a full path
IN=/user/dua/airbnb/stream/in
hdfs dfs -mkdir -p $IN 2>/dev/null
for n in $(seq "${1:-1}" "${2:-24}"); do
  f=$(printf "batch_%02d.csv" "$n")
  # Copy under a hidden name first, so the stream never reads a half-written file.
  hdfs dfs -put -f "$f" "$IN/.$f.tmp" 2>/dev/null
  hdfs dfs -mv "$IN/.$f.tmp" "$IN/$f" 2>/dev/null && echo "$(date +%T) copied $f" || echo "FAILED to copy $f"
  sleep "${3:-2}"
done
