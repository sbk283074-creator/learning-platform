cat > Cycle.java <<'EOF'
public class Cycle {
    public static void main(String[] args) {
        Anim walk = new Anim(4, 125, Anim.Mode.LOOP);
        int[] seen = new int[4];
        for (int tick = 0; tick < 40; tick++) {
            walk.advance(16);
            seen[walk.index()]++;
        }
        System.out.println("40 ticks of 16 ms at 125 ms per frame");
        for (int frame = 0; frame < 4; frame++) {
            System.out.println("frame " + frame + " shown for " + seen[frame] + " tick(s)");
        }
        System.out.println("total steps taken : " + (40 * 16) / 125);
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Cycle.java
java -cp out Cycle
