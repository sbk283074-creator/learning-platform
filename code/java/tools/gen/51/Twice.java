import java.io.File;
import java.net.URL;
import java.net.URLClassLoader;

/**
 * The same class file, loaded twice, is two different types.
 *
 * Each loader is built with no parent at all, so neither can find `Boot` anywhere except
 * the directory on the command line -- and each loader keeps its own copy. The static
 * initializer runs once per loader, `==` is false across them, and yet both copies agree
 * about their superclass, because `Object` came from the bootstrap loader in both cases.
 *
 * The loads go through `Class.forName(name, true, loader)` rather than
 * `loader.loadClass(name)`, because only the first of those initializes -- and the
 * initializer running twice is half the point of the transcript.
 *
 * The path is read from `java.class.path` and is never printed: it is a temporary
 * directory, so a transcript containing it would not be reproducible.
 */
public class Twice {
    static void report() throws Exception {
        URL url = new File(System.getProperty("java.class.path")).toURI().toURL();
        ClassLoader first = new URLClassLoader(new URL[] {url}, null);
        ClassLoader second = new URLClassLoader(new URL[] {url}, null);

        System.out.println("  the first loader loads Boot  (watch the initializer)");
        Class<?> one = Class.forName("Boot", true, first);
        System.out.println("  the second loader loads Boot (watch it again)");
        Class<?> two = Class.forName("Boot", true, second);

        System.out.println("  one == two                       : " + (one == two));
        System.out.println("  one.equals(two)                  : " + one.equals(two));
        System.out.println("  their loaders differ             : "
                + (one.getClassLoader() != two.getClassLoader()));
        System.out.println("  but their superclass is one type : "
                + (one.getSuperclass() == two.getSuperclass()));
        System.out.println("  and that type is Object          : "
                + (one.getSuperclass() == Object.class));
    }
}
