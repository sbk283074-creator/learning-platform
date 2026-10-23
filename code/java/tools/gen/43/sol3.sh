cat > Landing.java <<'EOF'
public class Landing {
    public static void main(String[] args) {
        World world = World.of(
                "######",
                "#....#",
                "#....#",
                "#....#",
                "#....#",
                "######");

        Box player = new Box(1, 1, 2, 2);
        int gravity = 0;
        for (int frame = 0; frame < 8; frame++) {
            gravity = Math.min(gravity + 1, 3);
            int moved = world.moveY(player, gravity);
            if (moved < gravity) {
                gravity = 0;
            }
            System.out.println("frame " + frame + "  fell " + moved
                    + ", at " + player
                    + ", on ground " + world.onGround(player));
        }
        System.out.println();
        System.out.println("speed is reset when the fall is interrupted, so the");
        System.out.println("next frame starts from zero instead of from full speed");
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Landing.java
java -cp out Landing
