/**
 * The three things you can ask a class loader to do, and the difference between them.
 *
 * `loadClass` loads and does not initialize. `Class.forName` loads and initializes.
 * And every loader delegates upward before it looks at its own path, which is why a
 * JDK class always comes from the bootstrap loader however you ask for it.
 */
public class Loader {
    static String name(ClassLoader cl) {
        return cl == null ? "bootstrap" : cl.getName();
    }

    static void load() throws ClassNotFoundException {
        System.out.println("  before loadClass");
        Class<?> loaded = Boot.class.getClassLoader().loadClass("Boot");
        System.out.println("  after loadClass");
        System.out.println("  before forName");
        Class<?> initialized = Class.forName("Boot");
        System.out.println("  after forName");
        System.out.println("  both calls returned one Class : " + (loaded == initialized));
    }

    static void chain() {
        ClassLoader app = Boot.class.getClassLoader();
        System.out.println("  String            : " + name(String.class.getClassLoader()));
        System.out.println("  java.util.List    : " + name(java.util.List.class.getClassLoader()));
        System.out.println("  Boot              : " + name(app));
        System.out.println("  app's parent      : " + name(app.getParent()));
        System.out.println("  platform's parent : " + name(app.getParent().getParent()));
    }

    static void delegation() throws ClassNotFoundException {
        ClassLoader app = Boot.class.getClassLoader();
        Class<?> list = app.loadClass("java.util.List");
        System.out.println("  the app loader was asked for java.util.List");
        System.out.println("  and it came from  : " + name(list.getClassLoader()));
    }
}
