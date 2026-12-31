# Architecture notes

How the data moves through the project, and why each tool is there. The drawing is `report/figures/pipeline.png`.

```
Inside Airbnb (2 CSV files)
   -> Python: keep needed columns, add simulated columns
        -> BigQuery: 5 tables, 11 SQL queries
        -> HDFS: 2 files, 3 blocks
             -> PySpark: cleaning, SQL, sentiment, models
                  -> Gradio: 2 rating web pages
                  -> Power BI: 7 pages
             -> Structured Streaming: 24 files arriving one by one
YouTube API -> TextBlob -> Power BI
```

## Each arrow

| From | To | What moves | Script |
|---|---|---|---|
| Inside Airbnb | Python | `listings` and `reviews` files, 19 September 2026 | `src/download_data.sh` |
| Python | HDFS | cleaned `listings.csv` (6,342 rows) and `reviews.csv` (714,112 rows). Names and ids of hosts and guests are left out here | `src/prepare_data.py`, `src/load_hdfs.sh` |
| HDFS | PySpark | the two files, read with a header and a fixed or inferred schema | `notebooks/` |
| PySpark | HDFS | review scores, one row of sentiment per listing, and 3 saved models | `src/score_sentiment.py`, `notebooks/part4_models.ipynb` |
| Python | BigQuery | 500 reviews of 2024 and 500 of 2025, cleaned and joined, into `sales_dw` and `survey` | `src/bigquery_etl.py` |
| HDFS | Streaming | 24 files with the 2025 reviews. Each file is copied under a hidden name and then renamed, so Spark never reads half a file | `src/stream_prepare.py`, `src/stream_copy.sh`, `src/stream_run.py` |
| Saved models | Gradio | logistic regression and random forest | `src/rating_apps.py` |
| PySpark results | Power BI | one Excel workbook with 8 tables | `src/export_powerbi_online.py` |
| YouTube API | Power BI | 1,010 comments without author names, scored with TextBlob | `src/youtube_comments.py` |

## Choices

- **HDFS keeps one copy of each block.** There is only one computer. It shows the method and does not protect against a broken disk.
- **Own ports.** HDFS uses 9100 and 9970, not 9000 and 9870, so it cannot clash with another Hadoop project on the same computer.
- **A checkpoint for the stream.** Spark writes down which files it has read. After a restart it continues, and nothing is counted twice.
- **A 14-day limit for late reviews.** A week is closed 14 days after it ends, counted by the newest review date. That is why 6,182 of the 131,183 reviews are still waiting.
- **BigQuery tables are replaced on every load.** Running the load again does not add copies.
- **Keys stay outside the project folder.** Scripts read them from the environment.
- **The simulated cost is never a model input.** The training code stops if it is added.

## Not connected

There is no live Google Sheet. The two review sources are CSV files, and Power BI does not refresh by itself.
