cat > Edt.java <<'EOF'
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import java.util.concurrent.CountDownLatch;
import javax.swing.SwingUtilities;

public class Edt {
    public static void main(String[] args) throws Exception {
        System.out.println("this thread is the EDT : "
                + SwingUtilities.isEventDispatchThread());

        List<String> order = Collections.synchronizedList(new ArrayList<>());
        CountDownLatch done = new CountDownLatch(3);

        SwingUtilities.invokeLater(() -> {
            order.add("first");
            done.countDown();
        });
        SwingUtilities.invokeLater(() -> {
            nap(150);
            order.add("slow");
            done.countDown();
        });
        SwingUtilities.invokeLater(() -> {
            order.add("last");
            done.countDown();
        });
        done.await();

        System.out.println("ran in order        : " + order);
        System.out.println("last came last      : " + (order.indexOf("last") == 2));
        System.out.println("inside, on the EDT  : " + onEdt());

        SwingUtilities.invokeAndWait(() -> order.add("waited"));
        System.out.println("after invokeAndWait : " + order);
    }

    static boolean onEdt() throws Exception {
        boolean[] answer = new boolean[1];
        SwingUtilities.invokeAndWait(
                () -> answer[0] = SwingUtilities.isEventDispatchThread());
        return answer[0];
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

javac -Xlint:all -Werror -cp out -d out Edt.java
java -cp out Edt
