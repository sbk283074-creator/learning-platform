import java.lang.ref.ReferenceQueue;
import java.lang.ref.WeakReference;

/**
 * A queue turns "it has been collected" into something you can wait for, which is
 * what makes cleanup possible without a finalizer. `get()` tells you the object is
 * gone; the queue tells you *now*, and hands you whatever you attached to it.
 */
public class Queued {
    static void report() {
        ReferenceQueue<Object> queue = new ReferenceQueue<>();
        Object payload = new Object();
        WeakReference<Object> ref = new WeakReference<>(payload, queue);
        payload = null;

        Churn.churn(200_000);

        boolean arrived = false;
        try {
            arrived = queue.remove(1000) == ref;
        } catch (InterruptedException e) {
            Thread.currentThread().interrupt();
        }

        System.out.println("  cleared  : " + (ref.get() == null));
        System.out.println("  enqueued : " + arrived);
    }
}
