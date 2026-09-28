/**
 * An axis-aligned box with a velocity, and the collision resolution from Chapter
 * 43. The order is the design: move on X and resolve, then move on Y and resolve.
 * Doing both and then resolving has to answer "which wall did I hit", and there is
 * no good answer to that.
 *
 * A body is exactly one tile wide and one tile tall. That is not laziness: it
 * means the box is always in exactly one column and one row, so the resolution
 * loops below never have to choose between two walls.
 */
public final class Body {
    public static final double SIZE = 1.0;
    public static final double GRAVITY = 40.0;
    public static final double PLAYER_SPEED = 7.0;
    public static final double ENEMY_SPEED = 3.0;
    public static final double JUMP_SPEED = 13.0;

    /** A body that exactly touches a tile does not overlap it. */
    private static final double EPSILON = 1e-6;

    private final double speed;
    private Vec position;
    private Vec velocity = Vec.ZERO;
    private boolean grounded;

    public Body(Vec position, double speed) {
        this.position = position;
        this.speed = speed;
    }

    public Vec position() {
        return position;
    }

    public Vec velocity() {
        return velocity;
    }

    public boolean grounded() {
        return grounded;
    }

    /** The tile the body's centre is in, which is the tile the rules ask about. */
    public World.Cell cell() {
        return new World.Cell((int) Math.floor(position.x() + SIZE / 2),
                (int) Math.floor(position.y() + SIZE / 2));
    }

    public boolean overlaps(Body other) {
        return position.x() < other.position.x() + SIZE
                && other.position.x() < position.x() + SIZE
                && position.y() < other.position.y() + SIZE
                && other.position.y() < position.y() + SIZE;
    }

    /**
     * One tick. `input` is a horizontal direction in [-1, 1] and `jump` is a
     * request, honoured only when the body is standing on something -- which is why
     * holding the key does not make a body fly.
     */
    public void step(World world, double input, boolean jump, double dt) {
        velocity = new Vec(clamp(input) * speed, velocity.y());
        if (jump && grounded) {
            velocity = new Vec(velocity.x(), -JUMP_SPEED);
            grounded = false;
        }
        velocity = new Vec(velocity.x(), velocity.y() + GRAVITY * dt);

        position = new Vec(position.x() + velocity.x() * dt, position.y());
        resolveX(world);
        position = new Vec(position.x(), position.y() + velocity.y() * dt);
        resolveY(world);
    }

    private static double clamp(double input) {
        return Math.max(-1.0, Math.min(1.0, input));
    }

    private int x0() {
        return (int) Math.floor(position.x());
    }

    private int x1() {
        return (int) Math.floor(position.x() + SIZE - EPSILON);
    }

    private int y0() {
        return (int) Math.floor(position.y());
    }

    private int y1() {
        return (int) Math.floor(position.y() + SIZE - EPSILON);
    }

    private void resolveX(World world) {
        for (int y = y0(); y <= y1(); y++) {
            for (int x = x0(); x <= x1(); x++) {
                if (!world.solidAt(x, y)) {
                    continue;
                }
                position = new Vec(velocity.x() > 0 ? x - SIZE : x + 1, position.y());
                velocity = new Vec(0, velocity.y());
                return;
            }
        }
    }

    private void resolveY(World world) {
        grounded = false;
        for (int y = y0(); y <= y1(); y++) {
            for (int x = x0(); x <= x1(); x++) {
                if (!world.solidAt(x, y)) {
                    continue;
                }
                if (velocity.y() > 0) {
                    position = new Vec(position.x(), y - SIZE);
                    grounded = true;
                } else {
                    position = new Vec(position.x(), y + 1);
                }
                velocity = new Vec(velocity.x(), 0);
                return;
            }
        }
    }
}
