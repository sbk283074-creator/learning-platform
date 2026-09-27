/**
 * An axis-aligned box in world units. The world is one unit per tile, so a tile
 * lookup is an array index and there is no scale factor to get wrong.
 */
public final class Box {
    private int x;
    private int y;
    private final int w;
    private final int h;

    public Box(int x, int y, int w, int h) {
        this.x = x;
        this.y = y;
        this.w = w;
        this.h = h;
    }

    public int x() {
        return x;
    }

    public int y() {
        return y;
    }

    public int w() {
        return w;
    }

    public int h() {
        return h;
    }

    public int right() {
        return x + w;
    }

    public int bottom() {
        return y + h;
    }

    public void moveTo(int nx, int ny) {
        x = nx;
        y = ny;
    }

    /**
     * Strict: two boxes that only touch are not overlapping. Using <= here is
     * the bug where a character standing on the floor is perpetually inside it.
     */
    public boolean overlaps(Box other) {
        return x < other.right() && other.x < right()
                && y < other.bottom() && other.y < bottom();
    }

    /** How far into `other` we are, on each axis. Zero when only touching. */
    public int overlapX(Box other) {
        if (!overlaps(other)) {
            return 0;
        }
        return Math.min(right() - other.x, other.right() - x);
    }

    public int overlapY(Box other) {
        if (!overlaps(other)) {
            return 0;
        }
        return Math.min(bottom() - other.y, other.bottom() - y);
    }

    @Override
    public String toString() {
        return "(" + x + "," + y + ")";
    }
}
