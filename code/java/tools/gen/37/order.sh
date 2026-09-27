mkdir -p v1 v2

cat > v1/Lib.java <<'EOF'
public class Lib {
    public static String name() {
        return "lib-1.0";
    }
}
EOF

cat > v2/Lib.java <<'EOF'
public class Lib {
    public static String name() {
        return "lib-2.0";
    }
}
EOF

cat > Use.java <<'EOF'
public class Use {
    public static void main(String[] args) {
        System.out.println("resolved : " + Lib.name());
    }
}
EOF

javac -Xlint:all -Werror -d v1 v1/Lib.java
javac -Xlint:all -Werror -d v2 v2/Lib.java
javac -Xlint:all -Werror -cp v1 -d uv Use.java

echo "--- v1 only ---"
java -cp uv:v1 Use
echo "--- v2 only ---"
java -cp uv:v2 Use
echo "--- both on the classpath, v1 first ---"
java -cp v1:v2:uv Use
echo "--- both on the classpath, v2 first ---"
java -cp v2:v1:uv Use
