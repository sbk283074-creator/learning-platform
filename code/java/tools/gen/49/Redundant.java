/**
 * A cast the compiler can prove is a no-op. It is a warning rather than silence,
 * and the reason is visible in the bytecode: the cast produced no instruction at
 * all, so the source is claiming something the class file does not say.
 */
public class Redundant {
    static int cast(int value) {
        return (int) value;
    }

    public static void main(String[] args) {
        System.out.println(cast(7));
    }
}
