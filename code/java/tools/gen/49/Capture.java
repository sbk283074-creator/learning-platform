/**
 * A lambda captures by value, at the moment it is created, which is why the
 * captured local has to stop changing before the lambda exists. This is the
 * compiler's refusal, and the bytecode explains it: the captured value becomes
 * an argument to a synthetic static method, so there is nowhere to write back to.
 */
public class Capture {
    public static void main(String[] args) {
        int total = 0;
        Runnable bump = () -> total++;
        bump.run();
        System.out.println(total);
    }
}
