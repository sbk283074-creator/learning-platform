public class MissingReturn {
    public static void main(String[] args) {
        System.out.println(clamp(5, 0, 10));
    }

    static int clamp(int v, int lo, int hi) {
        if (v < lo) {
            return lo;
        }
        if (v > hi) {
            return hi;
        }
    }
}
