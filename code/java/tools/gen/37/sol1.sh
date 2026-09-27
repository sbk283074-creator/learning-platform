rm -rf build
javac -Xlint:all -Werror -d build Main.java Banner.java Version.java
echo "--- build/ ---"
ls build | sort
echo "--- run it from the output directory ---"
java -cp build Main
echo "--- then package it and run it the way a user would ---"
jar --create --file app.jar --main-class Main -C build .
java -jar app.jar
