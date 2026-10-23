cat > Sounds.java <<'EOF'
import java.util.List;

/**
 * The cue log, and the samples behind it.
 *
 * The winning run produced five cues, and that list is the whole of what the game
 * decided about sound. Everything after it -- mixing, buffering, a device -- is
 * someone else's problem, and the one class that has a device is `Speaker`.
 */
public class Sounds {
    public static void main(String[] args) {
        Ironhold game = Ironhold.load(Runner.LEVEL);
        for (int tick = 0; tick < 600 && game.scene() instanceof Scenes.Playing; tick++) {
            game.tick(1.0, Runner.somethingAhead(game));
        }
        System.out.println("the winning run, cue by cue:");
        for (Audio.Cue cue : game.audio().played()) {
            System.out.println("  " + cue);
        }
        System.out.println();
        System.out.println("--- the same cues, as samples ---");
        System.out.println("cue      frames   bytes    sample 0   sample 50");
        for (Audio.Cue cue : List.of(Audio.JUMP, Audio.COIN, Audio.HIT, Audio.WIN)) {
            byte[] pcm = Audio.pcm(cue, 8000);
            System.out.printf("%-8s %-8d %-8d %-10d %d%n", cue.name(), pcm.length / 2,
                    pcm.length, Runner.sample(pcm, 0), Runner.sample(pcm, 50));
        }
        System.out.println();
        System.out.println("44100 frames a second, 16 bits, one channel, little-endian.");
        System.out.println("A cue is a value you can assert on. A speaker is a device you cannot.");
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Sounds.java
java -cp out Sounds
