public final class Runner {
    public static void main(String[] args) {
        World world = World.of(
                "########",
                "#..#...#",
                "#..#...#",
                "#......#",
                "#......#",
                "########");

        System.out.println("world : " + world.width() + "x" + world.height());
        System.out.println("out of bounds is solid : " + world.solidAt(-1, 0)
                + ", " + world.solidAt(0, 0) + ", " + world.solidAt(3, 1));

        Box player = new Box(1, 1, 2, 2);
        System.out.println();
        System.out.println("--- walking right, four units at a time ---");
        for (int step = 0; step < 4; step++) {
            int moved = world.moveX(player, 4);
            System.out.println("asked for 4, moved " + moved + ", now at " + player);
        }

        System.out.println();
        System.out.println("--- then falling ---");
        for (int step = 0; step < 4; step++) {
            int moved = world.moveY(player, 2);
            System.out.println("asked for 2, moved " + moved + ", now at " + player
                    + ", on ground " + world.onGround(player));
        }

        Canvas canvas = new Canvas(world.width(), world.height());
        world.draw(canvas, player);
        System.out.println();
        for (String row : canvas.rows()) {
            System.out.println(row);
        }
    }
}
