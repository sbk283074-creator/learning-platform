flags() {
  java -Xmx"$1" -XX:+PrintFlagsFinal -version 2>/dev/null \
    | grep -E "$2" | awk '{ print $1, $2, $3, $4 }'
}

echo "--- the collector this JDK picks ---"
flags 256m " UseG1GC "

echo "--- and the numbers it is tuned with ---"
flags 256m " (MaxTenuringThreshold|NewRatio|SurvivorRatio|SoftRefLRUPolicyMSPerMB) "
