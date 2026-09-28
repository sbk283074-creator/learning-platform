cat > Sol3.java <<'EOF'
public class Sol3 {
    /** Drawing a layer means drawing the tiles that are something. */
    static void drawOver(Tilemap map, Canvas canvas, Camera camera, int scale) {
        for (int y = Math.max(0, camera.y()); y < Math.min(map.height(), camera.bottom()); y++) {
            for (int x = Math.max(0, camera.x()); x < Math.min(map.width(), camera.right()); x++) {
                int id = map.at(x, y);
                if (id != Tiles.EMPTY) {
                    canvas.rect((x - camera.x()) * scale, (y - camera.y()) * scale,
                            scale, scale, Tiles.colour(id));
                }
            }
        }
    }

    public static void main(String[] args) {
        Tilemap back = new Tilemap(6, 3);
        Tilemap front = new Tilemap(6, 3);
        for (int x = 0; x < 6; x++) {
            for (int y = 0; y < 3; y++) {
                back.set(x, y, Tiles.WATER);
            }
        }
        front.set(2, 1, Tiles.WALL);
        front.set(3, 1, Tiles.WALL);

        Camera camera = new Camera(0, 0, 6, 3);

        Canvas naive = new Canvas(6, 3);
        naive.clear();
        back.draw(naive, camera, 1);
        front.draw(naive, camera, 1);
        System.out.println("--- background, then foreground, drawn naively ---");
        System.out.println("(0, 0) : " + Canvas.hex(naive.get(0, 0))
                + "  <- empty is a tile with a colour, and it erased the water");
        System.out.println("(2, 1) : " + Canvas.hex(naive.get(2, 1)));

        Canvas layered = new Canvas(6, 3);
        layered.clear();
        drawOver(back, layered, camera, 1);
        drawOver(front, layered, camera, 1);
        System.out.println();
        System.out.println("--- the same two layers, drawing only what is something ---");
        System.out.println("(0, 0) : " + Canvas.hex(layered.get(0, 0)) + "  <- water, still there");
        System.out.println("(2, 1) : " + Canvas.hex(layered.get(2, 1)) + "  <- wall, on top");
        System.out.println("lit    : " + layered.lit() + " of " + (layered.width() * layered.height()));
        System.out.println();
        System.out.println("--- a background that scrolls at half speed ---");
        for (int camX = 0; camX <= 8; camX += 2) {
            Camera moving = new Camera(camX, 0, 6, 3);
            System.out.println("  camera x " + camX
                    + " -> background " + moving.parallax(2)
                    + ", foreground " + moving.parallax(1));
        }
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Sol3.java
java -cp out Sol3
