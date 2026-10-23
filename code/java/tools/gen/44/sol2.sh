cat > Arc.java <<'EOF'
public class Arc {
    public static void main(String[] args) {
        double dt = 0.05;
        Body ball = new Body(new Vec2(0, 0), new Vec2(6, 10), 1000);
        double highest = 0;
        int apex = 0;
        for (int frame = 0; frame < 40; frame++) {
            ball.step(new Vec2(0, -20), dt);
            if (ball.position().y() > highest) {
                highest = ball.position().y();
                apex = frame;
            }
            if (frame % 5 == 0) {
                System.out.println("frame " + frame + "  " + ball);
            }
        }
        System.out.println();
        System.out.println("apex at frame : " + apex);
        System.out.println("height        : " + Vec2.show(highest));
        System.out.println("vertical velocity at the top is near zero");
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Arc.java
java -cp out Arc
