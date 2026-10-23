import java.util.Locale;

/**
 * A 2D vector. Immutable, so it can be shared, stored and compared by value.
 *
 * Chapter 44 built this; the capstone uses it for positions and velocities and
 * nothing else. Two of the methods exist only because the transcript needs them.
 */
public record Vec(double x, double y) {
    public static final Vec ZERO = new Vec(0, 0);

    public Vec plus(Vec other) {
        return new Vec(x + other.x, y + other.y);
    }

    public Vec minus(Vec other) {
        return new Vec(x - other.x, y - other.y);
    }

    public Vec times(double k) {
        return new Vec(x * k, y * k);
    }

    public double length() {
        return Math.sqrt(x * x + y * y);
    }

    /**
     * Locale.ROOT, always. `String.format` without it uses the platform locale, so
     * on a machine whose locale writes a decimal comma this prints `(1,5, 2,0)` and
     * every transcript in the book becomes wrong on that machine and right on yours.
     */
    @Override
    public String toString() {
        return String.format(Locale.ROOT, "(%.1f, %.1f)", x, y);
    }
}
