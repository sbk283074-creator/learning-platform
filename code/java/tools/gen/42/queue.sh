cat > Handoff.java <<'EOF'
import java.util.ArrayList;
import java.util.List;
import java.util.Queue;
import java.util.concurrent.ConcurrentLinkedQueue;
import java.util.concurrent.CountDownLatch;
import javax.swing.SwingUtilities;

public class Handoff {
    public static void main(String[] args) throws Exception {
        Queue<String> events = new ConcurrentLinkedQueue<>();
        CountDownLatch posted = new CountDownLatch(4);

        for (String key : new String[]{"right", "right", "jump", "left"}) {
            SwingUtilities.invokeLater(() -> {
                events.add(key);
                posted.countDown();
            });
        }
        posted.await();

        System.out.println("waiting on the queue : " + events.size());

        List<String> batch = new ArrayList<>();
        while (!events.isEmpty()) {
            batch.add(events.poll());
        }
        System.out.println("drained by the loop  : " + batch);
        System.out.println("queue is empty       : " + events.isEmpty());
        System.out.println();
        System.out.println("the EDT added four events and touched no game state;");
        System.out.println("the update loop took them in one batch, on its own thread");
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Handoff.java
java -cp out Handoff
