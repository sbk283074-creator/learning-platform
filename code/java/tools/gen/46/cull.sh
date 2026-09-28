cat > Cull.java <<'EOF'
public class Cull {
    public static void main(String[] args) {
        Level.Loaded level = Level.parse(Runner.SAMPLE);
        Tilemap sample = level.map();
        System.out.println("sample map : " + sample.width() + "x" + sample.height()
                + " = " + (sample.width() * sample.height()) + " tiles");

        Tilemap big = new Tilemap(60, 40);
        for (int y = 0; y < big.height(); y++) {
            for (int x = 0; x < big.width(); x++) {
                boolean edge = x == 0 || y == 0
                        || x == big.width() - 1 || y == big.height() - 1;
                big.set(x, y, edge ? Tiles.WALL : Tiles.FLOOR);
            }
        }

        int total = big.width() * big.height();
        Camera camera = new Camera(10, 8, 20, 15);
        System.out.println("big map    : " + big.width() + "x" + big.height()
                + " = " + total + " tiles");
        System.out.println("camera     : " + camera);
        System.out.println();
        System.out.println("visibleTo  : " + big.visibleTo(camera)
                + " tiles, after testing all " + total);
        System.out.println("drawn      : " + big.drawn(camera)
                + " tiles, after testing " + (camera.w() * camera.h()));
        System.out.println("same answer: " + (big.visibleTo(camera) == big.drawn(camera)));
        System.out.println();
        System.out.println("--- the naive count asks " + total + " questions to keep "
                + big.drawn(camera) + " tiles ---");

        Canvas canvas = new Canvas(camera.w() * 2, camera.h() * 2);
        canvas.clear();
        big.draw(canvas, camera, 2);
        System.out.println("canvas     : " + canvas.width() + "x" + canvas.height()
                + ", lit " + canvas.lit() + " of " + (canvas.width() * canvas.height()));
        System.out.println("(0, 0)     : " + Canvas.hex(canvas.get(0, 0))
                + "  <- world (10, 8), an interior floor tile");
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Cull.java
java -cp out Cull
