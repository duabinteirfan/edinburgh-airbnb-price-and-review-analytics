# Progress by step

**Done** means the code was run on the full data and its output is in this repository. Proofs that only the student can give (photos, screenshots, logbook, hand calculations, live reviews) are not in this list and have **not** been made.

| Step | State | Where |
|---|---|---|
| 1.4, 1.5 | Done | `config/`, `src/hdfs.sh`, `src/load_hdfs.sh`, `docs/hdfs_commands.txt` |
| 1.6 | Files ready, Google Sheets not made | `data/sheets/` (500 rows each) |
| 1.7 to 1.13 | Done | `notebooks/part1_eda_pyspark.ipynb` |
| 2.1 to 2.10 | Done, except the manual's `orders_udf` exercise (a similar error is shown) | `notebooks/part2_analysis_sql.ipynb` |
| 3.1, 3.2 | Not started: needs the student's Google account | |
| 3.3 to 3.7 | Code ready, tested without Google (`--dry-run`), nothing loaded | `src/bigquery_etl.py` |
| 3.8 to 3.10 | SQL written, **not run**; compare with the lab manual | `sql/bigquery_queries.sql` |
| 4.1 to 4.7 | Done | `notebooks/part4_models.ipynb` |
| 4.8 | Done, tested with valid and invalid input | `src/rating_apps.py` |
| 5.1 to 5.5 | Done | `src/stream_*`, `docs/streaming_output.txt` |
| 6.1 to 6.3 | Done | `notebooks/part6_quality_privacy.ipynb` |
| 6.4 | Done | `notebooks/part4_models.ipynb`, `outputs/tables/` |
| 6.5 | Done | `src/access_control.sh`, `docs/access_control_output.txt` |
| 7.1 to 7.6 | Data files and measures ready, **no .pbix**: Power BI needs Windows. Measures not tested | `powerbi/`, `sql/mysql_room_types.sql` |
| 7.7, 7.8 | Script written, **not run**: needs a YouTube key and a channel | `src/youtube_comments.py` |
| 8.1 to 8.5 | Not started. `docs/findings.md` has the results for the report | |

Instructor's changes: simulated cost is not a model input; results are given by neighbourhood and by room type; review sentiment is compared with ratings. All three are done.
