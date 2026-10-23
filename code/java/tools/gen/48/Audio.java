import java.util.ArrayList;
import java.util.List;

/**
 * The cue log, and a synthesiser that produces samples. There is no playback in
 * this file, and that is the whole design.
 *
 * A speaker is not deterministic and not testable: it depends on a device, on a
 * mixer, on a volume slider, and on how long the machine takes to open the line.
 * What the game actually decides is *which* sound should happen, on *which* tick.
 * That decision is a list, and a list is a value you can assert on. So the game
 * writes cues, a test reads cues, and one thin class at the edge turns a cue into
 * sound -- the same split as rendering into a BufferedImage instead of a JFrame.
 */
public final class Audio {
    public static final int SAMPLE_RATE = 44100;

    /** A cue: a name to assert on, a pitch and a duration. */
    public record Cue(String name, int hz, int ms) {
    }

    public static final Cue JUMP = new Cue("jump", 441, 90);
    public static final Cue COIN = new Cue("coin", 882, 60);
    public static final Cue HIT = new Cue("hit", 110, 200);
    public static final Cue WIN = new Cue("win", 660, 400);

    private final List<Cue> log = new ArrayList<>();

    public void play(Cue cue) {
        log.add(cue);
    }

    public List<Cue> played() {
        return List.copyOf(log);
    }

    public List<String> names() {
        List<String> out = new ArrayList<>(log.size());
        for (Cue cue : log) {
            out.add(cue.name());
        }
        return List.copyOf(out);
    }

    /**
     * 16-bit signed mono PCM, little-endian, at SAMPLE_RATE. A square wave rather
     * than a sine, because the arithmetic is exact: every frame is either
     * `+volume` or `-volume`, so a test can assert a sample value instead of a
     * floating-point tolerance.
     *
     * `half` is clamped to at least one frame: a cue above 22050 Hz would ask for
     * a half-period of zero frames, and `i / 0` is an ArithmeticException rather
     * than a silent sound.
     */
    public static byte[] pcm(Cue cue, int volume) {
        int frames = SAMPLE_RATE * cue.ms() / 1000;
        int half = Math.max(1, SAMPLE_RATE / cue.hz() / 2);
        byte[] out = new byte[frames * 2];
        for (int i = 0; i < frames; i++) {
            int value = (i / half) % 2 == 0 ? volume : -volume;
            out[i * 2] = (byte) (value & 0xff);
            out[i * 2 + 1] = (byte) ((value >> 8) & 0xff);
        }
        return out;
    }
}
