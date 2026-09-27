/**
 * A fixed-timestep loop, in whole milliseconds. No wall clock anywhere: the
 * caller supplies how long the frame took, which is what makes a game testable.
 */
public final class Loop {
    public static final long STEP_MS = 16;

    private long accumulated;
    private long steps;
    private int clamped;

    /**
     * Consumes the elapsed time in whole steps. `maxSteps` is the spiral-of-death
     * guard: without it, one slow frame makes the next frame do more work, which
     * makes it slower, until the game is a slideshow that never catches up.
     */
    public int advance(long elapsedMs, int maxSteps) {
        accumulated += elapsedMs;
        int ran = 0;
        while (accumulated >= STEP_MS && ran < maxSteps) {
            accumulated -= STEP_MS;
            steps++;
            ran++;
        }
        if (accumulated >= STEP_MS) {
            accumulated = 0;
            clamped++;
        }
        return ran;
    }

    /** How far into the next step we are, as a percentage. Render interpolation uses it. */
    public int alphaPercent() {
        return (int) (accumulated * 100 / STEP_MS);
    }

    public long steps() {
        return steps;
    }

    public int clamped() {
        return clamped;
    }
}
