mkdir -p lib
javac -Xlint:all -Werror -d out App.java Version.java
jar --create --file lib/app.jar --main-class App -C out .

echo "--- ask the jar, do not guess ---"
jdeps --print-module-deps lib/app.jar
jlink --module-path "$JAVA_HOME/jmods" \
      --add-modules "$(jdeps --print-module-deps lib/app.jar)" --output ship
echo "--- and run the jar with the image, not with the JDK ---"
ship/bin/java -jar lib/app.jar
echo "--- the image has no javac in it, by design ---"
echo "binaries in the image : $(ls ship/bin | paste -sd' ' -)"
