import java.util.Locale;

/**
 * The acceptance test for the whole game, and the program the chapter prints.
 *
 * It drives Ironhold through the same public tick the game itself uses, with two
 * scripted pilots, and reports what happened. There is no window, no speaker and no
 * clock: the frame is a BufferedImage, the sound is a list of cues, and the tick
 * count is the time.
 */
public class Runner {
    static final String LEVEL = """
            . = 0
            # = 1
            ^ = 2
            o = 3
            G = 4
            @ = player
            e = enemy
            map:
            ####################
            #..................#
            #.....o.......o....#
            #....###.....###...#
            #..................#
            #..................#
            #..................#
            #..................#
            #...o..............#
            #..................#
            #@.o..^......e..oG.#
            ####################
            """;

    /** What a pilot decides each tick. The game never reads a keyboard here. */
    interface Pilot {
        boolean jump(Ironhold game);
    }

    public static void main(String[] args) {
        World world = World.load(LEVEL);
        System.out.println("--- the level ---");
        System.out.println("size    : " + world.width() + "x" + world.height()
                + " tiles, " + (world.width() * world.height()) + " cells");
        System.out.println("walls   : " + world.count(World.WALL)
                + ", coins " + world.count(World.COIN)
                + ", spikes " + world.count(World.SPIKE)
                + ", goals " + world.count(World.GOAL));
        System.out.println("spawns  : " + world.spawns());

        System.out.println();
        System.out.println("--- run A: hold right, never jump ---");
        report(play(game -> false));

        System.out.println();
        System.out.println("--- run B: hold right, jump when something is ahead ---");
        report(play(Runner::somethingAhead));

        System.out.println();
        System.out.println("--- the state machine, driven through its table ---");
        Ironhold machine = Ironhold.load(LEVEL);
        System.out.println("  playing -> paused  : " + machine.moveTo(new Scenes.Paused()));
        System.out.println("  paused  -> won     : " + machine.moveTo(new Scenes.Won(0, 0)));
        System.out.println("  paused  -> playing : " + machine.moveTo(new Scenes.Playing()));
        machine.tick(1.0, false);
        System.out.println("  after one tick     : " + Scenes.describe(machine.scene()));

        System.out.println();
        System.out.println("--- the frame at the end of run B ---");
        Ironhold game = play(Runner::somethingAhead);
        game.render();
        Canvas canvas = game.canvas();
        System.out.println("canvas   : " + canvas.width() + "x" + canvas.height()
                + ", " + canvas.lit() + " of " + (canvas.width() * canvas.height()) + " lit");
        System.out.println("player   : cell " + game.player().cell()
                + " at " + game.player().position());
        int px = (int) Math.round(game.player().position().x() * Ironhold.SCALE);
        int py = (int) Math.round(game.player().position().y() * Ironhold.SCALE);
        System.out.println("player   : " + hex(canvas.get(px + 8, py + 8))
                + " at pixel (" + (px + 8) + ", " + (py + 8) + ")");
        System.out.println("enemy    : " + hex(canvas.get(
                (int) Math.round(game.enemy().position().x() * Ironhold.SCALE) + 8,
                (int) Math.round(game.enemy().position().y() * Ironhold.SCALE) + 8)));
        System.out.println("a coin   : " + hex(canvas.get(6 * Ironhold.SCALE + 8, 2 * Ironhold.SCALE + 8)));
        System.out.println("the goal : " + hex(canvas.get(17 * Ironhold.SCALE + 8, 10 * Ironhold.SCALE + 8)));
        System.out.println("off edge : " + canvas.get(canvas.width(), 0));
    }

    /** Walk right, and jump when a spike or the enemy is close in front. */
    static boolean somethingAhead(Ironhold game) {
        World world = game.world();
        World.Cell cell = game.player().cell();
        if (world.hazardAt(cell.x() + 1, cell.y()) || world.hazardAt(cell.x() + 2, cell.y())) {
            return true;
        }
        double gap = game.enemy().position().x() - game.player().position().x();
        return gap > 0 && gap < 2.0;
    }

    static Ironhold play(Pilot pilot) {
        Ironhold game = Ironhold.load(LEVEL);
        for (int tick = 0; tick < 600 && game.scene() instanceof Scenes.Playing; tick++) {
            game.tick(1.0, pilot.jump(game));
        }
        return game;
    }

    static void report(Ironhold game) {
        System.out.println("  ticks  : " + game.ticks());
        System.out.println("  scene  : " + Scenes.describe(game.scene()));
        System.out.println("  player : " + game.player().position() + " cell " + game.player().cell());
        System.out.println("  enemy  : " + game.enemy().position() + " cell " + game.enemy().cell());
        System.out.println("  coins  : " + game.coins());
        System.out.println("  cues   : " + game.audio().names());
    }

    /** One 16-bit little-endian sample, as a signed number. */
    static int sample(byte[] pcm, int frame) {
        return (short) ((pcm[frame * 2] & 0xff) | (pcm[frame * 2 + 1] << 8));
    }

    static String hex(int colour) {
        return String.format(Locale.ROOT, "0x%06x", colour & 0xffffff);
    }
}
