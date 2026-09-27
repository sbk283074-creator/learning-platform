cat > Tunnel.java <<'EOF'
public class Tunnel {
    private static final double DT = 0.05;

    public static void main(String[] args) {
        System.out.println("--- a fall of 40 units, sampled once per frame ---");
        Body fast = new Body(new Vec2(0, 40), Vec2.ZERO, 1000);
        int steps = 0;
        while (fast.position().y() > 0) {
            fast.step(new Vec2(0, -20), DT);
            steps++;
            if (steps > 200) {
                break;
            }
        }
        System.out.println("frames          : " + steps);
        System.out.println("ending y        : " + Vec2.show(fast.position().y()));
        System.out.println("speed on impact : " + Vec2.show(fast.speed()));
        System.out.println("units per frame : " + Vec2.show(fast.speed() * DT));

        System.out.println();
        System.out.println("--- the same fall with a speed cap of 30 ---");
        Body capped = new Body(new Vec2(0, 40), Vec2.ZERO, 30);
        int cappedSteps = 0;
        double furthest = 0;
        while (capped.position().y() > 0) {
            capped.step(new Vec2(0, -20), DT);
            furthest = Math.max(furthest, capped.speed() * DT);
            cappedSteps++;
            if (cappedSteps > 200) {
                break;
            }
        }
        System.out.println("frames          : " + cappedSteps);
        System.out.println("speed on impact : " + Vec2.show(capped.speed()));
        System.out.println("worst step      : " + Vec2.show(furthest) + " units");
        System.out.println();
        System.out.println("a step smaller than the thinnest wall cannot tunnel");
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Tunnel.java
java -cp out Tunnel
