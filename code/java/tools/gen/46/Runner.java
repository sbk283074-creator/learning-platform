public class Runner {
    /** The alphabet: a glyph, and either a tile id or the kind of entity it spawns. */
    static final String LEGEND = String.join("\n",
            ". = 1",
            "# = 2",
            "~ = 3",
            "+ = 4",
            "@ = player",
            "e = enemy");

    /** The picture, written in the alphabet above. */
    static final String PICTURE = String.join("\n",
            "##########",
            "#........#",
            "#..~~~~..#",
            "#..~~~~..#",
            "#...@e...#",
            "####+#####");

    /** A level file, exactly as an editor writes one -- trailing newline included. */
    static final String SAMPLE = LEGEND + "\nmap:\n" + PICTURE + "\n";

    public static void main(String[] args) {
        Level.Loaded level = Level.parse(SAMPLE);
        Tilemap map = level.map();

        System.out.println("size       : " + map.width() + "x" + map.height()
                + "  (" + (map.width() * map.height()) + " tiles)");
        System.out.println("spawns     : " + level.spawns());
        System.out.println();

        System.out.println("--- the document ---");
        for (String line : SAMPLE.strip().split("\n")) {
            System.out.println("  " + line);
        }
        System.out.println();

        System.out.println("--- the picture as loaded ---");
        for (String row : level.render().strip().split("\n")) {
            System.out.println("  " + row);
        }
        System.out.println();

        System.out.println("--- what a tile is ---");
        System.out.println("(0, 0)     : " + Tiles.name(map.at(0, 0))
                + ", solid " + map.solidAt(0, 0));
        System.out.println("(3, 2)     : " + Tiles.name(map.at(3, 2))
                + ", solid " + map.solidAt(3, 2));
        System.out.println("(4, 5)     : " + Tiles.name(map.at(4, 5))
                + ", solid " + map.solidAt(4, 5));
        System.out.println("(4, 4)     : " + Tiles.name(map.at(4, 4))
                + ", solid " + map.solidAt(4, 4));
        System.out.println("(-1, 4)    : " + Tiles.name(map.at(-1, 4))
                + ", solid " + map.solidAt(-1, 4));
        System.out.println("counts     : wall " + map.count(Tiles.WALL)
                + ", floor " + map.count(Tiles.FLOOR)
                + ", water " + map.count(Tiles.WATER)
                + ", door " + map.count(Tiles.DOOR));
        System.out.println();

        Camera asked = new Camera(7, 4, 6, 4);
        Camera camera = asked.clampedTo(map.width(), map.height());
        System.out.println("--- the camera ---");
        System.out.println("asked      : " + asked);
        System.out.println("clamped    : " + camera);
        System.out.println("visible    : " + map.visibleTo(camera)
                + " of " + (map.width() * map.height()));
        System.out.println("drawn      : " + map.drawn(camera) + " tiles");
        System.out.println();

        Canvas canvas = new Canvas(6 * 4, 4 * 4);
        canvas.clear();
        map.draw(canvas, camera, 4);
        System.out.println("--- the frame ---");
        System.out.println("canvas     : " + canvas.width() + "x" + canvas.height());
        System.out.println("lit        : " + canvas.lit()
                + " of " + (canvas.width() * canvas.height()));
        System.out.println("(0, 0)     : " + Canvas.hex(canvas.get(0, 0))
                + "  <- world (4, 2), water");
        System.out.println("(0, 8)     : " + Canvas.hex(canvas.get(0, 8))
                + "  <- world (4, 4), the player spawn, now floor");
        System.out.println("(0, 12)    : " + Canvas.hex(canvas.get(0, 12))
                + "  <- world (4, 5), the door");
    }
}
