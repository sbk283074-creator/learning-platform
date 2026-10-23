mkdir -p lib
javac -Xlint:all -Werror -d out App.java Version.java
jar --create --file lib/app.jar --main-class App -C out .

echo "--- jlink takes module names, and a name it does not know is fatal ---"
jlink --module-path "$JAVA_HOME/jmods" --add-modules java.base,com.example.nope \
      --output bad 2> e.txt
echo "exit status : $?"
head -2 e.txt

echo "--- how many modules there are to choose from ---"
echo "modules in the JDK : $(java --list-modules | grep -c .)"
echo "modules needed     : $(jdeps --print-module-deps lib/app.jar)"

echo "--- java.xml drags in what java.xml needs, not only what you listed ---"
jlink --module-path "$JAVA_HOME/jmods" --add-modules java.xml --output xrt
xrt/bin/java --list-modules | cut -d@ -f1 | sort
