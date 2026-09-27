jar --create --file bulletin.jar --main-class Bulletin -C out .
echo "--- what is in the jar ---"
jar --list --file bulletin.jar | sort
echo "--- what it needs from the JDK ---"
jdeps --print-module-deps bulletin.jar
echo "--- a runtime image containing exactly that ---"
jlink --module-path "$JAVA_HOME/jmods" \
      --add-modules "$(jdeps --print-module-deps bulletin.jar)" \
      --strip-debug --no-man-pages --output rt
echo "modules in the image : $(rt/bin/java --list-modules | grep -c .)"
echo "--- and the service runs from the image, with no JDK installed ---"
rt/bin/java -jar bulletin.jar | tail -3
