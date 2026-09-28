cat > Sol2.java <<'EOF'
public class Sol2 {
    record Rect(int x, int y, int w, int h) {
        int size() {
            return w * h;
        }
    }

    static Rect cull(Camera camera, int worldW, int worldH) {
        int x0 = Math.max(0, camera.x());
        int y0 = Math.max(0, camera.y());
        int x1 = Math.min(worldW, camera.right());
        int y1 = Math.min(worldH, camera.bottom());
        return new Rect(x0, y0, Math.max(0, x1 - x0), Math.max(0, y1 - y0));
    }

    public static void main(String[] args) {
        Tilemap big = new Tilemap(60, 40);
        for (int y = 0; y < big.height(); y++) {
            for (int x = 0; x < big.width(); x++) {
                boolean edge = x == 0 || y == 0
                        || x == big.width() - 1 || y == big.height() - 1;
                big.set(x, y, edge ? Tiles.WALL : Tiles.FLOOR);
            }
        }

        Camera camera = new Camera(10, 8, 20, 15);
        System.out.println("map       : " + big.width() + "x" + big.height()
                + " = " + (big.width() * big.height()) + " tiles");
        System.out.println("camera    : " + camera);
        System.out.println();
        System.out.println("culled    : " + cull(camera, big.width(), big.height())
                + ", size " + cull(camera, big.width(), big.height()).size());
        System.out.println("visibleTo : " + big.visibleTo(camera));
        System.out.println("drawn     : " + big.drawn(camera));
        System.out.println();
        System.out.println("--- off the edge, where the clamp earns its keep ---");
        Camera over = new Camera(55, 35, 20, 15);
        System.out.println("camera    : " + over);
        System.out.println("culled    : " + cull(over, big.width(), big.height())
                + ", size " + cull(over, big.width(), big.height()).size());
        System.out.println("drawn     : " + big.drawn(over));
        System.out.println("a camera is " + (over.w() * over.h()) + " tiles; "
                + ((over.w() * over.h()) - big.drawn(over)) + " of them are past the map");
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Sol2.java
java -cp out Sol2
