import java.lang.reflect.Method;
import java.util.Arrays;
import java.util.stream.Collectors;

/**
 * The record from Chapter 16 doing the same job, so the two member lists can be
 * compared rather than described.
 *
 * The one visible difference is destructuring. Kotlin has a syntax for it and
 * compiles it to `componentN` calls; Java has the same generated methods and no
 * syntax, so the reader writes `first.title()` by hand. The machinery is
 * identical -- which is the point of reading both lists side by side.
 */
public class Generated {
    record Badge(String title, int points) {}

    public static void main(String[] args) {
        Badge first = new Badge("Scout", 3);
        System.out.println("toString   : " + first);
        System.out.println("equals     : " + first.equals(new Badge("Scout", 3)));
        System.out.println("copy       : " + new Badge(first.title(), 9));
        System.out.println("destructure: " + first.title() + " / " + first.points());

        String generated = Arrays.stream(Badge.class.getDeclaredMethods())
                .map(Method::getName).sorted().collect(Collectors.joining(", "));
        System.out.println("generated  : " + generated);
    }
}
