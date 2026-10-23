cat > Bounce.java <<'EOF'
public class Bounce {
    public static void main(String[] args) {
        double dt = 0.05;
        double restitution = 0.6;
        Body ball = new Body(new Vec2(0, 10), Vec2.ZERO, 1000);
        int bounces = 0;

        for (int frame = 0; frame < 200 && bounces < 4; frame++) {
            ball.step(new Vec2(0, -20), dt);
            if (ball.position().y() < 0 && ball.velocity().y() < 0) {
                bounces++;
                Vec2 p = ball.position();
                Vec2 v = ball.velocity();
                System.out.println("bounce " + bounces + " at frame " + frame
                        + ", impact speed " + Vec2.show(-v.y()));
                ball.stop();
                ball.step(new Vec2(0, 0), dt);
                ball = new Body(new Vec2(p.x(), 0),
                        new Vec2(v.x(), -v.y() * restitution), 1000);
                if (Math.abs(-v.y() * restitution) < 0.5) {
                    System.out.println("the bounce is too small to matter");
                    break;
                }
            }
        }
        System.out.println("bounces : " + bounces);
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Bounce.java
java -cp out Bounce
