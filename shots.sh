#!/bin/bash
# Helps you take the screenshots, one screen at a time. It runs the real command for each step.
#   ./shots.sh          start from the first screen
#   ./shots.sh 23       start from screen 23
#   ./shots.sh list     list all screens
# You take every screenshot yourself: Cmd+Shift+3 on a Mac, Win+PrtScn on Windows.
cd "$(dirname "$0")" || exit 1
source config/env.sh
export LC_ALL=en_US.UTF-8 GOOGLE_CLOUD_PROJECT=bda-dua-374531
export GOOGLE_APPLICATION_CREDENTIALS="$HOME/airbnb-hdfs/keys/bigquery.json"
FROM=1; LIST=0; TEST="${TEST:-0}"; TO="${TO:-999}"; N=0
case "$1" in list) LIST=1 ;; [0-9]*) FROM=$1 ;; "") ;; *) sed -n 2,6p "$0"; exit 1 ;; esac
WORK="$HOME/airbnb-hdfs/shots"; mkdir -p "$WORK" logs
LOG=logs/shots_log.csv; [ -f "$LOG" ] || echo "screen,step,title,ready,finished" > "$LOG"
HELPERS=""; WE_STARTED_HDFS=0
NOISE='NativeCodeLoader|Setting default log level|To adjust logging level|Service .SparkUI|FutureWarning|UserWarning|^ *warnings.warn|it/s\]|^Downloading:'

wait_enter() { [ "$TEST" = 1 ] || read -r -p "$1" _ < /dev/tty; }

head_line() {  # step, title
  clear 2>/dev/null
  printf '\033[1mPart code: %s   |   Step %s   |   screen %s of %s\033[0m\n' "$CODE" "$1" "$N" "$ALL"
  printf '%s   |   %s@%s   |   %s\n\n' "$2" "$(whoami)" "$(hostname -s)" "$(date '+%A %d %B %Y, %H:%M:%S')"
}

take() {  # step, title: wait for the screenshot and note the times
  local ready; ready=$(date '+%F %T')
  echo
  wait_enter ">>> Take the screenshot now, then press Enter "
  [ "$TEST" = 1 ] || echo "$N,$1,\"$2\",$ready,$(date '+%F %T')" >> "$LOG"
}

next() {  # is this screen wanted?
  N=$((N + 1))
  [ "$LIST" = 1 ] && printf '%3s  step %-9s %s\n' "$N" "$1" "$2" && return 1
  [ "$N" -ge "$FROM" ] && [ "$N" -le "$TO" ]
}

fit() {  # keep the output on one screen
  local rows cols
  rows=$(( $(tput lines 2>/dev/null || echo 45) - 9 )); cols=$(( $(tput cols 2>/dev/null || echo 150) - 1 ))
  [ "$rows" -lt 25 ] && rows=25; [ "$cols" -lt 100 ] && cols=100
  awk -v r="$rows" '{ if (NR <= r) print; else cut++ } END { if (cut) print "... " cut " more lines not shown" }' | cut -c1-"$cols"
}

T() {  # terminal screen: step, title, command
  next "$1" "$2" || return
  head_line "$1" "$2"
  echo "\$ $3"
  eval "$3" 2>&1 | grep -vE "$NOISE" | fit
  take "$1" "$2"
}

P() {  # browser page: step, title, address, what must be on the screen
  next "$1" "$2" || return
  head_line "$1" "$2"
  echo "This page opens in Chrome:"; echo "  $3"; echo
  echo "The screenshot must show: $4"
  if [ "$TEST" = 1 ]; then case "$3" in http://localhost*) echo "page answer: $(curl -s -L -o /dev/null -w '%{http_code}' "$3")" ;; esac
  else wait_enter ">>> Press Enter to open the page "; open -a "Google Chrome" "$3"; fi
  take "$1" "$2"
}

NB() {  # one notebook heading: step, notebook, heading
  next "$1" "$2: $3" || return
  notebook_server
  head_line "$1" "$2"
  echo "Scroll the notebook to this heading and show the code with its result:"; echo; echo "    $3"; echo
  echo "Keep the address bar visible. Long result? Take two screenshots."
  if [ "$TEST" = 1 ]; then echo "page answer: $(curl -s -L -o /dev/null -w '%{http_code}' "http://localhost:8899/notebooks/notebooks/$2.ipynb?token=$TOKEN")"
  elif [ "$OPEN_NB" != "$2" ]; then
    wait_enter ">>> Press Enter to open the notebook "; open -a "Google Chrome" "http://localhost:8899/notebooks/notebooks/$2.ipynb"; fi
  OPEN_NB="$2"
  take "$1" "$2: $3"
}

wait_port() { for _ in $(seq 60); do curl -s -o /dev/null "http://localhost:$1" && return 0; sleep 1; done; echo "Nothing answers on port $1. See $2"; return 1; }

notebook_server() {
  [ -n "$TOKEN" ] && return
  TOKEN=$(openssl rand -hex 16)
  echo "Starting Jupyter ..."
  JUPYTER_TOKEN="$TOKEN" jupyter notebook --no-browser --port 8899 --ServerApp.port_retries=0 > "$WORK/jupyter.log" 2>&1 &
  HELPERS="$HELPERS $!"; disown
  wait_port 8899 "$WORK/jupyter.log"
  if [ "$TEST" != 1 ]; then
    open -a "Google Chrome" "http://localhost:8899/tree?token=$TOKEN"
    wait_enter ">>> Jupyter opened in Chrome. No screenshot yet. When you see the file list, press Enter "
  fi
}

Q() { awk -v want=" $1 " -v max="$2" '/^([0-9]+\.|Own) / { k = $1; sub(/\./, "", k); on = index(want, " " k " "); n = 0 } on && n++ < max' docs/bigquery_query_output.txt; }  # some query results

A() {  # Gradio page: step, model, port, what to type
  next "$1" "Web page of the $2 model: $4" || return
  if [ "$APP" != "$2" ]; then
    echo "Starting the $2 page, about 30 seconds ..."
    [ -n "$APP_PID" ] && kill "$APP_PID" 2>/dev/null
    python src/rating_apps.py "$2" > "$WORK/app_$2.log" 2>&1 &
    APP_PID=$!; disown; HELPERS="$HELPERS $APP_PID"; APP="$2"
    wait_port "$3" "$WORK/app_$2.log"
    [ "$TEST" = 1 ] || open -a "Google Chrome" "http://localhost:$3"
  fi
  head_line "$1" "Web page of the $2 model"
  echo "Page: http://localhost:$3"; [ "$TEST" = 1 ] && echo "page answer: $(curl -s -o /dev/null -w '%{http_code}' "http://localhost:$3")"
  echo; echo "On the page: $5, then click Submit. The screenshot must show the input and the answer."
  take "$1" "Web page of the $2 model: $4"
}

finish() {
  for p in $HELPERS; do kill "$p" 2>/dev/null; done
  if [ "$WE_STARTED_HDFS" = 1 ]; then echo "HDFS of this project is still running. To stop it: src/hdfs.sh stop"; fi
}

if [ "$LIST" = 0 ]; then
  trap finish EXIT; trap 'echo; echo "Stopped at screen $N. Continue with: ./shots.sh $N"; exit 1' INT
  if [ "$TEST" = 1 ]; then CODE=12
  else
    if [ "$TERM_PROGRAM" = vscode ]; then echo "Please use the Terminal app, not the terminal inside VS Code."; exit 1; fi
    clear
    echo "Before you start:"
    echo "  1. Make this Terminal window full screen size, but keep the clock at the top visible"
    echo "     (hold Option and click the green button; do not use the full-screen mode that hides the menu bar)."
    echo "  2. Screenshot keys: Cmd+Shift+3 (Mac) or Win+PrtScn (Windows). Never crop or edit the pictures."
    echo "  3. To stop: Ctrl+C. To continue later: ./shots.sh and the screen number."
    echo
    read -r -p "Your part code [12]: " CODE < /dev/tty; CODE="${CODE:-12}"
  fi
  if ! nc -z localhost 9100 2>/dev/null; then echo "Starting HDFS, about a minute ..."; src/hdfs.sh start > "$WORK/hdfs.log" 2>&1; WE_STARTED_HDFS=1; fi
  ALL=$("$0" list | wc -l | tr -d ' ')
fi

D=/user/dua/airbnb
REPO=https://github.com/duabinteirfan/edinburgh-airbnb-price-and-review-analytics
GC=https://console.cloud.google.com
PBI=https://app.powerbi.com/groups/me/reports/31f9cce5-2718-4a0d-a659-645152967910

# ---------- Part 1
T 1.3 "Username, Java, Hadoop and Python" 'whoami; java -version; hadoop version | head -1; python --version; python -c "import pyspark; print(\"PySpark\", pyspark.__version__)"'
T 1.4 "HDFS configuration files" 'grep -h "<name>" config/hadoop/core-site.xml config/hadoop/hdfs-site.xml'
T 1.4 "Hadoop processes and storage" 'pgrep -fl airbnb-hdfs/logs | grep -oE "^[0-9]+|[A-Za-z.]*NameNode$|[A-Za-z.]*DataNode$" | paste - -; hdfs dfsadmin -report | grep -E "Name:|Capacity|Used|Live"'
P 1.4 "NameNode page" http://localhost:9970/dfshealth.html "the start time and the version, near the top"
T 1.5 "HDFS: mkdir, put and ls" "hdfs dfs -mkdir -p $D/practice && hdfs dfs -put -f docs/data_dictionary.md $D/practice/ && hdfs dfs -ls -h $D/practice $D/raw"
T 1.5 "HDFS: cat, get and du" "hdfs dfs -cat $D/practice/data_dictionary.md | sed -n 1,4p; hdfs dfs -head $D/raw/listings.csv | head -2; hdfs dfs -get -f $D/practice/data_dictionary.md /tmp/from_hdfs.md && cmp docs/data_dictionary.md /tmp/from_hdfs.md && echo 'the copy is identical'; hdfs dfs -du -h $D"
T 1.5 "HDFS: fsck" "hdfs fsck $D/raw -files -blocks | grep -E '^/user|Status|Total (size|files|blocks)|replicated|Corrupt|Missing|HEALTHY'"
P 1.5 "HDFS file browser" "http://localhost:9970/explorer.html#$D" "the folders with their dates"
T 1.6 "Two sources of 500 rows (files, not Google Sheets)" 'wc -l data/sheets/*.csv; head -6 data/sheets/reviews_2025.csv'
NB 1.7 part1_eda_pyspark "1.7 Start EDA"
NB 1.8 part1_eda_pyspark "1.8 Profile the data"
NB 1.9 part1_eda_pyspark "1.9 Trends"
NB 1.10 part1_eda_pyspark "1.10 Load into Spark"
if next 1.10 "Spark test, with its application ID"; then
  head_line 1.10 "Spark test, with its application ID"; echo '$ python src/spark_page.py'
  rm -f "$WORK/pipe"; mkfifo "$WORK/pipe"; python src/spark_page.py < "$WORK/pipe" > "$WORK/spark.txt" 2>&1 & SPARK_PID=$!; HELPERS="$HELPERS $SPARK_PID"
  exec 9> "$WORK/pipe"
  for _ in $(seq 90); do grep -q "Listings read" "$WORK/spark.txt" && break; kill -0 "$SPARK_PID" 2>/dev/null || break; sleep 1; done
  grep -vE "$NOISE" "$WORK/spark.txt" | fit; SPARK_URL=$(sed -n 's/^Web page: //p' "$WORK/spark.txt")
  take 1.10 "Spark test, with its application ID"
fi
if [ -n "$SPARK_URL" ]; then P 1.10 "Spark web page" "$SPARK_URL/environment/" "the application ID (spark.app.id) and the address"; else
  if next 1.10 "Spark web page"; then echo "Go back one screen first: this page needs the Spark test. ./shots.sh $((N - 1))"; exit 1; fi; fi
[ -n "$SPARK_PID" ] && { echo >&9; exec 9>&-; wait "$SPARK_PID" 2>/dev/null; }
NB 1.11 part1_eda_pyspark "1.11 Explore and add columns"
NB 1.12 part1_eda_pyspark "1.12 Filter and group"
NB 1.13 part1_eda_pyspark "1.13 Clean data"
NB "Part 1 live" part1_eda_pyspark "Live challenge: pandas and PySpark must match"
# ---------- Part 2
NB 2.1 part2_analysis_sql "2.1 Split columns"
NB 2.2 part2_analysis_sql "2.2 Aggregate"
NB 2.3 part2_analysis_sql "2.3 Pivots and crosstabs"
NB 2.4 part2_analysis_sql "2.4 UDFs"
NB 2.5 part2_analysis_sql "2.5 SQL"
NB 2.6 part2_analysis_sql "2.6 Window functions"
NB 2.7 part2_analysis_sql "2.7 Joins"
NB 2.8 part2_analysis_sql "2.8 Review case study"
NB 2.9 part2_analysis_sql "2.9 Charts"
NB 2.10 part2_analysis_sql "2.10 Save and debug (the error and its fix)"
NB "Part 2 live" part2_analysis_sql "Live challenge: replace a UDF with built-in functions"
NB "Teacher change" sentiment_vs_rating "Correlation, and the five equal groups"
# ---------- Part 3
P 3.1 "Google Cloud project" "$GC/home/dashboard?project=$GOOGLE_CLOUD_PROJECT" "the project ID and Dua's Google account"
P 3.2 "Service account" "$GC/iam-admin/iam?project=$GOOGLE_CLOUD_PROJECT" "the service account and its BigQuery Admin role. Do not open or show any key"
T 3.3 "BigQuery: build, clean and load the tables, run 1" 'python src/bigquery_etl.py'
T 3.4 "BigQuery: run 2, the row counts must stay the same" 'python src/bigquery_etl.py'
P 3.2 "BigQuery datasets and tables" "$GC/bigquery?project=$GOOGLE_CLOUD_PROJECT" "sales_dw and survey opened on the left, with one table selected"
P 3.4 "BigQuery job history" "$GC/bigquery?project=$GOOGLE_CLOUD_PROJECT&page=jobs" "project history with job IDs. If the page is empty, open Job history at the bottom"
T 3.8 "Taxi queries 1 to 4 with job IDs" 'python src/run_bigquery_sql.py > /dev/null; Q "1 2 3 4" 6'
T 3.9 "Taxi queries 5 to 7 with job IDs" 'Q "5 6 7" 8'
T 3.10 "Taxi queries 8 to 10 and our own query" 'Q "8 9 10 Own" 7; tail -1 docs/bigquery_query_output.txt'
# ---------- Part 4
NB 4.1 part4_models "4.1 Prepare the data"
NB 4.2 part4_models "4.2 Pipeline"
NB 4.3 part4_models "4.3 Evaluate and tune"
NB 4.4 part4_models "4.4 Save, reload and predict a new case"
T 4.4 "Saved models in HDFS" "hdfs dfs -ls $D/models; hdfs dfs -ls $D/models/price/stages"
NB "Teacher change" part4_models "Instructor change: results by room type and by neighbourhood"
NB 4.5 part4_models "4.5 Rating class: logistic regression"
NB "4.6 and 4.7" part4_models "4.6 and 4.7 Evaluate both models"
NB 6.4 part4_models "6.4 Rating model by room type and neighbourhood"
NB "Part 4 live" part4_models "Live challenge: remove the top 3 features"
A 4.8 logistic 7871 "valid input" "choose a neighbourhood, a room type and a property type"
A 4.8 logistic 7871 "wrong input" "change Guests to 40"
A 4.8 forest 7872 "valid input" "choose a neighbourhood, a room type and a property type"
A 4.8 forest 7872 "wrong input" "change Guests to 40"
[ -n "$APP_PID" ] && kill "$APP_PID" 2>/dev/null
# ---------- Part 5
STAMP=shots_$(date +%H%M%S)
T 5.1 "Split the 2025 reviews into 24 files" "tail -13 src/stream_copy.sh; python src/stream_prepare.py; hdfs dfs -ls $D/stream/in | tail -8"
T 5.2 "Read the stream (last batch shown)" "python src/stream_run.py console --once --checkpoint ${STAMP}_console | tail -9; grep -A5 'SCHEMA =' src/stream_run.py"
T 5.3 "Totals by week, update mode (last batches shown)" "python src/stream_run.py update --once --checkpoint ${STAMP}_update | tail -24"
T 5.3 "Totals by week, append mode (last batches shown)" "python src/stream_run.py append --once --checkpoint ${STAMP}_append | tail -24"
T 5.4 "Restart: the saved totals stay the same" 'grep "saved rows" docs/streaming_output.txt; echo; echo "Now, after one more restart:"; python src/stream_run.py store --once'
T 5.5 "Predict a price for arriving reviews (last batch shown)" "python src/stream_run.py predict --once --checkpoint ${STAMP}_predict | tail -13"
# ---------- Part 6
NB 6.1 part6_quality_privacy "6.1 Rules and how many rows break each one"
NB 6.2 part6_quality_privacy "6.2 Test the rules with known errors"
NB 6.3 part6_quality_privacy "6.3 Protect personal data"
NB "Part 6 live" part6_quality_privacy "Live challenge: add a rule for a new problem"
T 6.5 "Access control: guest is refused" 'src/access_control.sh'
# ---------- Part 7
P 7.4 "Power BI: Overview" "$PBI/2ce07fed4a49990a70aa" "the whole page and the part code"
P 7.5 "Power BI: Overview with Private room selected" "$PBI/2ce07fed4a49990a70aa" "room_type set to Private room, median price 124"
P 7.5 "Power BI: Prices and model" "$PBI/2896a176718502cbc8cd" "the whole page (click Clear all slicers first)"
P 7.5 "Power BI: Reviews and ratings" "$PBI/13a463c293db16cc9e77" "the whole page"
P 7.5 "Power BI: Money in detail" "$PBI/f7984f5d25d5a7974371" "the whole page"
P 7.8 "Power BI: YouTube" "$PBI/fe272bf6326531bc400a" "the whole page"
P 7.3 "Power BI: Visual gallery" "$PBI/c99ad07ddaa92db055dc" "the whole page"
P 7.8 "Power BI: Word cloud" "$PBI/82f42c3b99dda2d11278" "the whole page"
T 7.7 "YouTube snapshot files" 'ls -l data/youtube; python -c "import pandas as pd; v=pd.read_csv(\"data/youtube/videos_2026-12-29.csv\"); print(v[[\"link\",\"viewCount\",\"likeCount\",\"commentCount\"]].to_string())"'
T 7.8 "20 labelled comments against TextBlob (labels made by AI)" 'python src/check_sentiment_labels.py claude_label'
# ---------- Part 8
T 8.5 "Submitted files" 'git ls-files | grep -vE "\.csv$" | head -60 | column -c 140'
T 8.5 "Git commit history" 'git log --format="%h  %ad  %an  %s" --date=format:"%d %b %H:%M"'
P 8.5 "GitHub: files" "$REPO" "the file list and Dua's account picture"
P 8.5 "GitHub: commits" "$REPO/commits/main" "the commit dates"
[ "$LIST" = 1 ] || echo "All screens are done. Tell Claude: done"
