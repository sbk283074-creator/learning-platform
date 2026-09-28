cat > Cameras.java <<'EOF'
public class Cameras {
    public static void main(String[] args) {
        int worldW = 10;
        int worldH = 6;

        System.out.println("world : " + worldW + "x" + worldH);
        System.out.println();
        System.out.println("asked                              clamped");
        show(new Camera(-3, -2, 6, 4), worldW, worldH);
        show(new Camera(7, 4, 6, 4), worldW, worldH);
        show(new Camera(2, 1, 6, 4), worldW, worldH);
        show(new Camera(0, 0, 20, 20), worldW, worldH);
        System.out.println();
        System.out.println("--- centring on a point ---");
        System.out.println("(4, 4) : " + Camera.centredOn(4, 4, 6, 4, worldW, worldH));
        System.out.println("(9, 5) : " + Camera.centredOn(9, 5, 6, 4, worldW, worldH));
        System.out.println();
        System.out.println("--- a viewport wider than the world ---");
        Camera big = new Camera(0, 0, 20, 20).clampedTo(worldW, worldH);
        Tilemap map = Level.parse(Runner.SAMPLE).map();
        System.out.println("camera       : " + big);
        System.out.println("shows(-1, 0) : " + big.shows(-1, 0));
        System.out.println("shows(0, 0)  : " + big.shows(0, 0));
        System.out.println("shows(9, 5)  : " + big.shows(9, 5));
        System.out.println("shows(10, 5) : " + big.shows(10, 5)
                + "   <- the camera is a rectangle, not a promise about the world");
        System.out.println("tiles it sees: " + map.visibleTo(big)
                + " of " + (map.width() * map.height()));
        System.out.println("tiles drawn  : " + map.drawn(big)
                + "   <- the map's own bounds still clamp the draw");
    }

    static void show(Camera asked, int worldW, int worldH) {
        System.out.printf("%-34s %s%n", asked, asked.clampedTo(worldW, worldH));
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Cameras.java
java -cp out Cameras
