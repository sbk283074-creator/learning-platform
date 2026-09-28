import java.lang.ref.PhantomReference;
import java.lang.ref.ReferenceQueue;

/**
 * Exercise 3. A phantom reference is the one kind whose `get()` always returns null,
 * and that is the point: it tells you the object has been collected without letting
 * you reach it again. The queue is where the notification arrives, and it is the
 * reason a phantom reference is what a `Cleaner` is built on.
 */
public class Phantom {
    static Object churn(int blocks) {
        Object last = null;
        for (int i = 0; i < blocks; i++) {
            last = new int[4096];
        }
        return last;
    }

    public static void main(String[] args) {
        ReferenceQueue<Object> queue = new ReferenceQueue<>();
        Object payload = new Object();
        PhantomReference<Object> ref = new PhantomReference<>(payload, queue);
        payload = null;

        churn(200_000);

        boolean arrived = false;
        try {
            arrived = queue.remove(1000) == ref;
        } catch (InterruptedException e) {
            Thread.currentThread().interrupt();
        }

        System.out.println("phantom get() : " + ref.get());
        System.out.println("enqueued      : " + arrived);
    }
}
