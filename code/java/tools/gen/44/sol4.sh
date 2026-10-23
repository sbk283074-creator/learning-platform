cat > Equal.java <<'EOF'
public class Equal {
    public static void main(String[] args) {
        double a = 0.1 + 0.2;
        double b = 0.3;
        System.out.println("0.1 + 0.2     : " + a);
        System.out.println("0.3           : " + b);
        System.out.println("equal         : " + (a == b));
        System.out.println("difference    : " + (a - b));
        System.out.println("within 1e-9   : " + (Math.abs(a - b) < 1e-9));

        System.out.println();
        System.out.println("--- a value accumulated a thousand times ---");
        double sum = 0;
        for (int i = 0; i < 1000; i++) {
            sum += 0.001;
        }
        System.out.println("sum           : " + sum);
        System.out.println("expected      : 1.0");
        System.out.println("equal         : " + (sum == 1.0));
        System.out.println("close enough  : " + (Math.abs(sum - 1.0) < 1e-9));
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Equal.java
java -cp out Equal
