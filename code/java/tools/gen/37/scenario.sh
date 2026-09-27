rm -rf out part
javac -Xlint:all -Werror -d out Main.java Banner.java Version.java

echo "--- a jar built from two of the three class files ---"
mkdir part
cp out/Main.class out/Banner.class part/
jar --create --file partial.jar --main-class Main -C part .
jar --list --file partial.jar | sort

echo "--- it starts, and dies before the first line of output ---"
java -jar partial.jar 2> err.txt
echo "exit status : $?"
head -1 err.txt

echo "--- the same build with every class included ---"
jar --create --file full.jar --main-class Main -C out .
java -jar full.jar

echo "--- and the one-line check that would have caught it in CI ---"
echo "class files in the jar : $(jar --list --file full.jar | grep -c '\.class$')"
echo "class files expected   : 3"
