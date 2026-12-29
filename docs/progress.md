# Progress by step

**Done** means the code was run on the full data and its output is in this repository. Proofs that only the student can give (photos, screenshots, logbook, hand calculations, live reviews) are not in this list and have **not** been made.

| Step | State | Where |
|---|---|---|
| 1.4, 1.5 | Done | `config/`, `src/hdfs.sh`, `src/load_hdfs.sh`, `docs/hdfs_commands.txt` |
| 1.6 | Files ready, Google Sheets not made | `data/sheets/` (500 rows each) |
| 1.7 to 1.13 | Done | `notebooks/part1_eda_pyspark.ipynb` |
| 2.1 to 2.10 | Done, except the manual's `orders_udf` exercise (a similar error is shown) | `notebooks/part2_analysis_sql.ipynb` |
| 3.1, 3.2 | Done: project `bda-dua-374531` (free sandbox, no billing), service account, datasets `sales_dw` and `survey`. The key is outside this repository | |
| 3.3 to 3.7 | Done from the CSV files in `data/sheets`, loaded twice with no duplicates. Google Sheets not made, so there is no sheet version history | `src/bigquery_etl.py`, `docs/bigquery_load_output.txt` |
| 3.8 to 3.10 | Done for March 2018 with our own queries. Use the month your instructor gives, and compare with the lab manual | `sql/bigquery_queries.sql`, `src/run_bigquery_sql.py`, `docs/bigquery_query_output.txt` |
| 4.1 to 4.7 | Done | `notebooks/part4_models.ipynb` |
| 4.8 | Done, tested with valid and invalid input | `src/rating_apps.py` |
| 5.1 to 5.5 | Done | `src/stream_*`, `docs/streaming_output.txt` |
| 6.1 to 6.3 | Done | `notebooks/part6_quality_privacy.ipynb` |
| 6.4 | Done | `notebooks/part4_models.ipynb`, `outputs/tables/` |
| 6.5 | Done | `src/access_control.sh`, `docs/access_control_output.txt` |
| 7.1 to 7.5 | Web dashboard used **in place of Power BI**: ask the instructor to approve this. No .pbix. The Power BI measures are not tested | `site/index.html`, `src/build_dashboard.py`, `powerbi/` |
| 7.6 | Not done: needs a Google Sheet | |
| 7.7 | First snapshot taken on 29 December 2026. Take another before each review | `src/youtube_comments.py`, `data/youtube/` |
| 7.8 | Sentiment page done. The student still has to label 20 comments by hand | `data/youtube/label_20_comments.csv` |
| 8.1 to 8.5 | Not started. `docs/findings.md` has the results for the report | |

Instructor's changes: simulated cost is not a model input; results are given by neighbourhood and by room type; review sentiment is compared with ratings. All three are done.
