/**
 * Unbounded recursion. The error is deterministic in its type and its message and
 * not in how deep it got, which is why the depth is never printed: a stack frame
 * is a number of bytes the JIT chose, and the count is not reproducible.
 */
public class Deep {
    static int depth(int n) {
        return depth(n + 1) + n;
    }

    public static void main(String[] args) {
        System.out.println(depth(0));
    }
}
