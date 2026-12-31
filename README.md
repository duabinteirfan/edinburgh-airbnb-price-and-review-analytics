# Edinburgh Airbnb: price and guest review analytics

What sets the price of an Airbnb in Edinburgh, and what goes with a high guest rating? This project studies 6,342 listings and 714,112 reviews with HDFS, PySpark, Spark ML and Structured Streaming. Results are also loaded to BigQuery and shown in a web dashboard.

**Author:** Dua Binte Irfan, BS Data Science, Institute of Management Sciences, Peshawar
**Data:** [Inside Airbnb](https://insideairbnb.com/get-the-data/), Edinburgh, 19 September 2026, licence CC BY 4.0
**AI help:** the code and documents in this repository were written with Claude Code (Anthropic). The commits say so.

## Main results

- **Price:** the model's average error is £61 a night, against £84 for guessing the median of the room type. The typical error is 20%.
- **Where it works:** whole homes and private rooms. It fails for shared rooms, where it is worse than the simple guess.
- **Rating class:** logistic regression is right 72% of the time, against 65% for always answering "High". Without superhost status it drops to 64%.
- **Reviews and ratings:** listings with more positive reviews do have higher ratings. The link is moderate (rank correlation 0.32).

Full results and limits: [docs/findings.md](docs/findings.md). Every column: [docs/data_dictionary.md](docs/data_dictionary.md). How the data moves: [docs/architecture.md](docs/architecture.md). What is done and what is left: [docs/progress.md](docs/progress.md).

## Simulated columns

Columns that start with `sim_` are made up with random seed 7. They are **not** real Airbnb data. `sim_cost_per_night` is made from the price, so it is never used to predict price; the code stops if it is added.

## Run it

Needs Java 11, Hadoop 3.4.1 and Python 3.10. Set `BDA_HOME` to the folder that holds `hadoop` (and `jdk-11` on a Mac), and `AIRBNB_VENV` to a Python environment with `requirements.txt` installed.

```bash
source config/env.sh
src/hdfs.sh start            # HDFS on port 9100, web page http://localhost:9970
src/download_data.sh
python src/prepare_data.py
src/load_hdfs.sh
python src/score_sentiment.py   # about 3 minutes
jupyter notebook                # then run the notebooks
src/hdfs.sh stop
```

Notebook order: `part1_eda_pyspark`, `part2_analysis_sql`, `sentiment_vs_rating`, `part4_models`, `part6_quality_privacy`.

| Task | Command |
|---|---|
| Rating web apps | `python src/rating_apps.py logistic` or `forest` |
| Streaming | `python src/stream_prepare.py`, then `src/stream_copy.sh`, and in another terminal `python src/stream_run.py console` |
| Screenshot helper | `./shots.sh`, or `./shots.sh 23` to start from screen 23, or `./shots.sh list` |
| Access control test | `src/access_control.sh` |
| BigQuery tables | `python src/bigquery_etl.py` (add `--dry-run` to test without Google) |
| BigQuery queries | `python src/run_bigquery_sql.py 2018-03-01` |
| YouTube snapshot | `python src/youtube_comments.py UCtq_gW6zAWJysFn5MpBNRuw` |
| Web dashboard | `python src/export_powerbi.py`, then `python src/build_dashboard.py`, then open `site/index.html` |
| Power BI | `python src/export_powerbi_online.py`, load `powerbi/data/Edinburgh_Airbnb_Analytics.xlsx` into Power BI Online, then apply `powerbi/model.tmdl` in TMDL view and import `powerbi/theme.json`. The map file comes from `python src/export_powerbi_map.py`. The finished report is `powerbi/Edinburgh_Airbnb_Price_and_Review_Analytics.pbix` |

The report, poster and slides are in `report/`. A dated record of the work is in `docs/work_record.md`.

BigQuery needs `GOOGLE_CLOUD_PROJECT` and `GOOGLE_APPLICATION_CREDENTIALS`. YouTube needs `YOUTUBE_API_KEY`.

HDFS uses ports 9100 and 9970 instead of 9000 and 9870, so it cannot clash with another Hadoop project on the same computer.

## Privacy

Names and ids of guests and hosts are never read into the project. Raw data and review text are not in this repository. YouTube comments are saved without their authors, and @names are hidden. Keys are read from the environment and never saved.
