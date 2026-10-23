mkdir -p lib
javac -Xlint:all -Werror -d out App.java Version.java
jar --create --file lib/app.jar --main-class App -C out .

MODULES=$(jdeps --print-module-deps lib/app.jar)
echo "modules to include : $MODULES"

jlink --module-path "$JAVA_HOME/jmods" --add-modules "$MODULES" \
      --strip-debug --no-header-files --no-man-pages --output rt

echo "--- the runtime image ---"
ls rt/bin | sort
echo "--- how much of the JDK it carries ---"
echo "modules in the whole JDK : $(java --list-modules | grep -c .)"
echo "modules in this image    : $(rt/bin/java --list-modules | grep -c .)"
echo "--- and it runs the program, with no JDK installed anywhere ---"
rt/bin/java -jar lib/app.jar
