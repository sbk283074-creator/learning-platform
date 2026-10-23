import java.util.HashMap;
import java.util.Map;
import java.util.WeakHashMap;

/**
 * Two caches with the same number of entries and different lifetimes. The strong
 * one is the leak: its keys are held by the cache, so nothing in it can ever be
 * collected. The weak one expunges an entry as soon as its key goes away.
 *
 * Both maps are given their *own* key objects. Sharing them would pin the weak
 * cache to the strong one, which is the mistake Exercise 2 is about.
 */
public class Caches {
    static void report() {
        Map<Object, String> strong = new HashMap<>();
        Map<Object, String> weak = new WeakHashMap<>();

        for (int i = 0; i < 1000; i++) {
            strong.put(new Object(), "v");
            weak.put(new Object(), "v");
        }

        Churn.churn(200_000);

        System.out.println("  after the churn, strong : " + strong.size());
        System.out.println("  after the churn, weak   : " + weak.size());
    }
}
