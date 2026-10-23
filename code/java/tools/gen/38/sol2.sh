mkdir -p lib
javac -Xlint:all -Werror -d out App.java Version.java
jar --create --file lib/app.jar --main-class App -C out .

jlink --module-path "$JAVA_HOME/jmods" \
      --add-modules "$(jdeps --print-module-deps lib/app.jar)" --output minimal
echo "modules in the trimmed image : $(minimal/bin/java --list-modules | grep -c .)"

jlink --module-path "$JAVA_HOME/jmods" --add-modules ALL-MODULE-PATH --output maximal
echo "modules in the full image    : $(maximal/bin/java --list-modules | grep -c .)"

echo "--- both run the program; only one of them fits in a container ---"
minimal/bin/java -jar lib/app.jar
echo "--- and the trimmed one is the one you can reason about ---"
minimal/bin/java --list-modules | cut -d@ -f1 | sort
