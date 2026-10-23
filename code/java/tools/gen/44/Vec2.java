/**
 * A 2D vector, immutable. Every operation returns a new one, which is a little
 * garbage and a lot fewer bugs: `a.add(b)` cannot quietly change `a`.
 */
public record Vec2(double x, double y) {
    public static final Vec2 ZERO = new Vec2(0, 0);

    public Vec2 add(Vec2 other) {
        return new Vec2(x + other.x, y + other.y);
    }

    public Vec2 sub(Vec2 other) {
        return new Vec2(x - other.x, y - other.y);
    }

    public Vec2 scale(double factor) {
        return new Vec2(x * factor, y * factor);
    }

    public Vec2 neg() {
        return new Vec2(-x, -y);
    }

    public double dot(Vec2 other) {
        return x * other.x + y * other.y;
    }

    public double length() {
        return Math.sqrt(x * x + y * y);
    }

    public double distanceTo(Vec2 other) {
        return sub(other).length();
    }

    /** A zero vector has no direction, so this is a choice, not a result. */
    public Vec2 normalized() {
        double len = length();
        if (len == 0) {
            return ZERO;
        }
        return new Vec2(x / len, y / len);
    }

    /** Shortening to a maximum without changing the direction. */
    public Vec2 clampedTo(double max) {
        double len = length();
        if (len <= max) {
            return this;
        }
        return normalized().scale(max);
    }

    public static String show(double value) {
        return Double.toString(Math.round(value * 100.0) / 100.0);
    }

    @Override
    public String toString() {
        return "(" + show(x) + ", " + show(y) + ")";
    }
}
