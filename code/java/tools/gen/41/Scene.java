public final class Scene {
    private static final int[] PALETTE = {0xffcc2222, 0xff22cc22};

    public static void main(String[] args) {
        Sprite[] walk = {
                Sprite.of(new String[]{".1.", "111", ".1."}, PALETTE),
                Sprite.of(new String[]{"1.1", "121", "1.1"}, PALETTE),
        };

        System.out.println("--- the two frames ---");
        for (Sprite sprite : walk) {
            System.out.println(sprite.width() + "x" + sprite.height()
                    + ", opaque " + sprite.opaqueCount());
            System.out.println("  transparent at (0,0) : " + !sprite.opaque(0, 0));
            System.out.println("  opaque at (1,1)      : " + sprite.opaque(1, 1));
        }

        Canvas canvas = new Canvas(12, 5);
        walk[0].drawOnto(canvas, 1, 1);
        System.out.println();
        System.out.println("--- frame 0 on the canvas ---");
        for (String row : canvas.rows()) {
            System.out.println(row);
        }
        System.out.println("lit : " + canvas.lit());

        System.out.println();
        System.out.println("--- a walk cycle, 100 ms per tick ---");
        Anim anim = new Anim(2, 250, Anim.Mode.LOOP);
        for (int tick = 0; tick < 6; tick++) {
            anim.advance(100);
            canvas.clear();
            walk[anim.index()].drawOnto(canvas, 4, 1);
            System.out.println("tick " + tick + "  frame " + anim.index());
            for (String row : canvas.rows()) {
                System.out.println("  " + row);
            }
        }
    }
}
