cat > Tiles.java <<'EOF'
public class Tiles {
    public static void main(String[] args) {
        World world = World.of(
                "#####",
                "#...#",
                "#.#.#",
                "#...#",
                "#####");

        System.out.println("size      : " + world.width() + "x" + world.height());
        System.out.println("corners   : " + world.solidAt(0, 0)
                + " " + world.solidAt(4, 0)
                + " " + world.solidAt(0, 4)
                + " " + world.solidAt(4, 4));
        System.out.println("centre    : " + world.solidAt(2, 2));
        System.out.println("inside    : " + world.solidAt(1, 1));

        System.out.println();
        System.out.println("--- outside the grid is solid, not an error ---");
        System.out.println("(-1, 1)   : " + world.solidAt(-1, 1));
        System.out.println("(1, -1)   : " + world.solidAt(1, -1));
        System.out.println("(99, 99)  : " + world.solidAt(99, 99));

        System.out.println();
        Box one = new Box(1, 2, 1, 1);
        Box wide = new Box(1, 2, 2, 1);
        System.out.println("1x1 at (1,2) hits : " + world.hits(one));
        System.out.println("2x1 at (1,2) hits : " + world.hits(wide));
        System.out.println("one unit wider reaches (2,2), which is solid");
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Tiles.java
java -cp out Tiles
