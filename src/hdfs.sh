#!/bin/bash
# Part code: 12
# Start, stop or check HDFS.  Usage: src/hdfs.sh start|stop|status
source "$(dirname "$0")/../config/env.sh"
case "$1" in
  start)
    # Format only when there is no NameNode yet: formatting again would erase the data.
    [ -d "$HOME/airbnb-hdfs/namenode/current" ] || hdfs namenode -format -nonInteractive >/dev/null 2>&1
    for d in namenode datanode secondarynamenode; do hdfs --daemon start $d; done
    until hdfs dfsadmin -safemode wait 2>/dev/null; do sleep 2; done ;;
  stop) for d in secondarynamenode datanode namenode; do hdfs --daemon stop $d; done ;;
  status) jps; hdfs dfsadmin -report | head -20 ;;
  *) echo "usage: $0 start|stop|status"; exit 1 ;;
esac
