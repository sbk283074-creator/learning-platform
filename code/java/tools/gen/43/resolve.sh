cat > Resolve.java <<'EOF'
public class Resolve {
    public static void main(String[] args) {
        World world = World.of(
                "########",
                "#......#",
                "#......#",
                "#......#",
                "#......#",
                "########");

        Box falling = new Box(1, 1, 2, 2);
        System.out.println("--- falling four units into a floor one unit away ---");
        for (int frame = 0; frame < 3; frame++) {
            int moved = world.moveY(falling, 3);
            System.out.println("frame " + frame + "  asked 3, moved " + moved
                    + ", at " + falling + ", on ground " + world.onGround(falling));
        }

        Box walking = new Box(1, 3, 2, 2);
        System.out.println();
        System.out.println("--- walking into the right-hand wall ---");
        for (int frame = 0; frame < 3; frame++) {
            int moved = world.moveX(walking, 3);
            System.out.println("frame " + frame + "  asked 3, moved " + moved
                    + ", at " + walking);
        }
        System.out.println();
        System.out.println("the box never overlaps a solid tile, because each unit");
        System.out.println("is tested before it is committed");
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Resolve.java
java -cp out Resolve
