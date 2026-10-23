cat > Scenario.java <<'EOF'
public class Scenario {
    static final String[] ROWS = {
        "##########",
        "#........#",
        "#..~~~~..#",
        "#........#",
        "#.......#",
        "##########",
    };

    /** The tolerant loader: pad the short row instead of refusing it. */
    static Tilemap load(String[] rows) {
        int width = rows[0].length();
        Tilemap map = new Tilemap(width, rows.length);
        for (int y = 0; y < rows.length; y++) {
            for (int x = 0; x < rows[y].length(); x++) {
                map.set(x, y, rows[y].charAt(x) == '#' ? Tiles.WALL : Tiles.FLOOR);
            }
        }
        return map;
    }

    public static void main(String[] args) {
        System.out.println("the level file, as written:");
        for (String row : ROWS) {
            System.out.println("  " + row + "   (" + row.length() + " wide)");
        }
        System.out.println();

        Tilemap map = load(ROWS);
        System.out.println("the tolerant loader accepts it as " + map.width() + "x" + map.height());
        System.out.println();
        System.out.println("--- walk the right-hand edge, row by row ---");
        for (int y = 0; y < map.height(); y++) {
            System.out.println("  (9, " + y + ") is " + Tiles.name(map.at(9, y))
                    + ", solid " + map.solidAt(9, y));
        }
        System.out.println();
        System.out.println("row 4 is the way out, and no line of the file says so.");
        System.out.println();
        System.out.println("--- the same rows, through the loader that refuses ---");
        String document = ". = 1\n# = 2\n~ = 3\nmap:\n" + String.join("\n", ROWS) + "\n";
        try {
            Level.parse(document);
            System.out.println("  accepted");
        } catch (Level.FormatException e) {
            System.out.println("  refused: " + e.getMessage());
        }
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Scenario.java
java -cp out Scenario
