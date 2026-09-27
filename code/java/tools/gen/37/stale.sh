mkdir -p src

cat > src/Lib.java <<'EOF'
public class Lib {
    public static String tag() {
        return "lib-a";
    }
}
EOF

cat > src/Caller.java <<'EOF'
public class Caller {
    public static void main(String[] args) {
        System.out.println("resolved : " + Lib.tag());
    }
}
EOF

javac -Xlint:all -Werror -d so src/Lib.java src/Caller.java
java -cp so Caller

echo "--- Lib changes, and only Lib is recompiled ---"
cat > src/Lib.java <<'EOF'
public class Lib {
    public static String name() {
        return "lib-b";
    }
}
EOF
javac -Xlint:all -Werror -d so src/Lib.java

echo "--- Caller is a stale artifact and still points at the old method ---"
java -cp so Caller 2> err.txt
echo "exit status : $?"
head -1 err.txt

echo "--- a clean rebuild refuses to produce it at all ---"
rm -rf clean
javac -Xlint:all -Werror -d clean src/Lib.java src/Caller.java 2> cerr.txt
echo "exit status : $?"
grep 'error:' cerr.txt
