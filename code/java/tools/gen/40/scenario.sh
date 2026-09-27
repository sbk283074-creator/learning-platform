cat > Spiral.java <<'EOF'
public class Spiral {
    public static void main(String[] args) {
        Loop loop = new Loop();

        System.out.println("--- ten healthy frames ---");
        for (int frame = 0; frame < 10; frame++) {
            loop.advance(16, 40);
        }
        System.out.println("steps so far : " + loop.steps());

        System.out.println("--- then a two-second stall ---");
        System.out.println("steps taken  : " + loop.advance(2000, 40));
        System.out.println("alpha after  : " + loop.alphaPercent() + "%");
        System.out.println("clamped      : " + loop.clamped() + " time(s)");

        System.out.println("--- and the next frame is ordinary again ---");
        System.out.println("steps taken  : " + loop.advance(16, 40));
        System.out.println("the backlog was dropped, not deferred");

        System.out.println();
        Loop unguarded = new Loop();
        System.out.println("the same stall with a cap of 5 : "
                + unguarded.advance(2000, 5) + " steps");
        System.out.println("the game gives up sooner and stays responsive");
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Spiral.java
java -cp out Spiral
