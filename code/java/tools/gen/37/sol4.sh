mkdir -p s

cat > s/Calc.java <<'EOF'
public class Calc {
    public static int apply(int n) {
        return n * 2;
    }
}
EOF

cat > s/App.java <<'EOF'
public class App {
    public static void main(String[] args) {
        System.out.println("result : " + Calc.apply(21));
    }
}
EOF

javac -Xlint:all -Werror -d so s/Calc.java s/App.java
java -cp so App

echo "--- Calc gains a parameter, and only Calc is rebuilt ---"
cat > s/Calc.java <<'EOF'
public class Calc {
    public static int apply(int n, int scale) {
        return n * scale;
    }
}
EOF
javac -Xlint:all -Werror -d so s/Calc.java

echo "--- App was never recompiled, so its call site is a lie ---"
java -cp so App 2> e.txt
echo "exit status : $?"
head -1 e.txt

echo "--- the fix is to delete the output directory, not to patch it ---"
rm -rf so2
javac -Xlint:all -Werror -d so2 s/Calc.java s/App.java 2> c.txt
echo "exit status : $?"
grep 'error:' c.txt
