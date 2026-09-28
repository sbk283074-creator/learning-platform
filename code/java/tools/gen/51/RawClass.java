/**
 * `Class.forName` returns `Class<?>`, because the name is a string and the compiler has
 * nothing to check it against. Assigning it to a `Class<String>` is not a cast the
 * compiler will insert for you: the wildcard is a real unknown, and only a cast at the
 * call site acknowledges that.
 */
public class RawClass {
    public static void main(String[] args) throws Exception {
        Class<String> c = Class.forName("java.lang.String");
        System.out.println(c.getSimpleName());
    }
}
