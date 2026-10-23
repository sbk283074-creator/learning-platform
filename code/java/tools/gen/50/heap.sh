echo "--- the ceiling you name ---"
java -Xmx1g -cp out Runner heap

echo "--- and a smaller one ---"
java -Xmx256m -cp out Runner heap

echo "--- and the one you get by saying nothing ---"
java -cp out Runner heap
