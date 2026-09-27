mkdir -p lib
javac -Xlint:all -Werror -d out App.java Version.java
jar --create --file lib/app.jar --main-class App -C out .

jlink --module-path "$JAVA_HOME/jmods" \
      --add-modules "$(jdeps --print-module-deps lib/app.jar)" \
      --strip-debug --no-header-files --no-man-pages --output rt

jpackage --type app-image --name Bulletin --input lib \
         --main-jar app.jar --main-class App --runtime-image rt --dest dist

echo "--- what jpackage produced ---"
find dist -maxdepth 2 | sort
echo "--- the launcher configuration it wrote ---"
grep '^app\.' dist/Bulletin.app/Contents/app/Bulletin.cfg
echo "--- the jar, copied in, not referenced ---"
ls dist/Bulletin.app/Contents/app | sort
echo "--- and the launcher runs ---"
dist/Bulletin.app/Contents/MacOS/Bulletin
