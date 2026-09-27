/**
 * A point with a velocity, integrated with semi-implicit Euler: velocity first,
 * then position with the new velocity. The order is the whole trick.
 */
public final class Body {
    private Vec2 position;
    private Vec2 velocity;
    private final double maxSpeed;

    public Body(Vec2 position, Vec2 velocity, double maxSpeed) {
        this.position = position;
        this.velocity = velocity;
        this.maxSpeed = maxSpeed;
    }

    public Vec2 position() {
        return position;
    }

    public Vec2 velocity() {
        return velocity;
    }

    public double speed() {
        return velocity.length();
    }

    /** `dt` is fixed, because Chapter 40 decided that. */
    public void step(Vec2 acceleration, double dt) {
        velocity = velocity.add(acceleration.scale(dt)).clampedTo(maxSpeed);
        position = position.add(velocity.scale(dt));
    }

    /** Friction proportional to speed, which is what makes stopping feel like stopping. */
    public void damp(double factor) {
        velocity = velocity.scale(factor);
    }

    public void stop() {
        velocity = Vec2.ZERO;
    }

    @Override
    public String toString() {
        return position + " v" + velocity;
    }
}
