import java.lang.reflect.Array;

/**
 * Exercise 4. An array is an object, and a reflective one is a real array of a real
 * component type.
 *
 * `Array.newInstance(int.class, 3)` returns an `int[]` -- not an `Object[]`, which is why
 * the cast is checked at run time. The name `[I` is the class file's name for `int[]`,
 * and it is the name you pass to `Class.forName` when the component type is primitive.
 * A `String[]` is an `Object[]` as well, because its component type is a reference type.
 */
public class ReflectArray {
    public static void main(String[] args) throws Exception {
        int[] ints = (int[]) Array.newInstance(int.class, 3);
        Array.setInt(ints, 0, 7);
        Array.setInt(ints, 1, 8);
        Array.setInt(ints, 2, 9);

        System.out.println("  created        : " + ints.getClass().getName());
        System.out.println("  component type : "
                + ints.getClass().getComponentType().getSimpleName());
        System.out.println("  length         : " + Array.getLength(ints));
        System.out.println("  element 1      : " + Array.getInt(ints, 1));

        Class<?> forName = Class.forName("[I");
        System.out.println("  [I is int[]    : " + (forName == int[].class));

        String[] strings = new String[2];
        System.out.println("  String[] name  : " + strings.getClass().getName());
        System.out.println("  and is an Object[] : " + (strings instanceof Object[]));
    }
}
