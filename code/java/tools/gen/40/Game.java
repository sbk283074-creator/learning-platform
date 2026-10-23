public final class Game {
    private static final int WIDTH = 24;
    private static final int HEIGHT = 6;

    public static void main(String[] args) {
        Canvas canvas = new Canvas(WIDTH, HEIGHT);
        canvas.rect(2, 1, 4, 3, 0x3366cc);
        canvas.rect(9, 2, 2, 2, 0xcc3333);
        canvas.set(14, 4, 0xffffff);

        System.out.println("--- one frame, as text ---");
        for (String row : canvas.rows()) {
            System.out.println(row);
        }
        System.out.println("lit pixels : " + canvas.lit());
        System.out.println("a lit one  : " + Canvas.hex(canvas.get(3, 2)));
        System.out.println("a dark one : " + Canvas.hex(canvas.get(0, 0)));

        System.out.println();
        System.out.println("--- how many steps a frame is worth ---");
        for (long frame : new long[]{8, 16, 33, 100, 500}) {
            Loop loop = new Loop();
            int ran = loop.advance(frame, 5);
            System.out.println(frame + " ms frame -> " + ran + " step(s), "
                    + loop.alphaPercent() + "% into the next, clamped "
                    + loop.clamped() + " time(s)");
        }

        System.out.println();
        System.out.println("--- a ball, eight frames of 33 ms ---");
        Loop loop = new Loop();
        int x = 1;
        int dx = 1;
        for (int frame = 0; frame < 8; frame++) {
            int steps = loop.advance(33, 5);
            for (int s = 0; s < steps; s++) {
                x += dx;
                if (x == 0 || x == WIDTH - 1) {
                    dx = -dx;
                }
            }
            System.out.println("frame " + frame + "  steps " + steps + "  x " + x);
        }
        System.out.println("total steps : " + loop.steps());

        canvas.clear();
        canvas.set(x, 3, 0xffffff);
        for (String row : canvas.rows()) {
            System.out.println(row);
        }
    }
}
