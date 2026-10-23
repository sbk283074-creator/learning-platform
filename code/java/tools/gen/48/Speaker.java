import javax.sound.sampled.AudioFormat;
import javax.sound.sampled.AudioSystem;
import javax.sound.sampled.DataLine;
import javax.sound.sampled.SourceDataLine;

/**
 * The only class in the game that knows a sound card exists.
 *
 * It is compiled and never run. There is no audio device on a build machine, and a
 * chapter whose examples needed one would be a chapter that only works on the
 * author's laptop -- so the game hands out cues and this file is where a cue
 * becomes a sound, at the very edge, in sixty lines nobody has to test.
 */
public final class Speaker implements AutoCloseable {
    public static final int SAMPLE_RATE = 44100;
    private static final AudioFormat FORMAT = new AudioFormat(SAMPLE_RATE, 16, 1, true, false);

    private SourceDataLine line;

    public void open() throws Exception {
        DataLine.Info info = new DataLine.Info(SourceDataLine.class, FORMAT);
        line = (SourceDataLine) AudioSystem.getLine(info);
        line.open(FORMAT);
        line.start();
    }

    /**
     * Blocking, but not for as long as you think: `write` returns once the buffer
     * has room, not once the sound has been heard. A game that plays a cue on the
     * game thread is therefore a game that stutters on the frame the cue fires.
     */
    public void play(byte[] pcm) {
        line.write(pcm, 0, pcm.length);
    }

    @Override
    public void close() {
        if (line != null) {
            line.drain();
            line.stop();
            line.close();
        }
    }
}
