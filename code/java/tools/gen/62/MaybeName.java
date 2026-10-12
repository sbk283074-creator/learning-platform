/**
 * A Java method that can return null, and says nothing about it.
 *
 * There is no `@Nullable` here, because most Java in the world has none. Kotlin
 * therefore sees the return type as a *platform type* -- written `String!` in its
 * own diagnostics -- which means "nullable or not, we cannot tell, and we will
 * not check". The next block walks into that hole and then out of it.
 */
public class MaybeName {
    public static String maybeName(String key) {
        return "scout".equals(key) ? "Scout" : null;
    }

    public static void main(String[] args) {
        System.out.println("java, known key : " + maybeName("scout"));
        System.out.println("java, other key : " + maybeName("nothing"));
    }
}
