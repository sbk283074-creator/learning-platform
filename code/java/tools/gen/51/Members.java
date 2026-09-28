import java.lang.reflect.Field;
import java.lang.reflect.Method;
import java.util.Arrays;
import java.util.stream.Collectors;

/**
 * Exercise 2. `getDeclaredX` answers for the class itself; `getX` answers for the class
 * and everything public that it inherits.
 *
 * The sorting is not a style choice. The order of `getDeclaredMethods` is not specified
 * by anything, so a test that compares the raw array against a literal list is a test
 * that can break on a new JDK -- and it will break in a way that looks like a logic bug.
 */
public class Members {
    interface Named {
        String name();
    }

    static class Base {
        public int baseField;

        public void base() {
        }

        private void secret() {
        }
    }

    static class Derived extends Base implements Named {
        public int derivedField;

        @Override
        public String name() {
            return "derived";
        }

        private void own() {
        }
    }

    static String fields(Field[] fields) {
        return Arrays.stream(fields).map(Field::getName)
                .sorted().collect(Collectors.joining(", ", "[", "]"));
    }

    static String methods(Method[] methods) {
        return Arrays.stream(methods).map(Method::getName)
                .sorted().collect(Collectors.joining(", ", "[", "]"));
    }

    static boolean has(Method[] methods, String name) {
        return Arrays.stream(methods).anyMatch(m -> m.getName().equals(name));
    }

    public static void main(String[] args) {
        Class<?> c = Derived.class;
        System.out.println("  declared fields  : " + fields(c.getDeclaredFields()));
        System.out.println("  all fields       : " + fields(c.getFields()));
        System.out.println("  declared methods : " + methods(c.getDeclaredMethods()));
        System.out.println("  public methods   : " + c.getMethods().length);
        System.out.println("  base() is inherited and public : " + has(c.getMethods(), "base"));
        System.out.println("  secret() is private            : " + has(c.getMethods(), "secret"));
        System.out.println("  own() is declared here         : " + has(c.getDeclaredMethods(), "own"));
    }
}
