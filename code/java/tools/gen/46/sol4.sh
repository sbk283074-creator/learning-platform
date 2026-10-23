cat > Sol4.java <<'EOF'
public class Sol4 {
    public static void main(String[] args) {
        Level.Loaded level = Level.parse(String.join("\n",
                ". = 1",
                "# = 2",
                "map:",
                "####",
                "#..#",
                "####"));
        Tilemap map = level.map();
        System.out.println("the level is " + map.width() + "x" + map.height());

        Camera camera = new Camera(0, 0, 6, 5).clampedTo(map.width(), map.height());
        System.out.println("camera    : " + camera + "   (6x5 asked for)");
        System.out.println("visibleTo : " + map.visibleTo(camera)
                + " of " + (map.width() * map.height()));
        System.out.println("drawn     : " + map.drawn(camera));
        System.out.println();

        Canvas canvas = new Canvas(6, 5);
        canvas.clear();
        map.draw(canvas, camera, 1);
        System.out.println("the frame, as a silhouette -- '#' is a tile of any kind, '.' is nothing drawn:");
        for (String row : canvas.rows()) {
            System.out.println("  " + row);
        }
        System.out.println();
        System.out.println("lit " + canvas.lit() + " of " + (canvas.width() * canvas.height())
                + ": the rest is letterbox, and it is not a bug.");
        System.out.println();
        System.out.println("the silhouette cannot tell the wall from the floor, so ask for colours:");
        System.out.println("  (0, 1) : " + Canvas.hex(canvas.get(0, 1)) + "  <- wall");
        System.out.println("  (1, 1) : " + Canvas.hex(canvas.get(1, 1)) + "  <- floor");
        System.out.println("  (4, 1) : " + Canvas.hex(canvas.get(4, 1)) + "  <- past the map: never drawn");
        System.out.println();
        System.out.println("--- what Math.min(width, camera.right()) is doing ---");
        System.out.println("camera.right() = " + camera.right()
                + ", map width = " + map.width()
                + ", so the draw loop stops at " + Math.min(map.width(), camera.right()));
        System.out.println("without the min it would ask for tile ("
                + (camera.right() - 1) + ", 0), which is off the map.");
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Sol4.java
java -cp out Sol4
