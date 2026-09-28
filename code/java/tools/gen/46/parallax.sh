cat > Parallax.java <<'EOF'
public class Parallax {
    static final int LAYER = 8;
    static final int VIEW = 6;
    static final int ROWS = 4;

    public static void main(String[] args) {
        System.out.println("a background layer " + LAYER + " tiles wide, a view " + VIEW + " wide");
        System.out.println();
        System.out.println("camX  p   -p % 8   floorMod(-p, 8)   unlit pixels: with %   with floorMod");
        for (int camX = 0; camX <= 24; camX += 2) {
            int p = new Camera(camX, 0, VIEW, ROWS).parallax(2);
            System.out.printf("%-5d %-3d %-9d %-17d %-18d %d%n",
                    camX, p, -p % LAYER, Math.floorMod(-p, LAYER),
                    unlit(-p % LAYER), unlit(Math.floorMod(-p, LAYER)));
        }
        System.out.println();
        System.out.println("with %, the layer slides off to the left and never comes back round:");
        System.out.println("a negative remainder is not a wrapped offset.");
    }

    /** Draw the layer at an offset and one layer to its left, then count the holes. */
    static int unlit(int offset) {
        Canvas canvas = new Canvas(VIEW, ROWS);
        canvas.clear();
        drawLayer(canvas, offset);
        drawLayer(canvas, offset - LAYER);
        return VIEW * ROWS - canvas.lit();
    }

    static void drawLayer(Canvas canvas, int offset) {
        for (int x = 0; x < LAYER; x++) {
            int colour = x == 0 ? 0x804020 : 0x203040;
            for (int y = 0; y < ROWS; y++) {
                canvas.set(offset + x, y, colour);
            }
        }
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Parallax.java
java -cp out Parallax
