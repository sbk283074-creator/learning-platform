cat > Joined.java <<'EOF'
public class Joined {
    static String one(String name, int count) {
        return name + " x" + count;
    }
}
EOF
rm -rf r8 r21
mkdir -p r8 r21
javac -Xlint:all,-options -Werror --release 8 -d r8 Joined.java
javac -Xlint:all -Werror --release 21 -d r21 Joined.java

echo "--- --release 8: a StringBuilder, assembled at the call site ---"
javap -c -p -cp r8 Joined | sed -n '/static java.lang.String one/,/^$/p'

echo "--- --release 21: one call site, and the recipe is in the pool ---"
javap -c -p -cp r21 Joined | sed -n '/static java.lang.String one/,/^$/p'
