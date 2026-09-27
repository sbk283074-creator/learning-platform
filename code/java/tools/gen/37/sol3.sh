rm -rf oc
javac -Xlint:all -Werror -d oc Main.java Banner.java Version.java
jar --create --file nomain.jar -C oc .

echo "--- java -jar with no Main-Class ---"
java -jar nomain.jar 2>&1
echo "exit status : $?"

echo "--- the two ways to start it anyway ---"
java -cp nomain.jar Main
echo "--- and writing the manifest by hand ---"
printf '%s\n' 'Main-Class: Main' > mf.txt
jar --create --file fixed.jar --manifest mf.txt -C oc .
java -jar fixed.jar
