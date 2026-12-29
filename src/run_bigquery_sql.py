# Part code: 12
"""Steps 3.8 to 3.10: run sql/bigquery_queries.sql and save each result with its job ID.

  python src/run_bigquery_sql.py [first day of the month, default 2018-03-01]

Every query is measured before it runs and is refused if it would read more than 20 GB.
"""
import datetime
import re
import sys

from google.cloud import bigquery

from common import PROJECT

month = datetime.date.fromisoformat(sys.argv[1] if len(sys.argv) > 1 else "2018-03-01")
client = bigquery.Client(location="US")
text = (PROJECT / "sql" / "bigquery_queries.sql").read_text()
blocks = re.split(r"\n(?=-- (?:\d+\.|Own data))", text)[1:]
lines = [f"BigQuery results, month {month:%Y-%m}, project {client.project}"]
total = 0
for block in blocks:
    title, _, sql = block.partition("\n")
    sql = sql.strip().rstrip(";").replace("month_start", "@month_start")
    settings = {"query_parameters": [bigquery.ScalarQueryParameter("month_start", "DATE", month)]}
    size = client.query(sql, job_config=bigquery.QueryJobConfig(dry_run=True, use_query_cache=False, **settings)).total_bytes_processed
    if size > 20e9:
        sys.exit(f"{title} would read {size / 1e9:.1f} GB")
    job = client.query(sql, job_config=bigquery.QueryJobConfig(**settings))
    frame = job.to_dataframe()
    total += size
    lines += ["", title.lstrip("- "), f"job {job.job_id} | {size / 1e9:.2f} GB read | {len(frame)} rows", frame.head(12).to_string(index=False)]
lines += ["", f"total read: {total / 1e9:.1f} GB"]
(PROJECT / "docs" / "bigquery_query_output.txt").write_text("\n".join(lines) + "\n")
print("\n".join(lines))
