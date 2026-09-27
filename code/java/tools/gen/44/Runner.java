public final class Runner {
    private static final double GRAVITY = 20.0;
    private static final double DT = 0.05;

    public static void main(String[] args) {
        System.out.println("--- a jump: upward velocity, gravity, ground at y=0 ---");
        Body player = new Body(new Vec2(0, 0), new Vec2(2, 8), 100);
        for (int frame = 0; frame < 20; frame++) {
            player.step(new Vec2(0, -GRAVITY), DT);
            if (player.position().y() < 0) {
                Vec2 p = player.position();
                Vec2 v = player.velocity();
                System.out.println("frame " + frame + "  landed at y "
                        + Vec2.show(p.y()) + ", x " + Vec2.show(p.x()));
                System.out.println("  speed on impact : " + Vec2.show(v.length()));
                player.stop();
                break;
            }
            System.out.println("frame " + frame + "  " + player);
        }

        System.out.println();
        System.out.println("--- the same jump with drag ---");
        Body dragged = new Body(new Vec2(0, 0), new Vec2(2, 8), 100);
        for (int frame = 0; frame < 20; frame++) {
            dragged.step(new Vec2(0, -GRAVITY), DT);
            dragged.damp(0.99);
            if (dragged.position().y() < 0) {
                System.out.println("frame " + frame + "  x "
                        + Vec2.show(dragged.position().x())
                        + ", speed " + Vec2.show(dragged.speed()));
                break;
            }
        }

        System.out.println();
        System.out.println("--- terminal velocity: gravity against a speed cap ---");
        Body falling = new Body(new Vec2(0, 100), Vec2.ZERO, 30);
        for (int frame = 0; frame < 12; frame++) {
            falling.step(new Vec2(0, -GRAVITY), DT);
            if (frame % 3 == 2) {
                System.out.println("frame " + frame + "  speed "
                        + Vec2.show(falling.speed()));
            }
        }
        System.out.println("capped at " + Vec2.show(30.0));
    }
}
