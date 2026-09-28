import java.util.List;

/**
 * Ironhold, assembled. Every part of it came from this Part: a level document
 * (46), a fixed-timestep loop (40), vectors and gravity (44), AABB resolution
 * (43), a scene machine (45), a route (47), and a cue log (48).
 *
 * The order inside one tick is the design, and it is the only thing in the file
 * that cannot be reordered. The enemy thinks first, then the player moves, then
 * the rules read the positions -- because a rule that runs before the movement
 * tests last tick's positions against this tick's tiles.
 */
public final class Ironhold {
    public static final int TICKS_PER_SECOND = 60;
    public static final double DT = 1.0 / TICKS_PER_SECOND;
    public static final int SCALE = 16;

    private static final int PLAYER_COLOUR = 0x88c0d0;
    private static final int ENEMY_COLOUR = 0xbf616a;

    private final World world;
    private final Body player;
    private final Body enemy;
    private final Audio audio = new Audio();
    private final Canvas canvas;
    private Scenes scene = new Scenes.Playing();
    private int ticks;
    private int coins;
    private World.Cell plottedFor;
    private List<World.Cell> route = List.of();

    private Ironhold(World world) {
        this.world = world;
        World.Spawn playerSpawn = world.spawn("player");
        World.Spawn enemySpawn = world.spawn("enemy");
        this.player = new Body(new Vec(playerSpawn.x(), playerSpawn.y()), Body.PLAYER_SPEED);
        this.enemy = new Body(new Vec(enemySpawn.x(), enemySpawn.y()), Body.ENEMY_SPEED);
        this.canvas = new Canvas(world.width() * SCALE, world.height() * SCALE);
    }

    public static Ironhold load(String document) {
        return new Ironhold(World.load(document));
    }

    public World world() {
        return world;
    }

    public Body player() {
        return player;
    }

    public Body enemy() {
        return enemy;
    }

    public Audio audio() {
        return audio;
    }

    public Canvas canvas() {
        return canvas;
    }

    public Scenes scene() {
        return scene;
    }

    public int ticks() {
        return ticks;
    }

    public int coins() {
        return coins;
    }

    /**
     * Every transition goes through the table, so an illegal one is impossible
     * rather than merely discouraged. Returns whether the move happened.
     */
    public boolean moveTo(Scenes next) {
        if (!Scenes.allowed(scene, next)) {
            return false;
        }
        scene = next;
        return true;
    }

    /** One tick. Nothing happens at all once the game is over. */
    public void tick(double input, boolean jump) {
        if (!(scene instanceof Scenes.Playing)) {
            return;
        }
        ticks++;
        chase();
        boolean wasGrounded = player.grounded();
        player.step(world, input, jump, DT);
        if (jump && wasGrounded) {
            audio.play(Audio.JUMP);
        }
        rules();
    }

    /**
     * The enemy re-plans only when the player has moved to a new cell. The level is
     * static, so a route stays valid until the target changes; `plottedFor` is the
     * dirty flag, and anything that edits the world has to clear it.
     */
    private void chase() {
        World.Cell target = player.cell();
        if (!target.equals(plottedFor)) {
            route = Nav.route(world, enemy.cell(), target);
            plottedFor = target;
        }
        while (route.size() > 1 && route.get(0).equals(enemy.cell())) {
            route = route.subList(1, route.size());
        }
        double direction = 0;
        if (route.size() > 1) {
            direction = Math.signum(route.get(1).x() - enemy.position().x());
        } else if (route.size() == 1) {
            // The route has arrived, and the last stretch is straight at the target.
            // Without this the enemy stops one tile short and never touches anything,
            // because the only cell left in the route is the one it is standing on.
            direction = Math.signum(player.position().x() - enemy.position().x());
        }
        enemy.step(world, direction, false, DT);
    }

    /**
     * The rules, read in one place from the positions this tick produced. The
     * hazard is checked before the coin and the coin before the goal, so a level
     * that puts a spike on a coin is a level that kills you.
     */
    private void rules() {
        World.Cell cell = player.cell();
        if (world.hazardAt(cell.x(), cell.y())) {
            audio.play(Audio.HIT);
            scene = new Scenes.Lost("spike", ticks);
            return;
        }
        if (world.at(cell.x(), cell.y()) == World.COIN) {
            world.set(cell.x(), cell.y(), World.EMPTY);
            coins++;
            audio.play(Audio.COIN);
        }
        if (world.at(cell.x(), cell.y()) == World.GOAL) {
            audio.play(Audio.WIN);
            scene = new Scenes.Won(coins, ticks);
            return;
        }
        if (player.overlaps(enemy)) {
            audio.play(Audio.HIT);
            scene = new Scenes.Lost("caught", ticks);
        }
    }

    /** Draw the frame. The canvas is the whole world; there is no camera to clamp. */
    public void render() {
        canvas.clear();
        world.draw(canvas, SCALE);
        draw(player, PLAYER_COLOUR);
        draw(enemy, ENEMY_COLOUR);
    }

    private void draw(Body body, int colour) {
        canvas.rect(body.position().x() * SCALE, body.position().y() * SCALE,
                Body.SIZE * SCALE, Body.SIZE * SCALE, colour);
    }
}
