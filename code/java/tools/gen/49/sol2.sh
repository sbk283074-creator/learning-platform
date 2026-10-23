cat > Cleanup.java <<'EOF'
public class Cleanup {
    static int guarded(int n) {
        try {
            if (n < 0) {
                throw new IllegalArgumentException("negative");
            }
            return n * 2;
        } finally {
            System.out.println("releasing");
        }
    }
}
EOF
javac -Xlint:all -Werror --release 21 -d out Cleanup.java

echo "--- the finally body is compiled twice, once per path out of the try ---"
javap -c -p -cp out Cleanup | sed -n '/static int guarded/,/^$/p'

echo "--- how many times the finally body appears in the bytecode ---"
javap -c -p -cp out Cleanup | grep -c "PrintStream.println"
