echo "--- the stack has a size, and it is not -Xmx ---"
java -XX:+PrintFlagsFinal -version 2>/dev/null \
  | grep -E " (ThreadStackSize|MaxJavaStackTraceDepth) " | awk '{ print $1, $2, $3, $4 }'
