cat > Slide.java <<'EOF'
public class Slide {
    public static void main(String[] args) {
        World world = World.of(
                "########",
                "#..#...#",
                "#..#...#",
                "#......#",
                "#......#",
                "########");

        Box player = new Box(1, 1, 2, 2);
        System.out.println("start " + player + ", moving (+1,+1) every frame");

        for (int frame = 0; frame < 4; frame++) {
            int dx = world.moveX(player, 1);
            int dy = world.moveY(player, 1);
            System.out.println("frame " + frame + "  x moved " + dx
                    + ", y moved " + dy + ", at " + player);
        }
        System.out.println();
        System.out.println("x was blocked by the wall, y kept going: the box");
        System.out.println("slid down the wall instead of sticking to it");
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Slide.java
java -cp out Slide
