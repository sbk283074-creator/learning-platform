import java.lang.reflect.Method;
import java.util.AbstractList;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;

/** The template method: two hooks in, the rest of List out. */
public class Rows extends AbstractList<String> {

    private final String[] data;

    Rows(String... data) { this.data = data; }

    @Override public String get(int index) { return data[index]; }

    @Override public int size() { return data.length; }

    static void demo() {
        Runner.section("template");
        Rows rows = new Rows("b", "a", "c");
        List<String> plain = new ArrayList<>(List.of("b", "a", "c"));
        System.out.println("indexOf(\"a\")      : " + rows.indexOf("a"));
        System.out.println("contains(\"c\")     : " + rows.contains("c"));
        System.out.println("subList(1, 3)      : " + rows.subList(1, 3));
        System.out.println("iteration order    : " + String.join("-", rows));
        System.out.println("equals(ArrayList)  : " + rows.equals(plain));
        System.out.println("hashCode matches   : " + (rows.hashCode() == plain.hashCode()));

        List<String> written = Arrays.stream(Rows.class.getDeclaredMethods())
                .filter(m -> !m.isSynthetic() && !m.isBridge())
                .map(Method::getName).sorted().toList();
        long bridges = Arrays.stream(Rows.class.getDeclaredMethods())
                .filter(Method::isBridge).count();
        System.out.println("declared methods   : " + written);
        System.out.println("bridge methods     : " + bridges);
    }
}
