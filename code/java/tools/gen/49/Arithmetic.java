/**
 * Small methods whose bytecode is short enough to read in full. Each one is here
 * to put a different instruction family on screen: locals and arithmetic, a loop
 * with a backward jump, and a widening conversion.
 */
public class Arithmetic {
    static int add(int a, int b) {
        int sum = a + b;
        return sum;
    }

    static int sumTo(int n) {
        int total = 0;
        for (int i = 1; i <= n; i++) {
            total += i;
        }
        return total;
    }

    static long scale(int value, long factor) {
        return value * factor;
    }

    static String classify(int value) {
        if (value < 0) {
            return "negative";
        }
        return value == 0 ? "zero" : "positive";
    }
}
