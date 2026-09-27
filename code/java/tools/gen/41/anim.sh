cat > Animation.java <<'EOF'
public class Animation {
    public static void main(String[] args) {
        System.out.println("--- loop, four frames, 200 ms each ---");
        Anim loop = new Anim(4, 200, Anim.Mode.LOOP);
        for (int tick = 0; tick < 10; tick++) {
            loop.advance(100);
            System.out.println("tick " + tick + "  frame " + loop.index());
        }

        System.out.println();
        System.out.println("--- ping-pong, four frames, 100 ms each ---");
        Anim swing = new Anim(4, 100, Anim.Mode.PING_PONG);
        for (int tick = 0; tick < 10; tick++) {
            swing.advance(100);
            System.out.println("tick " + tick + "  frame " + swing.index());
        }

        System.out.println();
        System.out.println("--- once, three frames, 100 ms each ---");
        Anim boom = new Anim(3, 100, Anim.Mode.ONCE);
        for (int tick = 0; tick < 5; tick++) {
            boom.advance(100);
            System.out.println("tick " + tick + "  frame " + boom.index()
                    + "  done " + boom.done());
        }
        boom.advance(1000);
        System.out.println("after it ends   frame " + boom.index()
                + "  done " + boom.done());
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Animation.java
java -cp out Animation
