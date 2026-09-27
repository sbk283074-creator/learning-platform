rm -rf out ex
javac -Xlint:all -Werror -d out Main.java Banner.java Version.java

jar --create --file bulletin.jar --main-class Main -C out .
echo "--- java -jar: the manifest says where to start ---"
java -jar bulletin.jar
echo "--- what is inside ---"
jar --list --file bulletin.jar | sort
echo "--- the manifest ---"
mkdir ex
cd ex
jar --extract --file ../bulletin.jar
grep '^Main-Class' META-INF/MANIFEST.MF
cd ..
echo "--- the same classes, but no --main-class ---"
jar --create --file plain.jar -C out .
java -jar plain.jar 2>&1
echo "exit status : $?"
echo "--- which the classpath form has no trouble with ---"
java -cp plain.jar Main
