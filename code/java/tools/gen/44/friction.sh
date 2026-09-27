cat > Friction.java <<'EOF'
public class Friction {
    private static final double DT = 0.05;

    public static void main(String[] args) {
        System.out.println("--- proportional drag, 0.99 per frame ---");
        Body sliding = new Body(Vec2.ZERO, new Vec2(20, 0), 1000);
        for (int frame = 0; frame <= 60; frame++) {
            if (frame % 15 == 0) {
                System.out.println("frame " + frame + "  speed "
                        + Vec2.show(sliding.speed()));
            }
            sliding.step(Vec2.ZERO, DT);
            sliding.damp(0.99);
        }
        System.out.println("it slows but never stops");

        System.out.println();
        System.out.println("--- the same drag with a floor ---");
        Body stopping = new Body(Vec2.ZERO, new Vec2(20, 0), 1000);
        int stopped = -1;
        for (int frame = 0; frame <= 300; frame++) {
            stopping.step(Vec2.ZERO, DT);
            stopping.damp(0.99);
            if (stopping.speed() < 0.1) {
                stopping.stop();
                stopped = frame;
                break;
            }
        }
        System.out.println("stopped at frame : " + stopped);
        System.out.println("speed now        : " + Vec2.show(stopping.speed()));
        System.out.println("a threshold is the only way a body ever comes to rest");
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Friction.java
java -cp out Friction
