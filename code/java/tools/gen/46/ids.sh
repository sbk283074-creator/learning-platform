cat > Ids.java <<'EOF'
public class Ids {
    public static void main(String[] args) {
        System.out.println("id  name   solid  colour");
        for (Tiles.Tile tile : Tiles.all()) {
            System.out.printf("%-3d %-6s %-6s %s%n",
                    tile.id(), tile.name(), tile.solid(), Canvas.hex(tile.colour()));
        }
        System.out.println();
        System.out.println("solid(0)  : " + Tiles.solid(0) + "   <- empty is walkable");
        System.out.println("solid(2)  : " + Tiles.solid(2));
        System.out.println("solid(3)  : " + Tiles.solid(3) + "   <- water is not a wall");
        System.out.println();
        System.out.println("--- an id that is not a tile ---");
        try {
            Tiles.of(9);
        } catch (IllegalArgumentException e) {
            System.out.println("Tiles.of(9): " + e.getMessage());
        }
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Ids.java
java -cp out Ids
