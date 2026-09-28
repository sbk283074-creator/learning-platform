import java.util.HashMap;
import java.util.Map;
import java.util.WeakHashMap;

/**
 * Exercise 2. A weak cache is only as weak as the keys that reach it. Put the *same*
 * key objects into a strong map as well and the weak map stops expunging anything --
 * it is the strong map that is holding them alive, and the weak map is innocent.
 */
public class Shared {
    static Object churn(int blocks) {
        Object last = null;
        for (int i = 0; i < blocks; i++) {
            last = new int[4096];
        }
        return last;
    }

    public static void main(String[] args) {
        Map<Object, String> strong = new HashMap<>();
        Map<Object, String> weak = new WeakHashMap<>();
        for (int i = 0; i < 1000; i++) {
            Object key = new Object();
            strong.put(key, "v");
            weak.put(key, "v");
        }
        churn(200_000);
        System.out.println("one key object, both maps:");
        System.out.println("  strong : " + strong.size());
        System.out.println("  weak   : " + weak.size());

        Map<Object, String> ownStrong = new HashMap<>();
        Map<Object, String> ownWeak = new WeakHashMap<>();
        for (int i = 0; i < 1000; i++) {
            ownStrong.put(new Object(), "v");
            ownWeak.put(new Object(), "v");
        }
        churn(200_000);
        System.out.println("a key object each:");
        System.out.println("  strong : " + ownStrong.size());
        System.out.println("  weak   : " + ownWeak.size());
    }
}
