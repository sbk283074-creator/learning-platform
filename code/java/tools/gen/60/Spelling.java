/**
 * The Java that does the same job as `Spelling.kt`, for contrast.
 *
 * Two overloads instead of one default argument; `String name` instead of a type
 * that infers; `System.out.println` instead of `println`. The output is
 * identical -- which is the point. Nothing here is a different *program*; it is a
 * different number of keystrokes for the same class file.
 */
public class Spelling {
    static String greet(String name, String greeting) {
        return greeting + ", " + name;
    }

    static String greet(String name) {
        return greet(name, "hello");
    }

    public static void main(String[] args) {
        int visits = 1;
        visits += 1;
        String name = "Scout";
        System.out.println(greet(name));
        System.out.println(greet(name, "welcome back"));
        System.out.println("visits            : " + visits);
        System.out.println("class holding greet: " + Spelling.class.getSimpleName());
    }
}
