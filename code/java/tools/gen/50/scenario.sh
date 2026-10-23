echo "--- the same two payloads, on a small heap ---"
java -Xmx64m -cp out Runner pinned

echo "--- and on a large one ---"
java -Xmx4g -cp out Runner pinned
