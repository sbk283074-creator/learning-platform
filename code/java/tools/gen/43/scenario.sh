cat > Corner.java <<'EOF'
public class Corner {
    public static void main(String[] args) {
        World world = World.of(
                "########",
                "#..#...#",
                "#..#...#",
                "#......#",
                "#......#",
                "########");

        System.out.println("a wall at x=3 for the top two rows, floor at y=5");
        System.out.println();

        Box both = new Box(1, 1, 2, 2);
        System.out.println("--- both axes at once, undo everything on a hit ---");
        System.out.println("from " + both + " asking (+6,+6)");
        System.out.println("result : " + bothAtOnce(world, both, 6, 6));

        Box each = new Box(1, 1, 2, 2);
        System.out.println();
        System.out.println("--- one axis at a time ---");
        System.out.println("from " + each + " asking (+6,+6)");
        int dx = world.moveX(each, 6);
        int dy = world.moveY(each, 6);
        System.out.println("moved x " + dx + ", y " + dy + ", result : " + each);

        System.out.println();
        System.out.println("the first version is stuck against a wall it never touched");
    }

    /** Move both, and if the destination is solid, do not move at all. */
    static String bothAtOnce(World world, Box box, int dx, int dy) {
        int fromX = box.x();
        int fromY = box.y();
        box.moveTo(fromX + dx, fromY + dy);
        if (world.hits(box)) {
            box.moveTo(fromX, fromY);
        }
        return box.toString();
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Corner.java
java -cp out Corner
