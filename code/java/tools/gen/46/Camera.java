/**
 * A rectangle into world space. The camera is not a position the player has -- it is
 * the window, and everything the screen shows is a world coordinate minus the camera.
 */
public record Camera(int x, int y, int w, int h) {

    /** A camera cannot see more than the world, and cannot show less than itself. */
    public Camera clampedTo(int worldW, int worldH) {
        return new Camera(clamp(x, 0, Math.max(0, worldW - w)),
                clamp(y, 0, Math.max(0, worldH - h)), w, h);
    }

    private static int clamp(int value, int lo, int hi) {
        return Math.max(lo, Math.min(hi, value));
    }

    public int right() {
        return x + w;
    }

    public int bottom() {
        return y + h;
    }

    public boolean shows(int worldX, int worldY) {
        return worldX >= x && worldY >= y && worldX < right() && worldY < bottom();
    }

    /** A layer that scrolls at 1/divisor of the camera. 1 is the foreground itself. */
    public int parallax(int divisor) {
        if (divisor < 1) {
            throw new IllegalArgumentException("divisor must be >= 1, got " + divisor);
        }
        return Math.floorDiv(x, divisor);
    }

    /** Centre the camera on a world point, then clamp -- the order matters. */
    public static Camera centredOn(int worldX, int worldY, int w, int h,
            int worldW, int worldH) {
        return new Camera(worldX - w / 2, worldY - h / 2, w, h).clampedTo(worldW, worldH);
    }
}
