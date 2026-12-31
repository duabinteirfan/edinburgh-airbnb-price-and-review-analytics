# Progress by step

**Done** means the code was run on the full data and its output is in this repository. Proofs that only the student can give (screenshots, recordings, live reviews) are not in this list and have **not** been made.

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
| 7.1 | Part done. One Excel workbook with 8 tables was loaded into Power BI Online and linked. MySQL, CSV and JSON imports were not done in Power BI | `powerbi/data/Edinburgh_Airbnb_Analytics.xlsx`, `src/export_powerbi_online.py` |
| 7.2 | Part done: type changes, calculated table, calculated columns and measures. Column quality and profile, replace, split and index steps not done | `powerbi/model.tmdl` |
| 7.3 | Done: card, bar, column, line, scatter, pie, table, heat map, treemap, waterfall, funnel, gauge and map. The institute's Power BI has the standard map switched off, so the map is a shape map drawn from the Inside Airbnb neighbourhood boundaries | page "Visual gallery", `src/export_powerbi_map.py`, `powerbi/edinburgh_neighbourhoods.topojson` |
| 7.4 | Done. Totals checked against the project's own figures | `powerbi/model.tmdl` |
| 7.5 | Done in **Power BI Online**, in **Afshan Sifat's** student account because Dua has no student email: tell the instructor. Seven pages. The .pbix was downloaded from there and has not been opened in Power BI Desktop. The web dashboard is a second version | `powerbi/Edinburgh_Airbnb_Price_and_Review_Analytics.pbix`, `powerbi/theme.json`, `site/index.html` |
| 7.6 | Not done: needs a Google Sheet | |
| 7.7 | First snapshot taken on 29 December 2026. Take another before each review | `src/youtube_comments.py`, `data/youtube/` |
| 7.8 | Sentiment page and word cloud done in Power BI. The word cloud is a picture made in Python, so slicers do not change it. 20 comments were labelled **by Claude (AI), not by the student**: 17 of 20 match TextBlob. The brief asks for the student's own labels, so `my_label` is still empty | `data/youtube/label_20_comments.csv`, `src/check_sentiment_labels.py` |
| 8.1, 8.3, 8.4 | Report, A3 poster and slides drafted by Claude (AI). The student must read them, correct them and put them in their own words. Yellow lines in the report mark what only the student can write | `report/` |
| 8.2, 8.5 | The instructor said the hand drawing and logbook can be skipped; `report/figures/pipeline.png` and `docs/architecture.md` show the architecture. `shots.sh` runs each step so the student can take the screenshots. Screenshots, recordings and the viva are the student's own and not done. A dated record is in `docs/work_record.md` | |

Instructor's changes: simulated cost is not a model input; results are given by neighbourhood and by room type; review sentiment is compared with ratings. All three are done.
