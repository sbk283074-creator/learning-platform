cat > Springs.java <<'EOF'
public class Springs {
    private static final double DT = 0.1;

    public static void main(String[] args) {
        System.out.println("--- semi-implicit: velocity first, then position ---");
        System.out.println(run(false));
        System.out.println();
        System.out.println("--- explicit: position first, then velocity ---");
        System.out.println(run(true));
        System.out.println();
        System.out.println("the spring started with energy 0.5 and should keep it");
    }

    static String run(boolean explicit) {
        double x = 1.0;
        double v = 0.0;
        StringBuilder out = new StringBuilder();
        for (int step = 0; step <= 100; step++) {
            if (step % 25 == 0) {
                out.append("step ").append(step)
                        .append("  x ").append(Vec2.show(x))
                        .append("  v ").append(Vec2.show(v))
                        .append("  energy ").append(Vec2.show(0.5 * v * v + 0.5 * x * x))
                        .append("\n");
            }
            double a = -x;
            if (explicit) {
                x = x + v * DT;
                v = v + a * DT;
            } else {
                v = v + a * DT;
                x = x + v * DT;
            }
        }
        return out.toString().trim();
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Springs.java
java -cp out Springs
