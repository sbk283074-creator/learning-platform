cat > Blocked.java <<'EOF'
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import java.util.Queue;
import java.util.concurrent.ConcurrentLinkedQueue;
import java.util.concurrent.CountDownLatch;
import javax.swing.SwingUtilities;

public class Blocked {
    public static void main(String[] args) throws Exception {
        List<String> order = Collections.synchronizedList(new ArrayList<>());
        CountDownLatch done = new CountDownLatch(2);

        System.out.println("--- work done on the EDT ---");
        SwingUtilities.invokeLater(() -> {
            order.add("work-started");
            nap(200);
            order.add("work-finished");
            done.countDown();
        });
        SwingUtilities.invokeLater(() -> {
            order.add("input-arrived");
            done.countDown();
        });
        done.await();
        System.out.println(order);
        System.out.println("input waited for the work : "
                + (order.indexOf("input-arrived") > order.indexOf("work-finished")));

        System.out.println();
        System.out.println("--- work handed to the queue instead ---");
        Queue<String> events = new ConcurrentLinkedQueue<>();
        CountDownLatch second = new CountDownLatch(2);
        SwingUtilities.invokeLater(() -> {
            events.add("heavy-click");
            second.countDown();
        });
        SwingUtilities.invokeLater(() -> {
            order.add("input-arrived");
            second.countDown();
        });
        second.await();
        System.out.println(order);
        System.out.println("the listener returned at once, queue size "
                + events.size());
    }

    static void nap(long ms) {
        try {
            Thread.sleep(ms);
        } catch (InterruptedException e) {
            Thread.currentThread().interrupt();
        }
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Blocked.java
java -cp out Blocked
