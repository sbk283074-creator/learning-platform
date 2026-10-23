cat > Spawns.java <<'EOF'
public class Spawns {
    public static void main(String[] args) {
        Level.Loaded level = Level.parse(Runner.SAMPLE);
        Tilemap map = level.map();

        System.out.println("spawns found  : " + level.spawns());
        System.out.println("floor glyphs  : " + countIn(Runner.PICTURE, '.'));
        System.out.println("floor tiles   : " + map.count(Tiles.FLOOR));
        System.out.println("difference    : "
                + (map.count(Tiles.FLOOR) - countIn(Runner.PICTURE, '.'))
                + "  (one per spawn)");
        System.out.println();
        System.out.println("--- the cell under each spawn ---");
        for (Level.Spawn spawn : level.spawns()) {
            System.out.println("  " + spawn + " -> " + Tiles.name(map.at(spawn.x(), spawn.y()))
                    + ", solid " + map.solidAt(spawn.x(), spawn.y()));
        }
        System.out.println();
        System.out.println("--- an entity is not a tile ---");
        System.out.println("any tile called 'player': "
                + Tiles.all().stream().anyMatch(tile -> tile.name().equals("player")));
    }

    static int countIn(String text, char glyph) {
        int n = 0;
        for (int i = 0; i < text.length(); i++) {
            if (text.charAt(i) == glyph) {
                n++;
            }
        }
        return n;
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Spawns.java
java -cp out Spawns
