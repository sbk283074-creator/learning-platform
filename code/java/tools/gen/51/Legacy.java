/**
 * `Class.newInstance()` is the old way to call a no-arg constructor reflectively. It is
 * deprecated because it propagates any exception the constructor threw, checked ones
 * included, without wrapping it -- so the caller cannot tell a constructor failure from a
 * reflection failure. `getDeclaredConstructor().newInstance()` wraps, and that is the
 * form to use.
 */
public class Legacy {
    static class Thing {
        Thing() {
        }
    }

    public static void main(String[] args) throws Exception {
        Thing t = Thing.class.newInstance();
        System.out.println(t != null);
    }
}
