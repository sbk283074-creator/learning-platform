javac -Xlint:all -Werror -d out Main.java Banner.java Version.java
echo "--- the class files, away from the sources ---"
ls out | sort
echo "--- the sources, untouched ---"
ls *.java | sort
echo "--- running from the output directory ---"
java -cp out Main
echo "--- and without -d, javac writes beside every source ---"
rm -rf out
javac -Xlint:all -Werror Main.java Banner.java Version.java
ls *.class | sort
