/**
 * A frame sequence. Three modes cover almost everything: loop for a walk cycle,
 * ping-pong for a door or a flame, once for an explosion that should end.
 */
public final class Anim {
    public enum Mode { LOOP, PING_PONG, ONCE }

    private final int frames;
    private final long frameMs;
    private final Mode mode;

    private int index;
    private int direction = 1;
    private long carry;
    private boolean done;

    public Anim(int frames, long frameMs, Mode mode) {
        this.frames = frames;
        this.frameMs = frameMs;
        this.mode = mode;
    }

    public void advance(long elapsedMs) {
        if (done) {
            return;
        }
        carry += elapsedMs;
        while (carry >= frameMs && !done) {
            carry -= frameMs;
            step();
        }
    }

    private void step() {
        switch (mode) {
            case LOOP -> index = (index + 1) % frames;
            case PING_PONG -> {
                index += direction;
                if (index >= frames - 1) {
                    index = frames - 1;
                    direction = -1;
                } else if (index <= 0) {
                    index = 0;
                    direction = 1;
                }
            }
            case ONCE -> {
                if (index < frames - 1) {
                    index++;
                } else {
                    done = true;
                }
            }
        }
    }

    public int index() {
        return index;
    }

    public boolean done() {
        return done;
    }

    public void reset() {
        index = 0;
        direction = 1;
        carry = 0;
        done = false;
    }
}
