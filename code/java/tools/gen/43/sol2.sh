cat > Walk.java <<'EOF'
public class Walk {
    public static void main(String[] args) {
        World world = World.of(
                "##########",
                "#........#",
                "#....#...#",
                "#....#...#",
                "#........#",
                "##########");

        Box player = new Box(1, 1, 2, 2);
        for (int frame = 0; frame < 6; frame++) {
            int moved = world.moveX(player, 2);
            System.out.println("frame " + frame + "  asked 2, moved " + moved
                    + ", at " + player);
            if (moved == 0) {
                System.out.println("blocked by the wall at x=5");
                break;
            }
        }
        System.out.println("final position : " + player);
        System.out.println("never inside a solid tile : " + !world.hits(player));
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Walk.java
java -cp out Walk
