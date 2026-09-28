mkdir -p lib
jar --create --file lib/tools.jar -C out .

echo "--- the dependency tools read the jar, not the source ---"
jdeps -s lib/tools.jar

echo "--- what is inside it ---"
jar --list --file lib/tools.jar | sort

echo "--- the module tools refuse a class in the unnamed package ---"
jar --describe-module --file lib/tools.jar 2>&1

echo "--- the public surface, with no -c: what a caller sees ---"
javap -cp out Point
