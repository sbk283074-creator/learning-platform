echo "--- interpreted only: the same number every time ---"
java -Xint -cp out Runner depth

echo "--- compiled ahead of time: a different number, also every time ---"
java -Xcomp -cp out Runner depth

echo "--- and the same method three times in one process ---"
java -cp out Runner warm
