import java.util.HashMap;
import java.util.Map;

/**
 * What the player is doing, as of this frame. The listener thread writes into it;
 * the update loop reads it; nothing reads it from anywhere else.
 */
public final class Input {
    private final Map<String, Boolean> held = new HashMap<>();
    private final Map<String, Boolean> edges = new HashMap<>();

    public void press(String key) {
        if (!held.getOrDefault(key, false)) {
            edges.put(key, true);
        }
        held.put(key, true);
    }

    public void release(String key) {
        held.put(key, false);
    }

    /** Level: true for as long as the key is down. Movement uses this. */
    public boolean isDown(String key) {
        return held.getOrDefault(key, false);
    }

    /** Edge: true only on the frame the key went down. Jumping uses this. */
    public boolean wasPressed(String key) {
        return edges.getOrDefault(key, false);
    }

    public boolean wasReleased(String key) {
        return edges.getOrDefault(key, false) && !held.getOrDefault(key, false);
    }

    /** Once per update, after the world has read the input. */
    public void endFrame() {
        edges.clear();
    }

    public int held() {
        int n = 0;
        for (boolean down : held.values()) {
            if (down) {
                n++;
            }
        }
        return n;
    }
}
