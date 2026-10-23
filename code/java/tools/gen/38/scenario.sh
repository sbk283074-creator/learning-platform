mkdir -p lib
javac -Xlint:all -Werror -d out App.java Version.java
jar --create --file lib/app.jar --main-class App -C out .

echo "--- an image built from a guess ---"
jlink --module-path "$JAVA_HOME/jmods" --add-modules java.base --output wrong
echo "modules in the image : $(wrong/bin/java --list-modules | grep -c .)"
echo "--- it starts, and dies at the first line that touches XML ---"
wrong/bin/java -jar lib/app.jar 2> err.txt
echo "exit status : $?"
grep -o 'NoClassDefFoundError: .*' err.txt

echo "--- an image built from what jdeps actually asked for ---"
jlink --module-path "$JAVA_HOME/jmods" \
      --add-modules "$(jdeps --print-module-deps lib/app.jar)" --output right
echo "modules in the image : $(right/bin/java --list-modules | grep -c .)"
right/bin/java -jar lib/app.jar

echo "--- and the one-line check that belongs in CI ---"
echo "required : $(jdeps --print-module-deps lib/app.jar)"
echo "in image : $(right/bin/java --list-modules | cut -d@ -f1 | sort | paste -sd, -)"
