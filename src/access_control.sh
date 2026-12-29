#!/bin/bash
# Part code: 12
# Step 6.5: only the owner may open the raw data. Test it as another user, "guest".
source "$(dirname "$0")/../config/env.sh"
D=/user/dua/airbnb/raw
hdfs dfs -chmod -R 700 $D 2>/dev/null
echo "\$ hdfs dfs -ls /user/dua/airbnb"; hdfs dfs -ls /user/dua/airbnb 2>/dev/null
echo; echo "\$ HADOOP_USER_NAME=guest hdfs dfs -ls $D"
HADOOP_USER_NAME=guest hdfs dfs -ls $D 2>&1 | grep -v NativeCodeLoader
echo; echo "Why this is not real security: with simple authentication, HDFS believes whatever"
echo "user name the client sends. Anyone could set HADOOP_USER_NAME to the owner's name."
echo "Real protection needs Kerberos."
