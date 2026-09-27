mkdir -p lib
javac -Xlint:all -Werror -d out App.java Version.java
jar --create --file lib/app.jar --main-class App -C out .

echo "--- what does this jar need from the JDK? ---"
jdeps -s lib/app.jar
echo "--- and as the exact string jlink wants ---"
jdeps --print-module-deps lib/app.jar
echo "--- the program, running on the JDK that built it ---"
java -jar lib/app.jar
echo "--- what is inside the jar ---"
jar --list --file lib/app.jar | sort
