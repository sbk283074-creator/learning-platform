region() {
  java -Xmx"$1" -XX:+PrintFlagsFinal -version 2>/dev/null \
    | grep -E " G1HeapRegionSize " | awk '{ print $1, $2, $3, $4 }'
}

echo "--- the same flag, at two heap sizes ---"
region 256m
region 4g
