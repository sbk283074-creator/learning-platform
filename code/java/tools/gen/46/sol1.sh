cat > Sol1.java <<'EOF'
public class Sol1 {
    public static void main(String[] args) {
        Tilemap map = Level.parse(Runner.SAMPLE).map();

        System.out.println("row 4, from x = 1, walking right:");
        System.out.println("  stops at x = " + walk(map, 4, 1, 1) + ", against the wall at x = 9");
        System.out.println();
        System.out.println("row 2, from x = 1, walking right:");
        System.out.println("  stops at x = " + walk(map, 2, 1, 1) + ", through the water and on to the same wall");
        System.out.println();
        System.out.println("row 5, from x = 5, walking left:");
        System.out.println("  stops at x = " + walk(map, 5, 5, -1) + ", against the door at x = 4");
        System.out.println();
        System.out.println("--- what stopped each walk ---");
        System.out.println("(9, 4) : " + Tiles.name(map.at(9, 4))
                + ", solid " + map.solidAt(9, 4));
        System.out.println("(9, 2) : " + Tiles.name(map.at(9, 2))
                + ", solid " + map.solidAt(9, 2));
        System.out.println("(4, 5) : " + Tiles.name(map.at(4, 5))
                + ", solid " + map.solidAt(4, 5));
        System.out.println();
        System.out.println("--- and the water it walked straight through ---");
        System.out.println("(5, 2) : " + Tiles.name(map.at(5, 2))
                + ", solid " + map.solidAt(5, 2));
    }

    static int walk(Tilemap map, int y, int from, int step) {
        int x = from;
        while (!map.solidAt(x + step, y)) {
            x += step;
        }
        return x;
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Sol1.java
java -cp out Sol1
