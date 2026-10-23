import java.lang.reflect.Field;
import java.lang.reflect.InaccessibleObjectException;
import java.lang.reflect.InvocationTargetException;
import java.lang.reflect.Method;
import java.util.Arrays;
import java.util.stream.Collectors;

/**
 * What reflection can see, and what it wraps.
 *
 * Two of the things here are specified and one is not. `getMethod` searches the
 * superclass chain and `getDeclaredMethod` does not. `invoke` wraps whatever the method
 * threw inside its own exception, so the real failure is one `getCause()` away. And the
 * order of `getDeclaredMethods` is not specified by anything at all -- which is why every
 * list printed here is sorted before it is printed.
 */
public class Reflect {
    static String fields(Class<?> c) {
        return Arrays.stream(c.getDeclaredFields())
                .map(f -> f.getType().getSimpleName() + " " + f.getName())
                .sorted()
                .collect(Collectors.joining(", ", "[", "]"));
    }

    static String methods(Class<?> c) {
        return Arrays.stream(c.getDeclaredMethods())
                .map(Method::getName)
                .sorted()
                .collect(Collectors.joining(", ", "[", "]"));
    }

    static void report() throws Exception {
        Class<?> c = Shape.class;
        System.out.println("  name             : " + c.getName());
        System.out.println("  simple name      : " + c.getSimpleName());
        System.out.println("  declared fields  : " + fields(c));
        System.out.println("  declared methods : " + methods(c));

        Method inherited = c.getMethod("hashCode");
        System.out.println("  getMethod finds hashCode on    : "
                + inherited.getDeclaringClass().getSimpleName());
        try {
            c.getDeclaredMethod("hashCode");
            System.out.println("  getDeclaredMethod found it");
        } catch (NoSuchMethodException e) {
            System.out.println("  getDeclaredMethod on hashCode  : NoSuchMethodException");
        }

        Shape s = new Shape(4, "square");
        Method describe = c.getDeclaredMethod("describe");
        describe.setAccessible(true);
        System.out.println("  a private method, invoked      : " + describe.invoke(s));
        System.out.println("  a public method, invoked       : " + c.getMethod("sides").invoke(s));

        try {
            describe.invoke(new Shape(-1, "bad"));
        } catch (InvocationTargetException e) {
            System.out.println("  the wrapper : " + e.getClass().getSimpleName());
            System.out.println("  the cause   : " + e.getCause());
        }
    }

    static void modules() throws Exception {
        Field f = String.class.getDeclaredField("value");
        System.out.println("  field      : " + f.getType().getSimpleName() + " "
                + f.getDeclaringClass().getName() + "." + f.getName());
        try {
            f.setAccessible(true);
            System.out.println("  accessible : " + (f.get("abc") != null));
        } catch (InaccessibleObjectException e) {
            String msg = e.getMessage();
            int at = msg.indexOf("module ");
            String tail = at < 0 ? msg : msg.substring(at);
            int hash = tail.indexOf(" @");
            System.out.println("  refused by : " + (hash < 0 ? tail : tail.substring(0, hash)));
        }
    }
}
