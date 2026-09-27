public final class Runner {
    public static void main(String[] args) {
        Input input = new Input();
        int x = 5;
        int jumps = 0;

        System.out.println("--- holding right for six frames ---");
        input.press(Keys.RIGHT);
        for (int frame = 0; frame < 6; frame++) {
            if (input.isDown(Keys.RIGHT)) {
                x++;
            }
            System.out.println("frame " + frame + "  x " + x
                    + "  held " + input.isDown(Keys.RIGHT)
                    + "  edge " + input.wasPressed(Keys.RIGHT));
            input.endFrame();
        }

        System.out.println();
        System.out.println("--- one jump, held for three frames ---");
        input.press(Keys.JUMP);
        for (int frame = 0; frame < 3; frame++) {
            if (input.wasPressed(Keys.JUMP)) {
                jumps++;
            }
            System.out.println("frame " + frame + "  jumps " + jumps
                    + "  edge " + input.wasPressed(Keys.JUMP));
            input.endFrame();
        }

        System.out.println();
        System.out.println("holding the button did not jump again");
        System.out.println("that is the whole difference between isDown and wasPressed");

        System.out.println();
        System.out.println("--- release, and a key nobody bound ---");
        input.release(Keys.RIGHT);
        System.out.println("right after release : " + input.isDown(Keys.RIGHT));
        System.out.println("keys still held     : " + input.held());
        System.out.println("an unknown name     : " + input.isDown("nope"));
        System.out.println("code 37 is          : " + Keys.fromCode(37));
        System.out.println("code 99 is          : '" + Keys.fromCode(99) + "'");
    }
}
