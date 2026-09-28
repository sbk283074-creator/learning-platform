cat > Concat.java <<'EOF'
public class Concat {
    static String one(String name, int count) {
        return name + " x" + count;
    }

    static String many(String[] names) {
        String out = "";
        for (String name : names) {
            out += name;
        }
        return out;
    }
}
EOF
javac -Xlint:all -Werror --release 21 -d out Concat.java

echo "--- a + chain is one call site, and a + inside a loop is one call site per pass ---"
javap -c -p -cp out Concat | sed -n '/static java.lang.String one/,$p'

echo "--- how many concat call sites there are ---"
javap -c -p -cp out Concat | grep -c makeConcatWithConstants

echo "--- the literal parts are stored as a recipe, and u0001 marks an argument ---"
javap -v -cp out Concat | grep "u0001"
