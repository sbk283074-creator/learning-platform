import java.util.Map;
import java.util.WeakHashMap;

/**
 * Exercise 4. A `WeakHashMap` holds its keys weakly and its *values* strongly, so an
 * entry whose value is its own key can never be expunged: the map reaches the key
 * through the value. The weak cache is only as weak as what you store in it.
 *
 * Each map is given its own key objects. Sharing them -- which is how this demo was
 * first written -- pins the weak map's keys to the other map and makes the whole
 * experiment report the wrong thing.
 */
public class SelfKey {
    static Object churn(int blocks) {
        Object last = null;
        for (int i = 0; i < blocks; i++) {
            last = new int[4096];
        }
        return last;
    }

    public static void main(String[] args) {
        Map<Object, Object> detached = new WeakHashMap<>();
        Map<Object, Object> selfKeyed = new WeakHashMap<>();

        for (int i = 0; i < 1000; i++) {
            detached.put(new Object(), "v");
            Object key = new Object();
            selfKeyed.put(key, key);
        }

        churn(200_000);

        System.out.println("value says nothing about the key : " + detached.size());
        System.out.println("value is the key itself          : " + selfKeyed.size());
    }
}
