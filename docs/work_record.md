# Work record

A dated record of what was run and what went wrong, taken from the Git history. The work below was done by an AI assistant (Claude) in one day, on Afshan's Mac, and pushed to Dua's repository.

The handwritten logbook, hand calculations and hand drawing are not needed: the instructor said they can be skipped (told to us by the student, 29 December 2026).

## 29 December 2026

| Time | Steps | What was done | Result to compare with |
|---|---|---|---|
| 15:27 | 1.4, 1.5 | HDFS set up, two files loaded | 2 files, 3 blocks, HEALTHY |
| 15:32 | Change request | Sentiment scored for every review | 714,112 reviews |
| 15:46 | 1.6 to 2.10 | Exploration, PySpark, SQL, charts | median price £215 |
| 15:46 | 4.1 to 4.7, 6.4 | Price and rating models | average error £60.99, accuracy 71.8% |
| 15:46 | 6.1 to 6.3 | Quality rules and privacy | 144 of 144 planted errors found |
| 15:50 | 4.8 | Two rating web pages | wrong input gives a clear message |
| 15:50 | 5.1 to 5.5 | Streaming with two restarts | 125,001 reviews, no duplicates |
| 15:50 | 6.5 | Raw folder restricted | guest is refused |
| 16:12 | 3.1 to 3.10 | BigQuery load, twice, and queries | 5 tables, 25.0 GB read |
| 16:12 | 7.7 | First YouTube snapshot | 20 videos, 1,010 comments |
| 17:14 to 17:49 | 7.1 to 7.5, 7.8 | Power BI report, new colours, part code | 6,342 listings, 7 pages |
| after 17:49 | 7.8, 8.1, 8.3, 8.4 | Word cloud, report, poster, slides | `report/` |

## 31 December 2026

| Steps | What was done | Result |
|---|---|---|
| 8.1, 8.3 | Report rewritten in simple words without tables; poster changed to A3 | `report/` |
| 8.2 | Architecture notes | `docs/architecture.md` |
| All | `shots.sh` written and all 79 screens tested | same numbers as on 29 December |
| 3.3 to 3.10 | BigQuery load and queries run again | same row counts; new job IDs in `docs/bigquery_query_output.txt` |

## Errors and fixes

| Error | Cause | Fix |
|---|---|---|
| HDFS could clash with another project | both use ports 9000 and 9870 | this project uses 9100 and 9970 |
| "cozy" was scored as negative | TextBlob gives the US spelling a bad score | treated as the same word as "cosy" |
| `'NoneType' object has no attribute 'lower'` | a Python function met an empty review | test for an empty value first |
| YouTube key shown in an error message | the key was part of the web address | key deleted and replaced, and now sent in a header |
| Power BI rejected a formula | `top` is a reserved word in DAX | renamed to `best` |
| "Failed to move the data reader" | a new calculated column had no values yet | entered its formula again and refreshed |
| Power BI map not allowed | maps are switched off for the institute | shape map from the neighbourhood boundaries |

## Still to be done by Dua

- One screenshot for every step, on your own screen, with the date, time and part code 12 visible.
- One screen recording for each part, in your own voice.
- `my_label` in `data/youtube/label_20_comments.csv`.
