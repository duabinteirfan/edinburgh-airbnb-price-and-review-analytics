# Source this file before running anything:  source config/env.sh
# BDA_HOME is where Java 11, Hadoop 3.4.1 and the Python venv are installed.
export BDA_HOME="${BDA_HOME:-$HOME/bda}"
if [ -d "$BDA_HOME/jdk-11/Contents/Home" ]; then
  export JAVA_HOME="$BDA_HOME/jdk-11/Contents/Home"      # macOS
else
  export JAVA_HOME="${JAVA_HOME:-/usr/lib/jvm/java-11-openjdk-amd64}"  # Ubuntu
fi
export HADOOP_HOME="$BDA_HOME/hadoop"
_here="$(cd "$(dirname "${BASH_SOURCE[0]:-${(%):-%x}}")" && pwd)"
# Hadoop's scripts break on paths with spaces, so the config is copied to a safe path.
export HADOOP_CONF_DIR="$HOME/airbnb-hdfs/conf"
mkdir -p "$HADOOP_CONF_DIR" "$HOME/airbnb-hdfs/logs"
cp "$HADOOP_HOME"/etc/hadoop/{log4j.properties,hadoop-policy.xml} "$HADOOP_CONF_DIR"/
cp "$_here"/hadoop/*.xml "$HADOOP_CONF_DIR"/
echo "export JAVA_HOME=\"$JAVA_HOME\"" > "$HADOOP_CONF_DIR/hadoop-env.sh"
export HADOOP_LOG_DIR="$HOME/airbnb-hdfs/logs"
export HADOOP_PID_DIR="$HOME/airbnb-hdfs"
export PATH="$BDA_HOME/venv/bin:$JAVA_HOME/bin:$HADOOP_HOME/bin:$PATH"
export PYSPARK_PYTHON="$BDA_HOME/venv/bin/python"
export PYSPARK_DRIVER_PYTHON="$BDA_HOME/venv/bin/python"
export PROJECT_DIR="$(dirname "$_here")"
