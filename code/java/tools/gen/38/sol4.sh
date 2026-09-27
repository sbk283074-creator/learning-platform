mkdir -p lib
javac -Xlint:all -Werror -d out App.java Version.java
jar --create --file lib/app.jar --main-class App -C out .

echo "--- the image that is missing java.xml ---"
jlink --module-path "$JAVA_HOME/jmods" --add-modules java.base --output broken
broken/bin/java -jar lib/app.jar 2> e.txt
echo "exit status : $?"
grep -o 'NoClassDefFoundError: .*' e.txt

echo "--- the fix is one module, and jdeps knew all along ---"
echo "needed  : $(jdeps --print-module-deps lib/app.jar)"
jlink --module-path "$JAVA_HOME/jmods" --add-modules java.base,java.xml --output fixed
fixed/bin/java -jar lib/app.jar
echo "--- and the check that would have caught it before it shipped ---"
echo "in image : $(fixed/bin/java --list-modules | cut -d@ -f1 | sort | paste -sd, -)"
