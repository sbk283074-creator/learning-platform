cat > Drain.java <<'EOF'
import java.util.ArrayList;
import java.util.List;
import java.util.Queue;
import java.util.concurrent.ConcurrentLinkedQueue;

public class Drain {
    public static void main(String[] args) {
        Queue<String> events = new ConcurrentLinkedQueue<>();
        events.add("right");
        events.add("jump");

        Input input = new Input();
        List<String> seen = new ArrayList<>();

        for (int frame = 0; frame < 3; frame++) {
            if (frame == 1) {
                events.add("right");
            }
            List<String> batch = new ArrayList<>();
            while (!events.isEmpty()) {
                batch.add(events.poll());
            }
            for (String event : batch) {
                input.press(event);
                seen.add("frame" + frame + ":" + event);
            }
            System.out.println("frame " + frame + "  batch " + batch);
            input.endFrame();
        }
        System.out.println();
        System.out.println("every event was consumed exactly once : " + seen);
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Drain.java
java -cp out Drain
