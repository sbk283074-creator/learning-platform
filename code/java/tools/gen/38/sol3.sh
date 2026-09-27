mkdir -p lib
javac -Xlint:all -Werror -d out App.java Version.java
jar --create --file lib/app.jar --main-class App -C out .
jlink --module-path "$JAVA_HOME/jmods" \
      --add-modules "$(jdeps --print-module-deps lib/app.jar)" --output rt

jpackage --type app-image --name Bulletin --input lib \
         --main-jar app.jar --main-class App --runtime-image rt --dest dist

echo "--- the layout ---"
find dist -maxdepth 3 -name '*.jar' -o -maxdepth 3 -name 'Bulletin' | sort
echo "--- what the launcher was told ---"
grep '^app\.' dist/Bulletin.app/Contents/app/Bulletin.cfg
echo "--- and it runs without java on PATH ---"
env -u JAVA_HOME dist/Bulletin.app/Contents/MacOS/Bulletin
